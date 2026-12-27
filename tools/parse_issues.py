"""Render only public Markdown. Keep source spans even for pre-template issues."""

from collections import Counter
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

from .identity import canonical, clean_url, normalize, resource_id, uid
from .inventory import inventory

MD = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable(
    ["table", "linkify", "strikethrough"]
)
MD.linkify.set({"fuzzy_link": False, "fuzzy_email": False})
TOPICS = json.loads(Path("library/topics.json").read_text())
LEGACY = json.loads(Path("library/entry_anchors.json").read_text())
OVERRIDES = json.loads(Path("library/overrides.json").read_text())
FOOTER = re.compile(r"^#{2,}\s*(?:📌|OSINTech['’]s Timeline)", re.I)
HOUSE = {
    "osintech.substack.com",
    "www.linkedin.com/in/osintech/details/featured",
    "www.buymeacoffee.com/osintech",
    "buymeacoffee.com/osintech",
    "github.com/bormaxi8080/osint-timeline",
    "github.com/bormaxi8080/osint-repos-list",
}
TYPES = {
    "extension": r"chromewebstore|addons\.mozilla|browser extension",
    "video": r"youtube\.com|youtu\.be|vimeo\.com",
    "newsletter": r"newsletter|substack\.com",
    "paper": r"arxiv\.org|research paper|doi\.org",
    "dataset": r"\bdatasets?\b|huggingface\.co/datasets",
    "investigation": r"\binvestigation\b",
    "guide": r"\b(guide|book|handbook)\b",
    "course": r"\bcourse\b",
    "community": r"discord\.gg|t\.me/",
    "collection": r"awesome-|curated list",
    "article": r"\b(article|blog|tutorial|post)\b|medium\.com",
    "api": r"\bapi\b",
    "tool": r"github\.com/|\btool\b",
}


def topics(text):
    return [
        key
        for key, t in TOPICS.items()
        if re.search(r"\b(?:" + t["pattern"] + r")\b", text, re.I)
    ]


def classify(url, text):
    return next(
        (
            key
            for key, pat in TYPES.items()
            if re.search(pat, url + " " + text[:160], re.I)
        ),
        "service" if url else "note",
    )


def spans(raw):
    # Historical inline triple backticks would otherwise swallow entire issues as fences.
    raw = re.sub(r"```([^`\n]+)```", r"`\1`", raw)
    lines = raw.splitlines()
    start = None
    for token in MD.parse(raw):
        if not token.map or (
            token.level != 0
            and not (token.level == 1 and token.type == "list_item_open")
        ):
            continue
        a, b = token.map
        if a == start:
            continue
        md = "\n".join(lines[a:b]).strip()
        if (
            start is not None
            and re.match(r"^(?:🔗|https?://|(?:GitHub|Link|Website):)", md, re.I)
            and not re.match(r"^(?:#|---|!\[)", lines[start])
        ):
            continue
        if start is not None:
            yield start + 1, "\n".join(lines[start:a]).strip()
        start = a
    if start is not None:
        yield start + 1, "\n".join(lines[start:]).strip()


