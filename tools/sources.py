"""Join only evidence for public resource IDs. No source paths in the output."""

import json
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path

from .parse_issues import canonical, uid

STATES = (
    "available",
    "redirected",
    "restricted",
    "unconfirmed",
    "unavailable",
    "changed",
    "not checked",
)


def classify(code, previous=None, destination=None):
    if code in (401, 403, 429, 451):
        return "restricted"
    if code in (404, 410) and previous and previous.get("code") in (404, 410):
        return "unavailable"
    if 200 <= code < 300:
        return "available"
    if 300 <= code < 400:
        if (
            destination
            and previous
            and previous.get("target")
            and previous["target"] != destination
        ):
            return "changed"
        return "redirected"
    return "unconfirmed"


def audit_seed(resources):
    snapshot = {}
    report = Path("reports/LINK_AUDIT_2026-12-10.md").read_text()
    old, broken = report.split("## Confirmed broken links")
    for part in [old, broken]:
        for url, result in re.findall(
            r"^\| `(https?://[^`]+)` \| ([^|]+) \|", part, re.M
        ):
            key = uid(canonical(url))
            if key not in resources or resources[key]["url"] != url:
                continue
            code = int(result[5:8]) if re.match(r"HTTP \d{3}", result) else 0
            status = "unavailable" if part is broken else classify(code)
            snapshot[key] = [dict(date="2026-12-10", status=status, code=code)]
    return snapshot


def health(resources):
    snapshot = audit_seed(resources)
    previous = Path("reports/health.json")
    if previous.exists():
        try:
            for key, events in json.loads(previous.read_text()).items():
                if key not in resources or not events:
                    continue
                safe = []
                for e in events[-12:]:
                    if e["status"] not in STATES:
                        continue
                    item = dict(
                        date=date.fromisoformat(e["date"]).isoformat(),
                        code=int(e["code"]),
                        status=e["status"],
                    )
                    if re.fullmatch("[a-f0-9]{16}", e.get("target", "")):
                        item["target"] = e["target"]
                    safe.append(item)
                if safe:
                    snapshot[key] = safe
        except (ValueError, KeyError, TypeError, AttributeError):
            print("Skipping unreadable health snapshot")
    for key, r in resources.items():
        r["checks"] = snapshot.get(key, [])
        if r["checks"]:
            r["status"] = r["checks"][-1]["status"]
    return snapshot


def substack(issues, feed=None):
    links = json.loads(Path("library/substack.json").read_text())
    dates = {str(i["id"]): i["date"] for i in issues}
    previous = Path("reports/prior-posts.json")
    if previous.exists():
        try:
            for key, info in json.loads(previous.read_text()).items():
                if dates.get(key) == info["date"] and isinstance(info["links"], list):
                    links.setdefault(key, info["links"])
        except (ValueError, KeyError, TypeError, AttributeError):
            print("Ignoring unreadable prior post list")
    if feed:
        try:
            for item in ET.fromstring(feed).iter("item"):
                title = item.findtext("title", "")
                m = re.fullmatch(
                    r"OSINTech['’]s Timeline \((\d+)\)\s*[-–—]\s*(\d\d\.\d\d\.\d{4})",
                    title,
                )
                if not m:
                    continue
                key = str(int(m[1]))
                if (
                    dates.get(key)
                    == datetime.strptime(m[2], "%d.%m.%Y").date().isoformat()
                    and key not in links
                ):
                    links[key] = [item.findtext("link", "")]
        except (ValueError, ET.ParseError):
            print("Substack feed unavailable")
    for i in issues:
        i["substack"] = [
            url
            for url in links.get(str(i["id"]), [])
            if re.fullmatch(r"https://osintech\.substack\.com/p/[a-zA-Z0-9_-]+", url)
        ]
