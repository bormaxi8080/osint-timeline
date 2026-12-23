"""Apply the same tab policy to templates and rendered Markdown, without JavaScript."""

import re
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup


def is_external(href, page_url, site_url):
    target = urlsplit(urljoin(page_url, href))
    if target.scheme not in {"http", "https"}:
        return False
    site = urlsplit(site_url)
    # Other projects share the same GitHub Pages host.
    return not (
        target.hostname == site.hostname
        and target.scheme == site.scheme
        and (target.port or 443) == (site.port or 443)
        and (target.path == site.path.rstrip("/") or target.path.startswith(site.path))
    )


def apply_navigation(html, path, site_url, translations=None):
    page_url = urljoin(site_url, path)
    doc = BeautifulSoup(html, "html.parser")
    root = urlsplit(site_url).path
    if translations and path.startswith("ru/collections/"):
        for row in doc.select(".collection tr[data-source]"):
            for node in row.select("td")[1:]:
                for part in node.find_all(string=True, recursive=False):
                    if part in translations:
                        part.replace_with(translations[part])
        for cell in doc.select(
            ".collection th, .collection h1, .collection h2, .collection > p, "
            ".collection a[href^='#'], .collection a[href^='/'][href*='/resources/']"
        ):
            if cell.find("a"):
                # Preserve embedded links and emphasis in translated notes.
                for node in cell.find_all(string=True):
                    if node in translations:
                        node.replace_with(translations[node])
                continue
            text = cell.get_text()
            key = re.sub(r"^\d+\.\s*", "", text)
            if key in translations:
                cell.string = text[:len(text) - len(key)] + translations[key]
    for link in doc.find_all("a", href=True):
        if is_external(link["href"], page_url, site_url):
            link["target"] = "_blank"
            link["rel"] = list(
                dict.fromkeys([*link.get("rel", []), "noopener", "noreferrer"])
            )
        else:
            link.attrs.pop("target", None)
            # Markdown and generated collection links can contain absolute English URLs.
            if translations and not link.has_attr("hreflang") and not link["href"].startswith("#"):
                target = urlsplit(urljoin(page_url, link["href"]))
                relative = target.path.removeprefix(root)
                if target.path.endswith("/") and not relative.startswith("ru/"):
                    link["href"] = target._replace(
                        scheme="", netloc="", path=root + "ru/" + relative
                    ).geturl()
    return str(doc)
