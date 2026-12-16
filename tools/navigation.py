"""Apply the same tab policy to templates and rendered Markdown, without JavaScript."""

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


def apply_navigation(html, path, site_url):
    page_url = urljoin(site_url, path)
    doc = BeautifulSoup(html, "html.parser")
    for link in doc.find_all("a", href=True):
        if is_external(link["href"], page_url, site_url):
            link["target"] = "_blank"
            link["rel"] = list(
                dict.fromkeys([*link.get("rel", []), "noopener", "noreferrer"])
            )
        else:
            link.attrs.pop("target", None)
    return str(doc)
