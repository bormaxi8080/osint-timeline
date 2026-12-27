"""Stable archive dimensions, independent of the interactive search index."""
from collections import defaultdict


def directory(resources):
    groups = defaultdict(list)
    for row in resources.values():
        groups["type", row["type"]].append(row)
        for key in set(row["topics"]):
            groups["topic", key].append(row)
    for (field, key), rows in sorted(groups.items()):
        rows.sort(key=lambda r: (r["mentions"][0]["date"], r["id"]), reverse=True)
        parts = [rows[i:i + 100] for i in range(0, len(rows), 100)]
        base = f"directory/{field}/{key}/"
        paths = [base] + [f"{base}{i}/" for i in range(2, len(parts) + 1)]
        yield dict(field=field, key=key, total=len(rows), paths=paths, parts=parts)