def entries(raw, issue=None):
    seen = Counter()
    legacy = LEGACY.get(str(issue), {})
    section = ""
    footer = False
    featured = False
    for line, md in spans(raw):
        if re.fullmatch(r"!\[[^\]]*\]\(img/[^)]+\)", md):
            continue
        if re.search(
            r"(?:^|[/(\s])(?:draft(?:[/.]|%2f)|template\.md|promo\.md|composed/|reports/LINK_|data/timelines/img/)",
            unquote(md),
            re.I,
        ):
            raise ValueError(f"Editorial path in public content at line {line}")
        doc = BeautifulSoup(MD.render(md), "html.parser")
        for img in doc.find_all("img"):
            img.replace_with(img.get("alt", "Image"))
        title = doc.find(["h1", "h2", "h3", "h4"])
        text = " ".join(doc.stripped_strings)
        if title:
            section = text
            if title.name in ("h1", "h2"):
                featured = section.removeprefix("🧭 ").casefold() in {
                    "featured project", "sponsored project", "unpaid collaboration",
                    "community spotlight", "my project",
                }
        if FOOTER.match(md):
            footer = True
        links = []
        for a in doc.find_all("a", href=True):
            url = a["href"]
            if not url.startswith(("https://", "http://")):
                a.unwrap()
                continue
            if canonical(url).split("://")[1].rstrip("/") in HOUSE or footer:
                continue
            links.append(
                dict(
                    url=url,
                    label=a.get_text(strip=True),
                    line=line + md[: max(0, md.find(unquote(url)))].count("\n"),
                )
            )
        for code in doc.find_all("code"):
            url = code.get_text(strip=True)
            if not footer and re.fullmatch(r"https?://[^\s]+", url):
                links.append(
                    dict(
                        url=url,
                        label=url,
                        line=line + md[: max(0, md.find(url))].count("\n"),
                        unavailable="unavailable" in text.lower(),
                    )
                )
        anchor = "e-" + uid(links[0]["url"] if links else md)
        occurrence = seen[anchor]
        seen[anchor] += 1
        if occurrence:
            # Preserve published suffixes. New ones depend on occurrence, never line.
            previous = legacy.get(anchor, [])
            if occurrence <= len(previous):
                anchor += f"-{previous[occurrence - 1]}"
            else:
                anchor += f"-n{occurrence + 1}"
        main = links[0]["url"] if links else ""
        yield dict(
            line=line,
            anchor=anchor,
            html=str(doc),
            text=text,
            heading=bool(title),
            section=section,
            links=links,
            topics=topics(text),
            type=classify(main, text),
            editorial=footer or featured or text.startswith(
                ("Unpaid collaboration · Tesari.", "From this issue’s sponsor ·")
            ),
        )


def parse():
    for issue in inventory():
        records = list(entries(Path(issue["path"]).read_text(), issue["id"]))
        intro = next((e["text"] for e in records if e["text"] and not e["heading"]), "")
        yield dict(
            **issue,
            entries=records,
            intro=intro[:155],
            topics=sorted({t for e in records for t in e["topics"]}),
        )


def catalog(issues):
    resources = {}
    owners = {}
    for i in issues:
        for e in i["entries"]:
            e["resources"] = []
            if e["editorial"]:
                continue
            cited = set()
            for l in e["links"]:
                url = l["url"]
                key = canonical(url)
                rid = resource_id(key)
                if owners.setdefault(rid, key) != key:
                    raise ValueError(f"Resource ID collision: {rid}")
                destination = clean_url(url) if normalize(url) == key else key
                u = urlsplit(destination)
                name = l["label"]
                if name.startswith(("http://", "https://")) or not name:
                    name = u.netloc + u.path.rstrip("/")
                    if u.hostname == "github.com" and u.path.count("/") == 2:
                        name = u.path[1:]
                override = OVERRIDES.get(key, {})
                r = resources.setdefault(
                    rid,
                    dict(
                        id=rid,
                        name=override.get("name", name[:106]),
                        url=destination,
                        domain=u.hostname,
                        type=override.get("type", classify(url, e["text"])),
                        topics=[],
                        mentions=[],
                        status="not checked",
                    ),
                )
                if l.get("unavailable"):
                    r["status"] = "unavailable"
                if url in cited:
                    continue
                cited.add(url)
                if rid not in e["resources"]:
                    e["resources"].append(rid)
                r["topics"] = sorted(set(r["topics"] + e["topics"]))
                r["mentions"].append(
                    dict(
                        issue=i["id"],
                        date=i["date"],
                        anchor=e["anchor"],
                        line=l["line"],
                        url=url,
                        text=e["text"],
                        label=l["label"],
                    )
                )
    return resources
