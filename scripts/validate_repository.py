#!/usr/bin/env python3
"""Offline repository integrity checks for OSINT Timeline."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tomllib
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt

MD = MarkdownIt("commonmark", {"html": True}).enable("table")
ISSUE = re.compile(r"^osintech-timeline_(\d+)_(.+)\.md$")
DATE = re.compile(r"\d{2}\.\d{2}\.\d{4}")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".bmp"}


@dataclass(frozen=True)
class Reference:
    line: int
    url: str
    image: bool = False
    label: str = ""


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    source: str
    line: int
    target: str
    message: str


class HTMLReferences(HTMLParser):
    def __init__(self, line=1):
        super().__init__(convert_charrefs=True)
        self.line = line
        self.refs = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("id", "name" if tag == "a" else "id"):
            if attrs.get(key):
                self.anchors.add(attrs[key])
        key = "src" if tag == "img" else "href" if tag == "a" else None
        if key and attrs.get(key):
            self.refs.append(Reference(self.line + self.getpos()[0] - 1,
                                       attrs[key], tag == "img"))

    handle_startendtag = handle_starttag


def slug(text):
    # Approximate GitHub heading slug rules, preserving Unicode letters.
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


def parse_markdown(text):
    refs, anchors, used = [], set(), set()
    tokens = MD.parse(text)
    def walk(children, line):
        for i, token in enumerate(children):
            if token.type in {"link_open", "image"}:
                image = token.type == "image"
                label = token.content if image else ""
                if not image:
                    for child in children[i+1:]:
                        if child.type == "link_close":
                            break
                        if child.type in {"text", "code_inline"}:
                            label += child.content
                refs.append(Reference(line, token.attrGet("src" if image else "href") or "", image, label))
            if token.type in {"html_inline", "html_block"}:
                parser = HTMLReferences(line)
                parser.feed(token.content)
                refs.extend(parser.refs)
                anchors.update(parser.anchors)
            if token.children and token.type != "image":
                walk(token.children, line)
    for i, token in enumerate(tokens):
        line = (token.map[0] + 1) if token.map else 1
        if token.type == "heading_open" and i+1 < len(tokens):
            inline = tokens[i+1]
            name = slug("".join(c.content for c in inline.children or []
                                if c.type in {"text", "code_inline", "image"}))
            candidate, n = name, 1
            while candidate in used:
                candidate = f"{name}-{n}"
                n += 1
            used.add(candidate)
            anchors.add(candidate)
        walk([token], line)
        # CommonMark treats a complete HTML details block as raw HTML;
        # GFM also renders Markdown inside blank-line separated details.
    return refs, anchors


def resolve(source, url, repo, branch):
    """Return (path, fragment, disposition). No network access."""
    u = urlsplit(url)
    path = unquote(u.path)
    fragment = unquote(u.fragment)
    rooted = False
    if u.netloc:
        host = (u.hostname or "").lower()
        prefix = "/" + repo
        if host == "github.com" and path.lower().startswith(prefix.lower() + "/"):
            tail = path[len(prefix)+1:]
            match = re.match(r"(?:blob|tree|raw)/(.+)", tail)
            if not match:
                return None, "", "external"
            tail = match[1]
            if not tail.startswith(branch + "/"):
                return None, "", "historical"
            path, rooted = tail[len(branch)+1:], True
        elif host == "raw.githubusercontent.com" and path.lower().startswith(prefix.lower() + "/"):
            tail = path[len(prefix)+1:]
            if not tail.startswith(branch + "/"):
                return None, "", "historical"
            path, rooted = tail[len(branch)+1:], True
        else:
            return None, "", "external"
    elif u.scheme:
        return None, "", "external"
    if not path:
        return source, fragment, "local"
    parts = [] if rooted or path.startswith("/") else source.split("/")[:-1]
    for component in path.split("/"):
        if component in {"", "."}:
            continue
        if component == "..":
            if not parts:
                return path, fragment, "escape"
            parts.pop()
        else:
            parts.append(component)
    return "/".join(parts), fragment, "local"


def tracked(root):
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-z"],
                            check=True, capture_output=True)
    return {p.decode("utf-8") for p in result.stdout.split(b"\0") if p}


def audit(root, files, config, scope="all", check_images=False):
    repo = config["repository"]["owner"] + "/" + config["repository"]["name"]
    branch = config["repository"]["branch"]
    settings = config.get("validation", {})
    findings, documents = [], {}
    counts = Counter()
    dirs = {""}
    for path in files:
        dirs.update(str(p) for p in PurePosixPath(path).parents if str(p) != ".")
    all_paths = files | dirs
    folded = defaultdict(list)
    for path in all_paths:
        folded[path.casefold()].append(path)
    def add(code, source, line, target, message, severity="error"):
        findings.append(Finding(code, severity, source, line, target, message))
    for path in sorted(files):
        if not path.lower().endswith(".md"):
            continue
        local = root / path
        if not local.is_file() or not local.resolve().is_relative_to(root.resolve()):
            add("E001", path, 1, path, "Tracked Markdown missing or outside repository")
            continue
        documents[path] = parse_markdown(local.read_text(encoding="utf-8"))
    referenced, indexed = set(), set()
    for source, (refs, _) in documents.items():
        active = scope == "all" or (scope == "readme" and source == "README.md") or source.startswith(("data/" if scope in {"timelines", "resources"} else "") + scope + "/")
        for ref in refs:
            target, fragment, kind = resolve(source, ref.url, repo, branch)
            if kind == "escape":
                if active:
                    add("E004", source, ref.line, target, "Path escapes repository")
                continue
            if kind != "local":
                if active:
                    counts[kind] += 1
                continue
            referenced.add(target)
            if source == "README.md" and target.startswith("data/timelines/") and target.endswith(".md"):
                indexed.add(target)
            if not active:
                continue
            counts["internal"] += 1
            if ref.image:
                counts["images"] += 1
            if target not in all_paths:
                if folded.get(target.casefold()):
                    add("E003", source, ref.line, target, "Case mismatch: " + ", ".join(sorted(folded[target.casefold()])))
                else:
                    code = "E002" if ref.image else "E010" if source.startswith("data/resources/") and "osintech-timeline_" in target else "E001"
                    add(code, source, ref.line, target, "Target not tracked by Git")
                continue
            if target in files and (not (root / target).is_file() or not (root / target).resolve().is_relative_to(root.resolve())):
                add("E002" if ref.image else "E001", source, ref.line, target, "Target missing from working tree or outside repository")
                continue
            if ref.image and target not in files:
                add("E002", source, ref.line, target, "Image target is not a file")
            if fragment and target in documents and settings.get("check_anchors", True):
                if fragment not in documents[target][1]:
                    add("E005", source, ref.line, target + "#" + fragment, "Heading or HTML anchor not found")
            if source == "README.md" and target.startswith("data/timelines/"):
                m = ISSUE.fullmatch(PurePosixPath(target).name)
                label = re.search(r"Timeline\s*\((\d+)\)", ref.label, re.I)
                if m and label and int(m[1]) != int(label[1]):
                    add("E009", source, ref.line, target, "Timeline label and filename disagree")
    timelines = {
        path: ISSUE.fullmatch(PurePosixPath(path).name)
        for path in sorted(documents)
        if PurePosixPath(path).parent == PurePosixPath("data/timelines")
    }
    if scope in {"all", "timelines", "readme"} and settings.get("check_timeline_integrity", True):
        numbers = defaultdict(list)
        for path, m in timelines.items():
            valid = False
            if m:
                numbers[int(m[1])].append(path)
                if DATE.fullmatch(m[2]):
                    try:
                        datetime.strptime(m[2], "%d.%m.%Y")
                        valid = True
                    except ValueError:
                        pass
            if not valid:
                add("E007", path, 1, path, "Nonstandard timeline filename or invalid date", "warning")
            if path not in indexed:
                add("E008", "README.md", 1, path, "Timeline missing from README")
            if m:
                for ref in documents[path][0]:
                    if ref.image:
                        target, _, kind = resolve(path, ref.url, repo, branch)
                        if kind == "local" and target.startswith("data/timelines/img/"):
                            stem = PurePosixPath(target).stem
                            if stem.isdigit() and int(stem) != int(m[1]):
                                add("E009", path, ref.line, target, "Cover number differs from timeline")
        for number, paths in sorted(numbers.items()):
            if len(paths) > 1:
                add("E006", paths[0], 1, str(number), "Duplicate timeline: " + ", ".join(paths))
        if numbers:
            for number in sorted(set(range(1, max(numbers)+1)) - numbers.keys()):
                add("W002", "README.md", 1, str(number), "Missing timeline number", "warning")
    if scope == "all" and settings.get("report_unused_images", True):
        latest_issue = max((int(match[1]) for match in timelines.values() if match), default=0)
        excluded_prefixes = settings.get("unused_image_exclude_prefixes", [])
        for path in sorted(files - referenced):
            image = PurePosixPath(path)
            if image.suffix.lower() not in IMAGE_EXT or any(path.startswith(prefix) for prefix in excluded_prefixes):
                continue
            # Covers are often committed before their issues are published.
            if (latest_issue and image.parent == PurePosixPath("data/timelines/img")
                    and re.fullmatch(r"[0-9]+", image.stem) and int(image.stem) > latest_issue):
                continue
            add("W001", path, 1, path, "Image not referenced by parsed Markdown", "warning")
    if check_images:
        from PIL import Image
        formats = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".gif": "GIF", ".webp": "WEBP", ".ico": "ICO", ".bmp": "BMP"}
        for path in sorted(files):
            expected = formats.get(PurePosixPath(path).suffix.lower())
            if not expected:
                continue
            try:
                local = root / path
                if not local.resolve().is_relative_to(root.resolve()):
                    raise ValueError("Image outside repository")
                with Image.open(local) as image:
                    if image.format != expected:
                        raise ValueError(f"Expected {expected}, got {image.format}")
                    image.verify()
            except (OSError, ValueError, SyntaxError) as exc:
                add("E002", path, 1, path, f"Invalid image: {exc}")
    exceptions = config.get("exceptions", [])
    used = set()
    filtered = []
    for finding in findings:
        for i, exception in enumerate(exceptions):
            if all(exception.get(k) == getattr(finding, k) for k in ("code", "source", "target")):
                used.add(i)
                filtered.append(Finding(finding.code, "warning", finding.source, finding.line, finding.target,
                                        finding.message + " [baseline: " + exception["reason"] + "]"))
                break
        else:
            filtered.append(finding)
    if scope == "all":
        for i, exception in enumerate(exceptions):
            if i not in used:
                filtered.append(Finding("W003", "warning", exception["source"], 1, exception["target"], "Unused baseline exception"))
    counts["markdown_files"] = len(documents)
    return dict(counts), sorted(filtered, key=lambda f: (f.source, f.line, f.code, f.target))


def escape(value, property_value=False):
    value = str(value).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return value.replace(":", "%3A").replace(",", "%2C") if property_value else value


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--scope", choices=["all", "readme", "timelines", "resources", "draft"], default="all")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--check-images", action="store_true")
    p.add_argument("--format", choices=["text", "json", "github", "markdown"], default="text")
    p.add_argument("--json-report", type=Path)
    args = p.parse_args(argv)
    try:
        root = args.root.resolve()
        config = tomllib.loads((root / ".validator.toml").read_text(encoding="utf-8"))
        counts, findings = audit(root, tracked(root), config, args.scope, args.check_images)
        errors = sum(f.severity == "error" for f in findings)
        warnings = len(findings) - errors
        report = {"counts": counts, "errors": errors, "warnings": warnings,
                  "findings": [asdict(f) for f in findings]}
        payload = json.dumps(report, ensure_ascii=False, indent=2)
        if args.json_report:
            args.json_report.parent.mkdir(parents=True, exist_ok=True)
            args.json_report.write_text(payload + "\n", encoding="utf-8")
        if args.format == "json":
            print(payload)
        else:
            for f in findings:
                msg = f"{f.code}: {f.message} ({f.target})"
                if args.format == "github":
                    print(f"::{f.severity} file={escape(f.source, True)},line={f.line},title={f.code}::{escape(msg)}")
                elif args.format == "markdown":
                    print(f"- **{f.severity}** \x60{f.source}:{f.line}\x60 — {msg}")
                else:
                    print(f"{f.source}:{f.line}: {f.severity.upper()} {msg}")
            print(f"Markdown: {counts.get('markdown_files', 0)}; internal: {counts.get('internal', 0)}; errors: {errors}; warnings: {warnings}")
        return int(bool(errors or (args.strict and warnings)))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, ImportError) as exc:
        print(f"Validator failure: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
