"""Public collection tables and a compact, entry-level search projection."""

import re
from pathlib import Path

from bs4 import BeautifulSoup

from .inventory import tracked
from .identity import resource_id
from .parse_issues import MD, TOPICS


def collections(issues, resources, root):
    by_id = {i["id"]: i for i in issues}
    files = tracked()
    for key, topic in TOPICS.items():
        file = topic["file"]
        assert re.fullmatch(r"[A-Z_]+_RESOURCES\.md", file)
        path = Path("data/resources") / file
        assert str(path) in files and path.resolve() == path.absolute()
        doc = BeautifulSoup(MD.render(path.read_text()), "html.parser")
        headings = [h for h in doc.select("h2") if h.text != "Contents"]
        for k, h in enumerate(headings):
            h["id"] = "section-" + str(k)
        for a in doc.select("a[href^='#']"):
            idx = next(
                (
                    k
                    for k, h in enumerate(headings)
                    if h.text.split(". ")[-1].strip() == a.text.strip()
                ),
                None,
            )
            if idx is None:
                m = re.match(r"#(\d+)-", a["href"])
                if m:
                    idx = int(m[1]) - 1
            if idx is None:
                a.unwrap()
            else:
                a["href"] = "#section-" + str(idx)
        for a in doc.select("a[href^='../timelines/']"):
            n = int(re.search(r"timeline_(\d+)_", a["href"])[1])
            a["href"] = root + f"issues/{n}/"
            line = re.fullmatch(r"\d+:(\d+)", a.text)
            if line:
                hits = [e for e in by_id[n]["entries"] if e["line"] <= int(line[1])]
                if hits:
                    a["href"] += "#" + hits[-1]["anchor"]
        rows = doc.select("tbody tr")
        for row in rows:
            first, _, last = row.find_all("td")
            if key == "datascience":
                row["data-source"] = (
                    "example" if last.get_text().startswith("Example ")
                    else "issue" if last.find("a") else "editorial"
                )
            if not last.find("a") and re.fullmatch(r"[\d,\s]+", last.text):
                nums = re.findall(r"\d+", last.text)
                last.clear()
                for n in nums:
                    a = doc.new_tag("a", href=root + f"issues/{int(n)}/")
                    a.string = "#" + n
                    last.extend([a, " "])
            for a in first.select("a[href^=http]"):
                rid = resource_id(a["href"])
                if rid not in resources:
                    continue
                r = resources[rid]
                if key not in r["topics"]:
                    r["topics"].append(key)
                r.setdefault("collections", []).append(key)
                history = doc.new_tag("a", href=root + f"resources/{rid}/")
                history.string = "History"
                first.extend([" · ", history])
        yield dict(**topic, key=key, count=len(rows), html=str(doc))


def search_rows(issues, resources):
    for i in issues:
        n = i["id"]
        yield dict(
            title=f"Issue #{n}",
            date=i["date"],
            issue=n,
            type="issue",
            topics=i["topics"],
            text=i["intro"],
            path=f"issues/{n}/",
        )
        for e in i["entries"]:
            if e["editorial"] or not e["text"]:
                continue
            links = [resources[rid] for rid in e["resources"]]
            yield dict(
                title=e["section"] or f"Issue #{n}",
                date=i["date"],
                issue=n,
                type=e["type"],
                topics=sorted(set(e["topics"]).union(*(r["topics"] for r in links))),
                text=e["text"],
                urls=[l["url"] for l in e["links"]],
                path=f"issues/{n}/#{e['anchor']}",
                resources=e["resources"],
                domains=[r["domain"] for r in links],
                statuses=[r["status"] for r in links],
            )
