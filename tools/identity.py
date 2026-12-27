"""Resource identity is separate from the current destination and original citations."""

import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote_plus, urlsplit, urlunsplit

TRACKING = {
    "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
    "utm_id", "utm_source_platform", "utm_creative_format", "utm_marketing_tactic",
    "gclid", "fbclid", "msclkid", "dclid", "mc_cid", "mc_eid",
}
ALIASES = json.loads(Path("library/aliases.json").read_text())
PINS = json.loads(Path("library/resource_ids.json").read_text())


def uid(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def clean_url(url):
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname or u.username is not None:
        raise ValueError("Unexpected URL")
    # Do not decode/re-encode values, reorder duplicate keys or alter fragments.
    parts = u.query.split("&")
    kept = [part for part in parts if unquote_plus(part.partition("=")[0]).lower() not in TRACKING]
    return url if kept == parts else u._replace(query="&".join(kept)).geturl()


def normalize(url):
    u = urlsplit(clean_url(url))
    path = u.path if u.path != "/" else ""
    if u.hostname == "github.com" and re.fullmatch(r"/[\w.-]+/[\w.-]+/?", path):
        path = path.rstrip("/").lower().removesuffix(".git")
    return urlunsplit((u.scheme, u.netloc.lower(), path, u.query, u.fragment))


def canonical(url):
    key = normalize(url)
    seen = set()
    while key in ALIASES:
        if key in seen:
            raise ValueError(f"Circular resource alias: {key}")
        seen.add(key)
        key = normalize(ALIASES[key])
    return key


def resource_id(url):
    key = canonical(url)
    return PINS.get(key, uid(key))


def redirects(resources):
    """Flatten historical paths directly onto live cards, never onto other redirects."""
    result = {}
    for url in ALIASES.keys() | PINS.keys():
        if normalize(url) != url:
            raise ValueError(f"Expected normalized URL: {url}")
        target = resource_id(url)
        if target not in resources:
            continue
        for old in {uid(url), PINS.get(url, target)} - {target}:
            if old in resources or result.setdefault(old, target) != target:
                raise ValueError(f"Conflicting resource redirect: {old}")
    return result


for key, value in PINS.items():
    if not re.fullmatch("[0-9a-f]{16}", value):
        raise ValueError(f"Invalid resource ID for {key}")
