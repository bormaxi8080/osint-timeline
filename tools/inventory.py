"""Select tracked, README-listed issues and their matching art. Run from repo root."""

import re
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

from scripts.validate_repository import parse_markdown, resolve

REPO = "bormaxi8080/osint-timeline"
ISSUE = re.compile(r"data/timelines/osintech-timeline_(\d+)_(\d\d\.\d\d\.\d{4})\.md")


def tracked():
    return set(
        subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    ) - {""}


def select(files, readme):
    listed = {
        resolve("README.md", r.url, REPO, "main")[0] for r in parse_markdown(readme)[0]
    }
    seen = set()
    for path in sorted(files & listed):
        m = ISSUE.fullmatch(path)
        if not m:
            continue
        number = int(m[1])
        if number in seen or not number:
            raise ValueError(path)
        seen.add(number)
        yield number, datetime.strptime(m[2], "%d.%m.%Y").date().isoformat(), path


def inventory():
    files = tracked()
    issues = sorted(select(files, Path("README.md").read_text()), reverse=True)
    expected = {x for x in files if re.fullmatch(r"data/timelines/[^/]+\.md", x)}
    if not issues or expected != {x[2] for x in issues}:
        raise ValueError("Issue list differs from README or invalid filename")
    for n, date, path in issues:
        src = Path(path)
        if src.is_symlink() or src.resolve() != src.absolute():
            raise ValueError(path)
        text = src.read_text()
        covers = [
            str(src.parent / r.url)
            for r in parse_markdown(text)[0]
            if r.image and re.fullmatch(r"img/\d+\.(?:jpg|jpeg|png|webp)", r.url)
        ]
        if (
            len(covers) != 1
            or covers[0] not in files
            or int(Path(covers[0]).stem) != n
            or Path(covers[0]).is_symlink()
        ):
            raise ValueError(f"Expected one tracked matching cover: {path}")
        yield dict(
            id=n, date=date, path=path, cover=covers[0], structured="\n## " in text
        )


if __name__ == "__main__":
    items = list(inventory())
    print(len(items), "issues", Counter(i["date"][:4] for i in items))
    print(sum(i["structured"] for i in items), "with sections")
    print(len({i["cover"] for i in items}), "public covers")
