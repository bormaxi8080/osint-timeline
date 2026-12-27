"""Local editorial storage and self-contained HTML. Private state stays outside CI."""

import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .identity import canonical

HOME = Path(
    os.getenv("OSINTECH_REVIEW_HOME", Path.home() / ".local/share/osintech-review")
)
ROOT = Path(__file__).resolve().parents[1]


def now():
    return datetime.now(UTC).replace(microsecond=0)


def check_approvals(issues, folder=HOME):
    """Block local builds before changing output. Never read editorial state in CI."""
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        return
    ledger = Path(folder).expanduser() / "decisions.json"
    if not ledger.exists():
        return
    external(ledger)
    latest = {canonical(d["url"]): d for d in read(ledger)}
    for issue in issues:
        for entry in issue["entries"]:
            for link in entry["links"]:
                d = latest.get(canonical(link["url"]))
                if d and d["action"] != "approve":
                    raise ValueError(
                        f"Review required in issue {issue['id']} at line {link['line']}"
                    )


def external(path):
    path = Path(path).expanduser().resolve()
    if path.is_relative_to(ROOT) or any(
        (p / ".git").exists() for p in (path, *path.parents)
    ):
        raise ValueError("Choose a private path outside Git")
    return path


def workspace(path):
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        raise ValueError("Editorial commands run locally only")
    folder = external(path)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    return folder


def read(path, default=None):
    if path.is_symlink():
        raise ValueError("Refusing linked editorial file")
    return json.loads(path.read_text()) if path.exists() else default


def save(path, value):
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    external(path.parent)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=path.parent, delete=False, encoding="utf8"
    ) as f:
        f.write(value)
    os.replace(f.name, path)


def web_url(url):
    canonical(url)
    if any(c.isspace() or ord(c) < 32 or c in "<>\\" for c in url):
        raise ValueError("Invalid URL")
    _ = urlsplit(url).port  # Reject malformed and out-of-range ports.
    return url


def report(path, **context):
    env = Environment(
        loader=FileSystemLoader(ROOT / "tools"),
        autoescape=True,
        undefined=StrictUndefined,
    )
    save(path, env.get_template("review.html").render(**context))


def decisions(folder, url):
    return [
        r
        for r in read(folder / "decisions.json", [])
        if canonical(r["url"]) == canonical(url)
    ]
