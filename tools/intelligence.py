"""Evidence-backed resource profiles and issue-level history, derived at build time."""

import json
import re
from collections import Counter, defaultdict
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlsplit

from .identity import ALIASES, resource_id

GAP_DAYS = 180
APPEARANCES = ("New", "Repeated", "Rediscovered")
SINGULAR = dict(
    zip(
        APPEARANCES,
        ("First appearance", "Repeat appearance", "Return after a gap"),
        strict=True,
    )
)
EVENTS = {"Updated", "Moved", "Discontinued"}
FIELDS = {
    "author": "Author",
    "organization": "Organization",
    "site": "Official site",
    "documentation": "Documentation",
    "repository": "Repository",
    "license": "License",
    "platforms": "Platforms",
    "interface": "Interface",
    "pricing": "Pricing",
    "open_source": "Open source",
}
INTERFACES = {"CLI", "Web", "API", "Desktop", "Browser extension"}
URL_FIELDS = {"site", "documentation", "repository"}


def web(url):
    u = urlsplit(url)
    if (
        u.scheme not in {"https", "http"}
        or not u.hostname
        or u.username is not None
        or any(c.isspace() or c == "\\" for c in url)
    ):
        raise ValueError(f"Invalid evidence URL: {url}")
    _ = u.port  # Validate port syntax before rendering links.
    return url


def validate(profiles):
    for rid, profile in profiles.items():
        if not re.fullmatch("[0-9a-f]{16}", rid):
            raise ValueError(f"Invalid profile ID: {rid}")
        date.fromisoformat(profile["reviewed"])
        if profile.keys() - {"reviewed", "facts", "former", "events", "alternatives"}:
            raise ValueError(f"Unknown profile keys for {rid}")
        seen = set()
        for group in profile.get("facts", []):
            web(group["source"])
            for field, value in group["values"].items():
                if field not in FIELDS or field in seen:
                    raise ValueError(f"Unknown or duplicate field: {field}")
                seen.add(field)
                if field == "open_source":
                    if not isinstance(value, bool):
                        raise ValueError(field)
                elif field in ("platforms", "interface"):
                    if (
                        not isinstance(value, list)
                        or not value
                        or not all(isinstance(v, str) and v.strip() for v in value)
                    ):
                        raise ValueError(field)
                    if field == "interface" and not set(value) <= INTERFACES:
                        raise ValueError(field)
                elif not isinstance(value, str) or not value.strip():
                    raise ValueError(field)
                elif field in URL_FIELDS:
                    web(value)
        for old in profile.get("former", []):
            web(old["source"])
            if "name" in old and (
                not isinstance(old["name"], str) or not old["name"].strip()
            ):
                raise ValueError("Invalid former name")
            if not old.get("name") and not old.get("url"):
                raise ValueError("Missing former name or address")
            if "url" in old:
                web(old["url"])
        for event in profile.get("events", []):
            if "issue" in event and (
                type(event["issue"]) is not int or event["issue"] < 1
            ):
                raise ValueError("An event must reference a positive issue number")
            if event["kind"] not in EVENTS or (
                event["kind"] == "Updated" and not event.get("issue")
            ):
                raise ValueError(f"Invalid event for {rid}")
            web(event["source"])
        for alt in profile.get("alternatives", []):
            if alt["id"] == rid or not re.fullmatch("[0-9a-f]{16}", alt["id"]):
                raise ValueError("Invalid alternative")
            web(alt["source"])


def changes(before, after):
    """Return plain text spans so the template escapes source material."""
    a, b = before.split(), after.split()
    if a == b:
        return []
    return [
        (a[i:j], b[k:l])
        for tag, i, j, k, l in SequenceMatcher(None, a, b).get_opcodes()
        if tag != "equal"
    ]


