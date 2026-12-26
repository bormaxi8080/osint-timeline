from bs4 import BeautifulSoup
import pytest

from tools.build_site import BASE
from tools.navigation import apply_navigation, is_external


def test_russian_collection_preserves_links_and_language_switch():
    html = """
    <div class="collection"><p><a href="/issues/180/#item">Issue 180</a> info</p>
    <a href="/resources/abc/">History</a></div>
    <a hreflang="en" href="/collections/telegram/">English</a>
    <a href="/rss.xml">RSS</a>
    """
    labels = {"Issue 180": "Выпуск №180", " info": " подробнее", "History": "История"}
    page = apply_navigation(html, "ru/collections/telegram/", BASE, labels)
    doc = BeautifulSoup(page, "html.parser")
    issue, resource, switch, feed = doc.select("a")
    assert doc.p.get_text() == "Выпуск №180 подробнее"
    assert issue["href"] == "/ru/issues/180/#item"
    assert resource["href"] == "/ru/resources/abc/"
    assert resource.text == "История"
    assert switch["href"] == "/collections/telegram/"
    assert feed["href"] == "/rss.xml"


@pytest.mark.parametrize("href", [
    "../191/", "#e-123", "?view=calendar", "/",
    "../../../another-project/", BASE + "search/?q=Magika",
    "//timeline.osintech.dev/resources/",
])
def test_timeline_links(href):
    assert not is_external(href, BASE + "issues/192/", BASE)


@pytest.mark.parametrize("href", [
    "https://github.com/bormaxi8080/osint-timeline",
    "https://osintech.substack.com/p/example",
    "https://www.linkedin.com/in/osintech/",
    "//buymeacoffee.com/osintech",
    "https://osintech.dev/",
    "https://bormaxi8080.github.io/osint-timeline-other/",
    "https://bormaxi8080.github.io.example.org/",
    "https://timeline.osintech.dev.example.org/",
])
def test_other_destinations(href):
    assert is_external(href, BASE + "issues/192/", BASE)


def test_policy_preserves_link_details_and_downloads():
    html = """
    <a href="https://example.org/?a=1&amp;b=2#L47" rel="nofollow">Source</a>
    <a href="#section" target="_blank">Contents</a>
    <a href="../issues.bib" download>BibTeX</a>
    """
    result = BeautifulSoup(apply_navigation(html, "about/", BASE), "html.parser")
    source, contents, download = result.find_all("a")
    assert source["href"] == "https://example.org/?a=1&b=2#L47"
    assert source["target"] == "_blank"
    assert set(source["rel"]) == {"noopener", "noreferrer", "nofollow"}
    assert "target" not in contents.attrs
    assert "target" not in download.attrs
    assert download.has_attr("download") and download["href"] == "../issues.bib"


def test_project_subpath_boundary():
    base = "https://bormaxi8080.github.io/osint-timeline/"
    for link in ("/bormaxi8080/", "../../../another-project/"):
        assert is_external(link, base + "issues/192/", base)
