"""Limit the Pages artifact to reader pages, assets and approved projections."""

import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict

from .build_site import ASSETS, BASE, BRAND
from .comparisons import COMPARISONS
from .directory import directory
from .discovery import BLOCK, STRIDE, fingerprint
from .exports import ATOM_FEED_ID, issue_feed_id
from .identity import redirects
from .indexes import collections, search_rows
from .parse_issues import TOPICS, catalog, parse
from .sources import STATES, health

DIGEST = re.compile(r"[0-9a-f]{16}")
PAGEFIND = re.compile(
    r"pagefind/(?:pagefind-entry\.json|pagefind(?:-worker|-highlight)?\.js|"
    r"pagefind(?:-component|-modular)?-ui\.(?:js|css)|wasm\.\w+\.pagefind|"
    r"pagefind\.\w+\.pf_meta|fragment/\w+\.pf_fragment|index/\w+\.pf_index)"
)


def check_lookup(out, mode, expected):
    folder = out / "lookup" / mode
    index = json.loads((folder / "index.json").read_text())
    assert set(index) == {"issues", "files", "block", "stride", "facets", "repeats"}
    assert index["stride"] == STRIDE and index["block"] == BLOCK
    assert index["issues"] == [issue for issue, _, _ in expected]
    size = len(expected)
    refs = [ref for _, ref, _ in expected]
    groups = defaultdict(list)
    types = defaultdict(list)
    for row, (_, ref, kind) in enumerate(expected):
        types["type:" + kind].append(row)
        if mode == "resources":
            groups[ref].append(row)
    assert index["repeats"] == [ids for ids in groups.values() if len(ids) > 1]
    facets = index["facets"]
    assert {k: v for k, v in facets.items() if k.startswith("type:")} == types
    allowed = (
        set(types) | {"topic:" + k for k in TOPICS} | {"status:" + k for k in STATES}
    )
    assert facets.keys() <= allowed
    for rows in facets.values():
        assert isinstance(rows, list) and all(
            type(i) is int and 0 <= i < size for i in rows
        )

    files = index["files"]
    assert {k for k in files if k.startswith("r")} == {
        f"r{i // BLOCK}" for i in range(0, size, BLOCK)
    }
    assert not size or any(not k.startswith("r") for k in files)
    for key, name in files.items():
        assert DIGEST.fullmatch(name)
        payload = json.loads((folder / (name + ".json")).read_text())
        assert fingerprint(payload) == name
        if key.startswith("r"):
            start = int(key[1:]) * BLOCK
            assert payload == refs[start : start + BLOCK]
        else:
            assert re.fullmatch("[0-9a-f]{2}", key)
            for term, positions in payload.items():
                assert DIGEST.fullmatch(term) and term.startswith(key)
                assert isinstance(positions, list) and all(
                    type(pos) is int and 0 <= pos < size * STRIDE for pos in positions
                )
    return {folder / "index.json"} | {
        folder / (name + ".json") for name in files.values()
    }


def check_metadata(out, issues, resources):
    """Reject source catalogs hidden in otherwise allowed JSON files."""
    assert json.loads((out / "issues.json").read_text()) == [
        {key: i[key] for key in ("id", "date", "topics")} for i in issues
    ]
    assert json.loads((out / "health.json").read_text()) == health(resources)
    dates = {str(i["id"]): i["date"] for i in issues}
    posts = json.loads((out / "substack.json").read_text())
    for number, post in posts.items():
        assert set(post) == {"date", "links"} and post["date"] == dates[number]
        assert isinstance(post["links"], list) and all(
            re.fullmatch(r"https://osintech\.substack\.com/p/[a-zA-Z0-9_-]+", link)
            for link in post["links"]
        )
    changes = json.loads((out / "changes.json").read_text())
    assert set(changes) == {"hashes", "updates"}
    paths = {f"issues/{n}/" for n in dates} | {f"collections/{k}/" for k in TOPICS}
    assert set(changes["hashes"]) == paths
    assert all(DIGEST.fullmatch(h) for h in changes["hashes"].values())
    assert all(
        path in paths and action in ("Updated", "Added")
        for path, action in changes["updates"]
    )
    check_feeds(out, issues, BASE)