def annotate_history(resource, events, counts):
    grouped = defaultdict(list)
    for m in resource["mentions"]:
        grouped[m["issue"]].append(m)
    event_issues = {event["issue"] for event in events if "issue" in event}
    if event_issues - grouped.keys():
        raise ValueError(f"Event without a mention for {resource['id']}")
    previous = None
    prior = None
    resource["activity"] = {}
    for number, mentions in sorted(
        grouped.items(), key=lambda x: (x[1][0]["date"], x[0])
    ):
        current = date.fromisoformat(mentions[0]["date"])
        gap = (current - previous).days if previous else None
        status = (
            "New" if gap is None else "Rediscovered" if gap >= GAP_DAYS else "Repeated"
        )
        evidence = [event for event in events if event.get("issue") == number]
        counts[number][status] += 1
        if any(event["kind"] == "Updated" for event in evidence):
            counts[number]["Updated"] += 1
        resource["activity"][number] = dict(
            status=status, label=SINGULAR[status], gap=gap, events=evidence
        )
        # Compare against the first citation in the preceding distinct issue.
        for mention in mentions:
            mention["diff"] = changes(prior["text"], mention["text"]) if prior else []
            mention["prior"] = prior["issue"] if prior else None
        prior = mentions[0]
        previous = current


def inferred_repository(url):
    u = urlsplit(url)
    if u.hostname == "github.com" and re.fullmatch(
        r"/[\w.-]+/[\w.-]+(?:\.git)?/?", u.path
    ):
        return "https://github.com" + u.path.rstrip("/").removesuffix(".git")


def enrich(issues, resources, comparisons, profiles=None):
    if profiles is None:
        profiles = json.loads(Path("library/profiles.json").read_text())
    validate(profiles)
    counts = {i["id"]: Counter() for i in issues}
    related = defaultdict(set)
    alternatives = defaultdict(dict)
    retired = defaultdict(list)
    for old in ALIASES:
        retired[resource_id(old)].append(old)
    for slug, pair in comparisons.items():
        left, right = pair[2][0], pair[3][0]
        if left in resources and right in resources:
            alternatives[left][right] = slug
            alternatives[right][left] = slug
    for rid, r in resources.items():
        profile = profiles.get(rid, {})
        r["reviewed"] = profile.get("reviewed")
        values = {
            k: (v, group["source"])
            for group in profile.get("facts", [])
            for k, v in group["values"].items()
        }
        r["facts"] = []
        for key, label in FIELDS.items():
            if key in values:
                value, source = values[key]
                if isinstance(value, bool):
                    value = "Yes" if value else "No"
                r["facts"].append(
                    dict(
                        label=label,
                        source=source,
                        url=key in URL_FIELDS,
                        parts=value if isinstance(value, list) else [value],
                    )
                )
        r["inferred_repo"] = (
            None if "repository" in values else inferred_repository(r["url"])
        )
        r["former"] = profile.get("former", [])
        r["retired"] = sorted(set(retired[rid]) - {x.get("url") for x in r["former"]})
        r["events"] = profile.get("events", [])
        annotate_history(r, r["events"], counts)
        for alt in profile.get("alternatives", []):
            if alt["id"] in resources:
                alternatives[rid][alt["id"]] = alt["source"]
        r["alternatives"] = alternatives[rid]
        for topic in set(r["topics"]):
            related[topic, r["type"]].add(rid)
    for rid, r in resources.items():
        shared = Counter()
        for topic in set(r["topics"]):
            shared.update(related[topic, r["type"]])
        candidates = (
            k
            for k in shared
            if k != rid
            and k not in r["alternatives"]
            and resources[k]["status"] != "unavailable"
            and not any(e["kind"] == "Discontinued" for e in resources[k]["events"])
        )
        best = sorted(
            candidates, key=lambda k: (-shared[k], -len(resources[k]["activity"]), k)
        )[:3]
        r["related"] = [
            (k, sorted(set(r["topics"]) & set(resources[k]["topics"]))) for k in best
        ]
    for issue in issues:
        count = counts[issue["id"]]
        issue["summary"] = [(key, count[key]) for key in (*APPEARANCES, "Updated")]
        issue["resource_count"] = sum(count[key] for key in APPEARANCES)
