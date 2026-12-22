"""Run from the repository root after staging new files. No network required."""
from collections import defaultdict
import hashlib
import json
import re
from pathlib import Path
import subprocess
import sys

REQUIRED = [
    "LICENSE",
    "RIGHTS.md"
]
INDEX = Path(".github/rights.json")
PENDING = Path(".github/pending-covers.json")
IMAGES = set("""
.png .jpeg .jpg .gif .svg .svgz .ico .webp .bmp .tif .tiff .avif .heic
""".split())
MEDIA = IMAGES | set("""
.ttf .otf .ttc .woff .woff2 .eot .mp3 .mp4 .wav .ogg .webm .mov .m4a .flac
.zip .rar .7z .tar .gz .tgz .bz2 .xz .pdf .pptx .xlsx .docx .fig .psd
""".split())
PACKAGES = {"package.json", "package-lock.json", "pyproject.toml", "uv.lock",
            "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "pipfile.lock"}
NOTICES = {"license", "licence", "notice", "rights", "credits", "ofl",
           "copyright", "licensing", "copying", "third_party_notices"}


def inventory():
    raw = subprocess.check_output(["git", "ls-files", "-z"])
    for name in raw.decode().split("\0"):
        path = Path(name)
        if not name or path == INDEX:
            continue
        base = path.name.lower()
        stem = base.split(".")[0]
        suffix = path.suffix.lower()
        # Historical collages are outside the Pages artifact.
        if suffix in IMAGES and path.is_relative_to("data/composed"):
            continue
        if not (suffix in MEDIA or base in PACKAGES
                or (stem in NOTICES and suffix in {"", ".md", ".txt", ".rst"}) or stem.endswith(("-license", "-ofl"))
                or base.startswith("requirements") and base.endswith((".txt", ".in"))):
            continue
        if path.is_symlink() or not path.is_file():
            raise SystemExit(f"Expected regular file: {name!r}")
        data = path.read_bytes()
        if not data.strip():
            raise SystemExit(f"Empty file: {name!r}")
        if base == "package-lock.json":
            for key, item in json.loads(data)["packages"].items():
                if key and not item.get("link") and str(item.get("license") or "").strip().upper() in {
                    "", "NONE", "NOASSERTION", "UNLICENSED"
                }:
                    raise SystemExit(f"Missing package license: {key!r}")
        yield name, hashlib.sha256(data).hexdigest()


def cover_key(name, digest):
    match = re.fullmatch(r"data/timelines/img/[0-9]+\.(jpe?g|png|webp)", name)
    if match:
        return digest, match[1].replace("jpeg", "jpg")


def review_changes(expected, current):
    """Match moved covers one-to-one after reserving unchanged paths."""
    removed = expected.items() - current.items()
    added = current.items() - expected.items()
    available = defaultdict(list)
    moves = []
    for name, digest in sorted(removed):
        if key := cover_key(name, digest):
            available[key].append(name)
    for name, digest in sorted(added):
        key = cover_key(name, digest)
        if available.get(key):
            old = available[key].pop()
            moves.append((old, name))
            removed.remove((old, digest))
            added.remove((name, digest))
    return moves, sorted({name for name, _ in removed | added})


def check_pending(current, expected, pending, issues):
    for name, digest in pending.items():
        if (not cover_key(name, digest) or name in expected
                or name not in current or current[name] != digest):
            raise SystemExit(f"Invalid pending cover or changed contents: {name!r}")
        if int(Path(name).stem) in issues:
            raise SystemExit(f"Review cover before publishing: {name!r}")
        print(f"Pending rights review before publication: {name!r}")


def main():
    current = dict(inventory())
    if sys.argv[1:] == ["--list"]:
        print(json.dumps(current, indent=2, ensure_ascii=False, sort_keys=True))
        return
    expected = json.loads(INDEX.read_text(encoding="utf-8"))
    deferred = json.loads(PENDING.read_text(encoding="utf-8"))
    issues = {int(m[1]) for p in Path("data/timelines").glob("*.md")
              if (m := re.match(r"osintech-timeline_([0-9]+)_", p.name))}
    check_pending(current, expected, deferred, issues)
    errors = []
    reviewed = {name: digest for name, digest in current.items() if name not in deferred}
    moves, pending = review_changes(expected, reviewed)
    for old, new in moves:
        print(f"Recognized unchanged cover: {old!r} -> {new!r}")
    for name in pending:
        errors.append(f"Review rights and attribution: {name!r}")
    for name in REQUIRED:
        if name not in current:
            errors.append(f"Required notice missing: {name!r}")
    if errors:
        raise SystemExit("\n".join(errors + ["See .github/RIGHTS_REVIEW.md"]))
    print(f"Verified {len(reviewed)} files including {len(REQUIRED)} required notices.")


if __name__ == "__main__":
    main()
