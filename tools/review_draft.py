"""Review a private Markdown draft without publishing it."""

import argparse
import re
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from .editorial import HOME, decisions, external, read, report, save, workspace
from .identity import canonical, resource_id, uid
from .inventory import REPO
from .monitor import check
from .parse_issues import TOPICS, catalog, entries, parse
from .sources import classify, health


def name_key(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def keys(link, text):
    url = link["url"]
    yield "URL", canonical(url)
    u = urlsplit(url)
    if u.hostname in {"github.com", "www.github.com"}:
        match = re.match(r"^/([\w.-]+)/([\w.-]+)(?:/|$)", u.path)
        if match:
            owner, repo = match.groups()
            yield "GitHub", owner.lower() + "/" + repo.lower().removesuffix(".git")
            yield "name", name_key(repo.removesuffix(".git"))
    label = link["label"]
    if not label.startswith(("http:", "https:")):
        name = name_key(label)
        if len(name) >= 3 and name not in {
            "here",
            "website",
            "github",
            "link",
            "source",
            "demo",
        }:
            yield "name", name
    match = (
        re.match(r"^([\w.+-]{3,})(?=[.:,]?\s|$)", text)
        if not text.startswith(("http:", "https:"))
        else None
    )
    if (
        match
        and match[1].lower() not in {"the", "this", "for", "how", "https", "http"}
        and len(name_key(match[1])) >= 3
    ):
        yield "name", name_key(match[1])


def curated_rows():
    rows = defaultdict(dict)
    for key, topic in TOPICS.items():
        path = Path("data/resources") / topic["file"]
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if not line.lstrip().startswith("|"):
                continue
            cell = line.split("|", 2)[1]
            for url in re.findall(r"\]\((https?://[^ )]+)", cell):
                rows[resource_id(url)][key] = (
                    f"https://github.com/{REPO}/blob/main/{path}#L{number}"
                )
    return rows


def review(raw, folder, today, intentional=(), undo=(), live=False, scope="draft"):
    issues = list(parse())
    resources = catalog(issues)
    curated = curated_rows()
    health(resources)
    index = defaultdict(set)
    for rid, r in resources.items():
        for m in r["mentions"]:
            for key in keys(m, m["text"]):
                index[key].add(rid)
        index["name", name_key(r["name"])].add(rid)
    rows = []
    occurrences = defaultdict(set)
    for entry in entries(raw):
        for n, link in enumerate(entry["links"]):
            url = link["url"]
            token = uid(f"{scope}:{entry['anchor']}:{n}:{url}")
            terms = set(keys(link, entry["text"]))
            for term in terms:
                occurrences[term].add((token, link["line"]))
            rows.append(
                dict(token=token, url=url, entry=entry, line=link["line"], terms=terms)
            )
    marks = set(read(folder / "intentional.json", []))
    if (set(intentional) | set(undo)) - {r["token"] for r in rows}:
        raise ValueError("Unknown repeat ID for this draft")
    marks.update(intentional)
    marks.difference_update(undo)
    if intentional or undo:
        save(folder / "intentional.json", sorted(marks))
    blocked = 0
    checked = {}
    for row in rows:
        url = row["url"]
        hits = defaultdict(set)
        repeats = set()
        for term in row.pop("terms"):
            for rid in index.get(term, ()):
                hits[rid].add(term[0])
            repeats.update(
                line for token, line in occurrences[term] if token != row["token"]
            )
        exact = resources.get(resource_id(url))
        if exact:
            hits[exact["id"]].add("URL")
        row["matches"] = []
        for rid, reasons in sorted(
            hits.items(),
            key=lambda item: ("URL" not in item[1], "GitHub" not in item[1], item[0]),
        ):
            r = resources[rid]
            first, last = r["mentions"][-1], r["mentions"][0]
            days = (today - date.fromisoformat(last["date"])).days
            row["matches"].append(
                dict(
                    name=r["name"],
                    reasons=sorted(reasons),
                    first=first,
                    last=last,
                    days=days,
                )
            )
        row["repeats"] = sorted(repeats)
        row["intentional"] = row["token"] in marks
        row["health"] = exact["status"] if exact else "not checked"
        if live:
            if url not in checked:
                result = check(url)
                checked[url] = classify(result[0]) if result else "skipped"
            row["health"] += " · HEAD " + checked[url]
        existing = curated[resource_id(url)]
        old = set(existing)
        topics = (
            old | set(row["entry"]["topics"]) | set(exact["topics"] if exact else [])
        )
        row["topics"] = [
            (
                TOPICS[k]["label"],
                existing.get(k) or f"https://timeline.osintech.dev/ru/collections/{k}/",
                k in old,
            )
            for k in sorted(topics)
        ]
        history = decisions(folder, url)
        row["decision"] = history[-1]["action"] if history else ""
        blocked += row["decision"] in {"pending", "decline"}
    if not re.fullmatch(r"draft(?:-[a-f0-9]{16})?", scope):
        raise ValueError("Invalid report scope")
    path = folder / f"{scope}.html"
    report(path, draft=True, rows=rows, today=today, blocked=blocked)
    return path, blocked


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("draft", type=Path)
    p.add_argument("--workspace", type=Path, default=HOME)
    p.add_argument("--intentional", action="append", default=[])
    p.add_argument("--undo", action="append", default=[])
    p.add_argument(
        "--check-links",
        action="store_true",
        help="Send eligible URLs only to their hosts via HEAD",
    )
    args = p.parse_args()
    try:
        folder = workspace(args.workspace)
        source = external(args.draft)
        if source.suffix.lower() not in {".md", ".markdown", ".txt"}:
            p.error("Expected a Markdown or text draft")
        path, blocked = review(
            source.read_text(),
            folder,
            date.today(),
            args.intentional,
            args.undo,
            args.check_links,
            "draft-" + uid(str(source)),
        )
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    print(path.as_uri())
    if blocked:
        p.error("Review pending or declined submissions before publication")


if __name__ == "__main__":
    main()
