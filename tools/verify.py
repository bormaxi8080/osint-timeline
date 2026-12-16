"""Offline release gate including every internal page, asset and fragment link."""

import csv
import gzip
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from .build_site import ASSETS, BASE, BRAND, OUT, ROOT
from .inventory import inventory
from .navigation import is_external

BAD = re.compile(
    r"(?i)(?:^|[/\s(\"'])((?:draft|template|promo)\.md\b|draft/|composed/|reports/LINK_|data/timelines/img/)"
)


class TabAudit(HTMLParser):
    """Check the final site HTML, including anchors in Markdown fragments."""

    def __init__(self, file):
        super().__init__()
        self.page = urljoin(BASE, file.relative_to(OUT).as_posix())
        self.external = self.internal = 0

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        link = dict(attrs)
        href = link.get("href")
        if href is None:
            return
        if is_external(href, self.page, BASE):
            assert link.get("target") == "_blank", (self.page, href)
            assert {"noopener", "noreferrer"} <= set(link.get("rel", "").split()), (
                self.page, href
            )
            self.external += 1
        else:
            assert link.get("target", "_self") == "_self", (self.page, href)
            self.internal += 1


def verify():
    ids = {i["id"] for i in inventory()}
    assert ids == {x["id"] for x in json.loads((OUT / "issues.json").read_text())}
    assert {p.name for p in (OUT / "issues").iterdir()} == set(map(str, ids))
    assert {p.name for p in (OUT / "covers").iterdir()} == {
        f"{n}{size}.webp" for n in ids for size in ("", "-sm")
    }
    assert {p.name for p in (OUT / "assets").iterdir()} == set(BRAND + ASSETS)
    expected = {f"/issues/{n}/" for n in ids} | {
        f"/collections/{k}/"
        for k in json.loads(Path("library/topics.json").read_text())
    }
    indexed = set()
    for fragment in (OUT / "pagefind/fragment").glob("*.pf_fragment"):
        payload = gzip.decompress(fragment.read_bytes()).decode()
        assert not BAD.search(unquote(payload)), fragment
        indexed.add(json.loads(payload[payload.index("{") :])["url"])
    assert indexed == expected, indexed ^ expected
    for file, tag in [
        ("rss.xml", "item"),
        ("atom.xml", "{http://www.w3.org/2005/Atom}entry"),
    ]:
        assert len(list(ET.parse(OUT / file).iter(tag))) == len(ids)
    assert len(json.loads((OUT / "feed.json").read_text())["items"]) == len(ids)
    resources = json.loads((OUT / "resources.json").read_text())
    with (OUT / "mentions.csv").open() as csvfile:
        assert sum(1 for _ in csv.DictReader(csvfile)) == sum(
            len(r["mentions"]) for r in resources
        )
    assert {r["id"] for r in resources} == {
        p.name for p in (OUT / "resources").iterdir() if p.is_dir()
    }
    version = Path("VERSION").read_text().strip()
    pages = {}
    fragments = []
    internal = external = 0
    for file in OUT.rglob("*"):
        assert not file.is_symlink() and not BAD.search(str(file)), file
        if (
            not file.is_file()
            or file.suffix in {".png", ".webp"}
            or "pagefind" in file.parts
        ):
            continue
        content = file.read_text()
        assert not BAD.search(unquote(content)), file
        if file.suffix != ".html":
            continue
        # Only reader pages. The downloadable bookmarks file is an export.
        if file.name == "index.html":
            audit = TabAudit(file)
            audit.feed(content)
            audit.close()
            internal += audit.internal
            external += audit.external
        pages[file] = set(re.findall(r' id="([^"]+)"', content))
        for link in re.findall(r' (?:src|href)="([^"]+)"', content):
            if link.startswith(("https://", "http://", "mailto:")):
                continue
            u = urlsplit(urljoin(BASE + str(file.relative_to(OUT)), link))
            assert u.path.startswith(ROOT), (file, link)
            dest = OUT / unquote(u.path[len(ROOT) :])
            if dest.parent == OUT / "assets" and dest.name in ASSETS:
                assert u.query == f"v={version}", (file, link)
            if dest.is_dir():
                dest = dest / "index.html"
            assert dest.is_file(), (file, link, dest)
            if u.fragment:
                fragments.append((dest, unquote(u.fragment)))
    for dest, key in fragments:
        assert key in pages[dest], (dest, key)
    print(internal, "internal and", external, "external link targets verified")
    print(len(pages), "pages and", len(fragments), "fragments verified")


if __name__ == "__main__":
    verify()
