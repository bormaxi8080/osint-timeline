"""Downloads and aggregate views derived only from the public model."""

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.etree import ElementTree as ET

from .parse_issues import uid


# Published identifiers are permanent, even if the site moves again.
ATOM_FEED_ID = "https://timeline.osintech.dev/"


def issue_feed_id(number):
    return f"{ATOM_FEED_ID}issues/{number}/"


def exports(issues, base, emit, data):
    emit(
        "issues.bib",
        "\n".join(
            f"@misc{{osintech{i['id']}, author={{Marshak, Maxim}}, title={{OSINTech Timeline {i['id']}}}, year={{{i['date'][:4]}}}, url={{{base}issues/{i['id']}/}}}}"
            for i in issues
        ),
    )
    title = "OSINTech Timeline"
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    for key, val in [
        ("title", title),
        ("link", base),
        ("description", "Weekly open-source research library"),
    ]:
        ET.SubElement(channel, key).text = val
    atom = ET.Element("feed", xmlns="http://www.w3.org/2005/Atom")
    ET.SubElement(atom, "title").text = title
    ET.SubElement(atom, "id").text = ATOM_FEED_ID
    ET.SubElement(atom, "link", href=base + "atom.xml", rel="self")
    ET.SubElement(ET.SubElement(atom, "author"), "name").text = "Maxim Marshak"
    ET.SubElement(atom, "updated").text = issues[0]["date"] + "T00:00:00Z"
    feed = []
    for i in issues:
        url = f"{base}issues/{i['id']}/"
        identifier = issue_feed_id(i["id"])
        name = title + " #" + str(i["id"])
        stamp = i["date"] + "T00:00:00Z"
        feed.append(
            dict(
                id=identifier,
                url=url,
                title=name,
                date_published=stamp,
                content_text=i["intro"],
            )
        )
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "guid", isPermaLink="false").text = identifier
        for key, val in [
            ("title", name),
            ("description", i["intro"]),
            ("link", url),
            (
                "pubDate",
                format_datetime(
                    datetime.fromisoformat(i["date"]).replace(tzinfo=timezone.utc)
                ),
            ),
        ]:
            ET.SubElement(item, key).text = val
        entry = ET.SubElement(atom, "entry")
        for key, val in [
            ("title", name),
            ("id", identifier),
            ("updated", stamp),
            ("summary", i["intro"]),
        ]:
            ET.SubElement(entry, key).text = val
        ET.SubElement(entry, "link", href=url)
    emit("rss.xml", ET.tostring(rss, encoding="unicode"))
    emit("atom.xml", ET.tostring(atom, encoding="unicode"))
    data(
        "feed.json",
        dict(
            version="https://jsonfeed.org/version/1.1",
            title=title,
            home_page_url=base,
            feed_url=base + "feed.json",
            items=feed,
        ),
    )


def analysis(issues, resources):
    monthly = Counter(r["mentions"][-1]["date"][:7] for r in resources.values())
    years = Counter(i["date"][:4] for i in issues)
    domains = Counter(r["domain"] for r in resources.values())
    annual = {}
    for y in sorted(years):
        rows = [
            r for r in resources.values() if r["mentions"][-1]["date"].startswith(y)
        ]
        annual[y] = dict(
            issues=years[y],
            total=len(rows),
            down=sum(r["status"] == "unavailable" for r in rows),
            topics=Counter(t for r in rows for t in r["topics"]),
        )
    return dict(
        monthly=sorted(monthly.items()),
        peak=max(monthly.values()),
        annual=annual,
        domains=domains.most_common(10),
        repeated=sorted(
            (r for r in resources.values() if len(r["mentions"]) > 1),
            key=lambda r: -len(r["mentions"]),
        )[:10],
    )


def editorial(issues, resources):
    candidates = defaultdict(list)
    variants = defaultdict(list)
    for rid, r in resources.items():
        for k in r["topics"]:
            if k not in r.get("collections", []):
                candidates[k].append(r["url"])
        variants[r["url"].split("://", 1)[-1].split("?")[0].rstrip("/")].append(
            r["url"]
        )
    report = dict(
        unmatched_substack=[i["id"] for i in issues if not i["substack"]],
        multiple_substack=[i["id"] for i in issues if len(i["substack"]) > 1],
        review_possible_duplicates=[
            urls for urls in variants.values() if len(urls) > 1
        ],
        repeated={
            r["url"]: [m["issue"] for m in r["mentions"]]
            for r in resources.values()
            if len(r["mentions"]) > 1
        },
        first_seen_latest=[
            r["url"]
            for r in resources.values()
            if r["mentions"][-1]["issue"] == issues[0]["id"]
        ],
        collection_candidates=candidates,
    )
    Path("reports/editorial.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False)
    )


def changes(issues, groups, resources, data):
    previous = Path("reports/previous.json")
    try:
        before = json.loads(previous.read_text()) if previous.exists() else {}
    except ValueError:
        before = {}
    fingerprints = {
        "issues/" + str(i["id"]) + "/": uid(Path(i["path"]).read_text()) for i in issues
    }
    fingerprints.update(
        {
            "collections/" + g["key"] + "/": uid(
                Path("data/resources", g["file"]).read_text()
            )
            for g in groups
        }
    )
    updates = []
    if isinstance(before, dict) and before.get("hashes"):
        for path, current in fingerprints.items():
            old = before["hashes"].get(path)
            if old != current:
                updates.append((path, "Updated" if old else "Added"))
        for path, label in before.get("updates", []):
            if (
                path in fingerprints
                and label in ("Updated", "Added")
                and not any(u[0] == path for u in updates)
            ):
                updates.append((path, label))
    data("changes.json", dict(hashes=fingerprints, updates=updates[:12]))
    return dict(
        updates=updates[:12],
        new=[
            r
            for r in resources.values()
            if r["mentions"][-1]["issue"] == issues[0]["id"]
        ],
        changed=[
            r
            for r in resources.values()
            if r["status"] == "changed"
            or (
                len(r["checks"]) > 1
                and r["status"] == "available"
                and r["checks"][-2]["status"] != "available"
            )
        ],
    )