def check_feeds(out, issues, base):
    rss = ET.parse(out / "rss.xml").find("channel")
    atom = ET.parse(out / "atom.xml").getroot()
    ns = "{http://www.w3.org/2005/Atom}"
    assert rss.findtext("link") == base
    assert atom.findtext(ns + "id") == ATOM_FEED_ID
    assert atom.find(ns + "link[@rel='self']").get("href") == base + "atom.xml"
    feed = json.loads((out / "feed.json").read_text())
    assert feed["home_page_url"] == base
    assert feed["feed_url"] == base + "feed.json"
    assert set(feed) == {"version", "title", "home_page_url", "feed_url", "items"}
    for item, issue, row, entry in zip(
        feed["items"], issues, rss.findall("item"), atom.findall(ns + "entry"), strict=True
    ):
        assert set(item) == {"id", "url", "date_published", "title", "content_text"}
        identifier = issue_feed_id(issue["id"])
        url = f"{base}issues/{issue['id']}/"
        assert item["id"] == row.findtext("guid") == entry.findtext(ns + "id") == identifier
        assert row.find("guid").get("isPermaLink") == "false"
        assert item["url"] == row.findtext("link") == entry.find(ns + "link").get("href") == url
        assert item["content_text"] == issue["intro"]


def check_publication(out):
    issues = list(parse())
    resources = catalog(issues)
    # Editorial collections add topic tags to matching resources during publication.
    list(collections(issues, resources, "/"))
    check_metadata(out, issues, resources)
    allowed = {
        out / file
        for file in (
            "index.html",
            "atom.xml",
            "rss.xml",
            "feed.json",
            "issues.bib",
            "sitemap.xml",
            "robots.txt",
            "issues.json",
            "substack.json",
            "changes.json",
            "health.json",
        )
    }
    allowed.update(out / "assets" / file for file in BRAND + ASSETS)
    allowed.update(
        out / "covers" / f"{i['id']}{suffix}.webp"
        for i in issues
        for suffix in ("", "-sm")
    )
    sections = [
        "archive",
        "search",
        "resources",
        "analytics",
        "collections",
        "health",
        "about",
        "saved",
        "updates",
    ]
    allowed.update(out / section / "index.html" for section in sections)
    allowed.update(out / "collections" / topic / "index.html" for topic in TOPICS)
    allowed.update(out / "issues" / str(i["id"]) / "index.html" for i in issues)
    allowed.update(out / "resources" / key / "index.html" for key in resources)
    for old, target in redirects(resources).items():
        allowed.add(out / "resources" / old / "index.html")
        for prefix in ("", "ru/"):
            page = out / prefix / "resources" / old / "index.html"
            assert f'location.replace("/{prefix}resources/{target}/"' in page.read_text()
    allowed.add(out / "compare/index.html")
    allowed.update(out / "compare" / k / "index.html" for k, pair in COMPARISONS.items()
                   if all(row[0] in resources for row in pair[2:4]))
    allowed.add(out / "directory/index.html")
    allowed.update(out / path / "index.html" for group in directory(resources)
                   for path in group["paths"])
    pages = [p.relative_to(out) for p in allowed if p.name == "index.html"]
    allowed.update(out / "ru" / p for p in pages)
    allowed |= check_lookup(
        out,
        "search",
        [
            (row["issue"], row["path"].partition("#")[2], row["type"])
            for row in search_rows(issues, resources)
        ],
    )
    allowed |= check_lookup(
        out,
        "resources",
        [
            (m["issue"], rid, r["type"])
            for rid, r in resources.items()
            for m in r["mentions"]
        ],
    )
    actual = {
        p
        for p in out.rglob("*")
        if p.is_file() and not PAGEFIND.fullmatch(p.relative_to(out).as_posix())
    }
    assert actual == allowed, sorted(actual ^ allowed)[:10]
