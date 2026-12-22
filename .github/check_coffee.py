"""Check a public OSINTech release. Run from the project root with Python 3.9+."""
import argparse
import base64
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re

URL = "https://buymeacoffee.com/osintech"
PUBLISH = Path("_site")
LABEL = "Buy Me a Coffee"
# OSINTech 1.17.0 — only the default Yellow artwork is used here.
BADGES = {"f0f3759c11cd61db60f44665f8afcf3e5d84f1c879265a5dfe104c30917b6183"}


def check_readme(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[ \t]*$", "", text)
    intro = re.split(r"(?m)^#{2,6}\s", text, maxsplit=1)[0]
    pattern = r"^ {0,3}\[!\[Buy Me a Coffee\]\(([^\s)]+)\)\]\(" + re.escape(URL) + r"\)[ \t]*$"
    match = re.search(pattern, intro, re.M)
    if not match or not re.search(r"(?m)^# [^\n]+", intro[:match.start()]):
        raise ValueError(f"{path}: add the linked badge before the first subsection")
    badge = path.parent / match[1]
    if badge.suffix != ".svg" or hashlib.sha256(badge.read_bytes()).hexdigest() not in BADGES:
        raise ValueError(f"{path}: use the approved Buy Me a Coffee SVG")


class Header(HTMLParser):
    def __init__(self, root):
        super().__init__()
        self.root = root
        self.stack = []
        self.active = False
        self.found = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = ("hidden" in a or a.get("aria-hidden") == "true" or tag in ("template", "noscript")
                  or re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", a.get("style") or "", re.I))
        if tag == "img" and self.active and not hidden and not self.hidden():
            src = a.get("src") or ""
            if src.startswith("data:image/svg+xml;base64,"):
                raw = base64.b64decode(src.split(",", 1)[1], validate=True)
            else:
                # The library serves all pages below the same Pages project prefix.
                if src.startswith("/osint-timeline/"):
                    raw = (PUBLISH / src.removeprefix("/osint-timeline/")).read_bytes()
                else:
                    raw = (self.root / src).read_bytes()
            if a.get("alt") == LABEL and hashlib.sha256(raw).hexdigest() in BADGES:
                self.found = True
        if tag in ("img", "input", "meta", "link", "hr", "br", "source", "wbr", "area",
                   "base", "col", "embed", "param", "track"):
            return
        self.stack.append((tag, bool(hidden)))
        if tag == "a":
            classes = (a.get("class") or "").split()
            if "os-coffee" in classes or a.get("href") == URL:
                if (a.get("href") != URL or a.get("target") != "_blank"
                        or not {"noopener", "noreferrer"} <= set((a.get("rel") or "").split())
                        or "onclick" in a):
                    raise ValueError("Use the OSINTech URL, target=_blank and rel=noopener noreferrer")
            self.active = ("os-coffee" in classes and not self.hidden()
                           and any(t == "header" for t, _ in self.stack))

    def hidden(self):
        return any(hidden for _, hidden in self.stack)

    def handle_endtag(self, tag):
        if tag == "a":
            self.active = False
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break


def check_site(path):
    parser = Header(path.parent)
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    if not parser.found:
        raise ValueError(f"{path}: add the visible os-coffee link in the site header")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--readme", action="append", type=Path)
    cli.add_argument("--site", action="append", type=Path, help="Built HTML entry point, repeat for translations")
    args = cli.parse_args()
    try:
        for file in args.readme or [Path("README.md"), *sorted(Path(".").glob("README.*.md"))]:
            check_readme(file)
        defaults = ["index.html", "docs/index.html", "web/index.html", "site/index.html",
                    "dist/index.html", "build/index.html", "public/index.html", "_site/index.html"]
        for file in args.site or [Path(name) for name in defaults if Path(name).is_file()]:
            check_site(file)
    except (OSError, ValueError) as error:
        cli.error(str(error))
    print("Buy Me a Coffee checks passed")
