"""Reject links to the retired GitHub Pages project in the final site."""

import gzip
import re
from html import unescape
from pathlib import Path
from urllib.parse import unquote

OLD_SITE = re.compile(
    r"(?<![\w.-])bormaxi8080\.github\.io\.?(?::\d+)?/+osint-timeline(?![\w.-])",
    re.IGNORECASE,
)


def check_site(root):
    if not (root / "index.html").is_file():
        raise SystemExit(f"Missing site index in {root}")
    count = 0
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix in {".png", ".webp"}:
            continue
        data = path.read_bytes()
        if data.startswith(b"\x1f\x8b"):  # Pagefind stores gzip-compressed fragments.
            data = gzip.decompress(data)
        count += 1
        text = data.decode("utf-8", errors="replace")
        text = unescape(unquote(text)).replace(r"\/", "/")
        if "bormaxi8080" not in text.lower():
            continue
        match = OLD_SITE.search(text)
        if match:
            line = text.count("\n", 0, match.start()) + 1
            raise SystemExit(
                f"{path}:{line}: obsolete Pages URL {match.group()}. "
                "Use https://timeline.osintech.dev/ instead."
            )
    print(f"Checked {count} files for obsolete Pages URLs.")


if __name__ == "__main__":
    check_site(Path("_site"))
