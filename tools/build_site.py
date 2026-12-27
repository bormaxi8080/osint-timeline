"""Build an isolated, reproducible Pages tree. No directory-wide content copies."""

import calendar
import json
import os
import shutil
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, pass_context
from PIL import Image, ImageOps

from .comparisons import COMPARISONS
from .directory import directory as resource_directory
from .discovery import build_index
from .editorial import check_approvals
from .exports import analysis, changes, editorial, exports
from .identity import redirects
from .indexes import collections, search_rows
from .intelligence import GAP_DAYS, enrich
from .inventory import REPO
from .navigation import apply_navigation
from .parse_issues import TOPICS, catalog, parse
from .sources import health, substack

OUT = Path("_site")
ROOT = "/"
BASE = "https://timeline.osintech.dev" + ROOT
GH = "https://github.com/" + REPO
BRAND = (
    "mark-on-dark.svg",
    "mark-on-light.svg",
    "favicon.png",
    "buy-me-a-coffee.svg",
    "preview.png",
)
ASSETS = ("app.js", "style.css", "search.js")


def emit(path, content):
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content, encoding="utf8")


def data(path, value):
    emit(path, json.dumps(value, ensure_ascii=False, separators=(",", ":")))


def covers(issues):
    (OUT / "covers").mkdir()
    for i in issues:
        with Image.open(i["cover"]) as im:
            im = ImageOps.exif_transpose(im)
            im.thumbnail((760, 1000))
            im.save(OUT / f"covers/{i['id']}.webp", quality=88)
            im.thumbnail((270, 355))
            im.save(OUT / f"covers/{i['id']}-sm.webp", quality=82)


