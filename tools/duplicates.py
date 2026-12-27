"""Local duplicate review. Only explicit decisions change versioned files."""

import argparse
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

from .identity import ALIASES, PINS, canonical, normalize, resource_id

DISTINCT = Path("library/distinct.json")


def queue(resources):
    ignored = {tuple(pair) for pair in json.loads(DISTINCT.read_text())}
    buckets = defaultdict(list)
    for rid, r in resources.items():
        u = urlsplit(normalize(r["url"]))
        buckets[u.netloc.removeprefix("www."), u.path.rstrip("/"), u.query, u.fragment].append(rid)
    for group in buckets.values():
        for pair in combinations(sorted(group), 2):
            if pair not in ignored:
                yield [
                    dict(id=rid, url=resources[rid]["url"],
                         mentions=len(resources[rid]["mentions"]),
                         latest=resources[rid]["mentions"][0]["issue"])
                    for rid in pair
                ]


def write(path, data):
    path = Path(path)
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def decide(action, source, target, resources):
    old = canonical(resources[source]["url"])
    new = normalize(target) if action == "move" else canonical(resources[target]["url"])
    if old == new or new in ALIASES:
        raise ValueError("Choose distinct current URLs")
    if action == "distinct":
        pairs = json.loads(DISTINCT.read_text())
        pair = sorted([source, target])
        if pair not in pairs:
            write(DISTINCT, sorted(pairs + [pair]))
        return
    if action == "move":
        if resource_id(new) in resources or new in PINS:
            raise ValueError("Destination already exists. Review a merge instead.")
        write("library/resource_ids.json", {**PINS, new: source})
    elif action != "merge":
        raise ValueError(action)
    write("library/aliases.json", {**ALIASES, old: new})


def main():
    from .parse_issues import catalog, parse

    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list")
    for action in ("merge", "distinct", "move"):
        command = sub.add_parser(action)
        command.add_argument("source", metavar="SOURCE_ID")
        command.add_argument("target", metavar="NEW_URL" if action == "move" else "TARGET_ID")
    args = parser.parse_args()
    resources = catalog(list(parse()))
    if args.action == "list":
        print(json.dumps(list(queue(resources)), ensure_ascii=False, indent=2))
        return
    try:
        decide(args.action, args.source, args.target, resources)
    except (KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
