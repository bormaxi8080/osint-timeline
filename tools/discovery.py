"""Public search postings, never a second copy of the source catalog.

Rows represent individual entries or individual mentions. Offsets index words
within one row. Lookup hashes route requests, they are not encryption.
"""

import json
import re
from collections import defaultdict
from functools import lru_cache
from urllib.parse import urlsplit

from .parse_issues import uid

BLOCK = 60
STRIDE = 100_000


def fingerprint(payload):
    return uid(json.dumps(payload, separators=(",", ":"), sort_keys=True))


def documents(records, catalog):
    for record in records:
        if catalog:
            for mention in record["mentions"]:
                yield record, mention, record["id"], [mention["url"]]
        else:
            anchor = record["path"].partition("#")[2]
            yield record, record, anchor, record.get("urls", [])


def profile_keys(record):
    """Only reviewed facts supply profile filters. GitHub also accepts direct links."""
    fields = {"Organization": "org", "Platforms": "platform", "License": "license"}
    for fact in record.get("facts", []):
        label = fact["label"]
        for part in fact["parts"]:
            if label in fields:
                yield fields[label] + ":" + part.lower()
            elif label == "Interface" and part == "API":
                yield "has:api"
            elif label == "Repository" and urlsplit(part).hostname == "github.com":
                yield "has:github"
    if any(urlsplit(m["url"]).hostname in {"github.com", "www.github.com"}
           for m in record["mentions"]):
        yield "has:github"


def build_index(mode, records, data):
    catalog = mode == "resources"
    terms = defaultdict(lambda: defaultdict(list))
    facets = defaultdict(list)
    refs, issues = [], []
    groups = defaultdict(list)

    @lru_cache(maxsize=100_000)
    def posting(key):
        digest = uid(key)
        return terms[digest[:2]][digest]

    for row, (record, item, ref, urls) in enumerate(documents(records, catalog)):
        refs.append(ref)
        issues.append(item["issue"])
        if catalog:
            groups[ref].append(row)
            for key in sorted(set(profile_keys(record))):
                posting(key).append(row * STRIDE)
            activity = record.get("activity", {}).get(item["issue"])
            if activity:
                posting("is:" + activity["status"].lower()).append(row * STRIDE)
        facets["type:" + record["type"]].append(row)
        for topic in record["topics"]:
            facets["topic:" + topic].append(row)
        statuses = [record["status"]] if catalog else record.get("statuses", [])
        for status in set(statuses):
            facets["status:" + status].append(row)

        # Index suffixes for domain: queries without shipping a domain list.
        suffixes = set()
        for url in urls:
            host = urlsplit(url).hostname
            if host:
                labels = host.split(".")
                suffixes.update(".".join(labels[i:]) for i in range(len(labels)))
        for suffix in suffixes:
            posting("domain:" + suffix).append(row * STRIDE)

        fields = [
            record.get("name") or record.get("title"),
            item["date"],
            item["text"],
            *urls,
            *record["topics"],
        ]
        offset = 0
        for field in fields:
            for word in re.findall(r"[^\W_]+", field.lower()):
                position = row * STRIDE + offset
                posting("word:" + word).append(position)
                # Also support abbreviated names without a plaintext vocabulary.
                for length in range(3, min(len(word), 10)):
                    posting("prefix:" + word[:length]).append(position)
                offset += 1
            offset += 1  # Phrases cannot cross field boundaries.
        if offset >= STRIDE:
            raise ValueError("Search entry exceeds the word-position limit")

    folder = f"lookup/{mode}/"
    files = {}

    def save(key, payload):
        name = fingerprint(payload)
        files[key] = name
        data(folder + name + ".json", payload)

    for bucket, entries in sorted(terms.items()):
        save(bucket, entries)
    for start in range(0, len(refs), BLOCK):
        save("r" + str(start // BLOCK), refs[start : start + BLOCK])
    manifest = {
        "files": files,
        "stride": STRIDE,
        "block": BLOCK,
        "issues": issues,
        "facets": facets,
        "repeats": [rows for rows in groups.values() if len(rows) > 1],
    }
    data(folder + "index.json", manifest)
    return uid(json.dumps(manifest, sort_keys=True))