def build():
    issues = list(parse())
    check_approvals(issues)
    resources = catalog(issues)
    moved = redirects(resources)
    groups = list(collections(issues, resources, ROOT))
    if OUT.is_symlink():
        raise ValueError(OUT)
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for directory, names in [("data/brand", BRAND), ("web/assets", ASSETS)]:
        for name in names:
            src = Path(directory) / name
            if src.absolute() != src.resolve():
                raise ValueError(src)
            shutil.copyfile(src, OUT / "assets" / name)
    covers(issues)
    data("health.json", health(resources))
    enrich(issues, resources, COMPARISONS)
    feed = Path("reports/substack.xml")
    substack(issues, feed.read_bytes() if feed.exists() else None)
    data(
        "substack.json",
        {
            str(i["id"]): {"date": i["date"], "links": i["substack"]}
            for i in issues
            if i["substack"]
        },
    )
    exports(issues, BASE, emit, data)
    if not os.environ.get("GITHUB_ACTIONS"):
        editorial(issues, resources)
    activity = changes(issues, groups, resources, data)
    env = Environment(
        loader=FileSystemLoader("web/templates"),
        autoescape=True,
        undefined=StrictUndefined,
    )
    @pass_context
    def pretty(context, value):
        fmt = "%d.%m.%Y" if context["ru"] else "%d %b %Y"
        return date.fromisoformat(value).strftime(fmt)

    env.filters["pretty"] = pretty
    env.globals.update(
        site=ROOT,
        base=BASE,
        github=GH,
        version=Path("VERSION").read_text().strip(),
        issues=issues,
        topics=TOPICS,
        resources=resources,
        moved=moved,
        gap_days=GAP_DAYS,
        groups=groups,
        by_id={i["id"]: i for i in issues},
    )

    translations = json.loads(Path("web/ru.json").read_text(encoding="utf-8"))

    def translate(label):
        return translations.get(label, label)

    def page(path, template, title, **kw):
        layout = env.get_template(template + ".html")
        for prefix in ("", "ru/"):
            ru = bool(prefix)
            localized = title
            if ru and template == "issue":
                localized = title.replace("Issue #", "Выпуск №")
            elif ru and template != "resource":
                localized = translate(title)
            if template == "listing":
                group = kw["group"]
                label = translate(title) if ru else title
                localized = f"{label} · {'Ресурсы OSINT' if ru else 'OSINT resources'}"
                if len(group["paths"]) > 1:
                    localized += f" · {kw['number']}/{len(group['paths'])}"
            html = layout.render(
                path=path, title=localized, ru=ru, root=ROOT + prefix,
                tr=translate if ru else str, **kw
            )
            emit(prefix + path + "index.html", apply_navigation(
                html, prefix + path, BASE, translations if ru else None
            ))

    latest = issues[0]
    today = date.fromisoformat(latest["date"])
    history = [
        i
        for i in issues
        if (d := date.fromisoformat(i["date"])).isocalendar().week
        == today.isocalendar().week
        and d.year < today.year
    ]
    dates = {i["date"]: i for i in issues}

    def month(y, m):
        return dict(
            label=calendar.month_name[m],
            weeks=calendar.Calendar().monthdayscalendar(y, m),
            month=m,
            year=y,
        )

    years = sorted({int(i["date"][:4]) for i in issues}, reverse=True)
    months = [month(y, m) for y in years for m in range(1, 13)]
    first, last = min(dates)[:7], max(dates)[:7]
    active_months = [
        m
        for m in sorted(months, key=lambda m: (m["year"], m["month"]))
        if first <= f"{m['year']}-{m['month']:02d}" <= last
    ]
    home = dict(
        latest=latest,
        new=activity["new"],
        history=history,
        dates=dates,
        years=years,
        months=months,
        active_months=active_months,
    )
    page("", "home", "Weekly research library", **home)
    page(
        "archive/",
        "archive",
        "Archive",
        years=years,
        dates=dates,
        months=months,
    )
    rows = list(search_rows(issues, resources))
    for key, title, records in [
        ("search", "Search", rows),
        ("resources", "Resources", list(resources.values())),
    ]:
        index_version = build_index(key, records, data)
        page(
            key + "/",
            "search",
            title,
            catalog=key == "resources",
            index_version=index_version,
            types=sorted({x["type"] for x in records}),
            statuses=sorted({r["status"] for r in resources.values()}),
        )
    page("collections/", "collections", "Collections")
    for c in groups:
        page("collections/" + c["key"] + "/", "collection", c["label"], c=c)
    available = {k: v for k, v in COMPARISONS.items()
                 if all(row[0] in resources for row in v[2:4])}
    env.globals["comparisons"] = available
    page("compare/", "compare", "Tool comparisons")
    for slug, pair in available.items():
        page(f"compare/{slug}/", "compare", pair[0], pair=pair)
    sections = list(resource_directory(resources))
    page("directory/", "directory", "Resource directory", sections=sections)
    for group in sections:
        key = group["key"]
        label = TOPICS[key]["label"] if group["field"] == "topic" else key
        for number, (path, batch) in enumerate(zip(group["paths"], group["parts"]), 1):
            page(path, "listing", label, group=group, batch=batch, number=number)
    for rid, r in resources.items():
        page("resources/" + rid + "/", "resource", r["name"], r=r)
    page("health/", "health", "Source health")
    page(
        "analytics/",
        "analytics",
        "Analytics",
        lastday=lambda m: calendar.monthrange(*map(int, m.split("-")))[1],
        **analysis(issues, resources),
    )
    page("saved/", "saved", "Saved")
    page("updates/", "updates", "What’s new", **activity)
    page("about/", "about", "About")
    for idx, i in enumerate(issues):
        page(
            f"issues/{i['id']}/",
            "issue",
            f"Issue #{i['id']} · {i['date']}",
            i=i,
            older=issues[idx + 1] if idx + 1 < len(issues) else None,
            newer=issues[idx - 1] if idx else None,
        )
    data(
        "issues.json",
        [{k: i[k] for k in ("id", "date", "topics")} for i in issues],
    )
    emit(
        "robots.txt",
        f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n",
    )
    emit(
        "sitemap.xml",
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(
            f"<url><loc>{BASE}{p.parent.relative_to(OUT).as_posix().strip('.').rstrip('/')}{'/' if p.parent != OUT else ''}</loc></url>"
            for p in sorted(OUT.rglob("index.html")) if p.parent.name != "saved"
        )
        + "</urlset>",
    )
    # Emit redirects after the sitemap so only canonical cards are indexed.
    for old, target in moved.items():
        for prefix in ("", "ru/"):
            dest = f"{ROOT}{prefix}resources/{target}/"
            label = "Перейти к ресурсу" if prefix else "Continue to resource"
            emit(f"{prefix}resources/{old}/index.html", (
                f'<!doctype html><html lang="{"ru" if prefix else "en"}"><head>'
                f'<title>{label}</title><meta charset="utf-8">'
                f'<link rel="canonical" href="{BASE}{prefix}resources/{target}/">'
                f'<script>location.replace("{dest}"+location.search+location.hash)</script>'
                f'<noscript><meta http-equiv="refresh" content="0;url={dest}"></noscript>'
                f'</head><body><a href="{dest}">{label}</a></body></html>'
            ))
    print(len(issues), "issues,", len(resources), "distinct resources")


if __name__ == "__main__":
    build()
