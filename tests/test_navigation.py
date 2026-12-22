from bs4 import BeautifulSoup
import pytest

from tools.build_site import BASE
from tools.navigation import apply_navigation, is_external


def test_russian_collection_preserves_links_and_language_switch():
    html = """
    <div class="collection"><p><a href="/osint-timeline/issues/180/#item">Issue 180</a> info</p>
    <a href="/osint-timeline/resources/abc/">History</a></div>
    <a hreflang="en" href="/osint-timeline/collections/telegram/">English</a>
    <a href="/osint-timeline/rss.xml">RSS</a>
    """
    labels = {"Issue 180": "Выпуск №180", " info": " подробнее", "History": "История"}
    page = apply_navigation(html, "ru/collections/telegram/", BASE, labels)
    doc = BeautifulSoup(page, "html.parser")
    issue, resource, switch, feed = doc.select("a")
    assert doc.p.get_text() == "Выпуск №180 подробнее"
    assert issue["href"] == "/osint-timeline/ru/issues/180/#item"
    assert resource["href"] == "/osint-timeline/ru/resources/abc/"
    assert resource.text == "История"
    assert switch["href"] == "/osint-timeline/collections/telegram/"
    assert feed["href"] == "/osint-timeline/rss.xml"


@pytest.mark.parametrize("href", [
    "../191/", "#e-123", "?view=calendar", "/osint-timeline/",
    "/osint-timeline", BASE + "search/?q=Magika",
    "//bormaxi8080.github.io/osint-timeline/resources/",
])
def test_timeline_links(href):
    assert not is_external(href, BASE + "issues/192/", BASE)


@pytest.mark.parametrize("href", [
    "https://github.com/bormaxi8080/osint-timeline",
    "https://osintech.substack.com/p/example",
    "https://www.linkedin.com/in/osintech/",
    "//buymeacoffee.com/osintech",
    "/bormaxi8080/",
    "https://bormaxi8080.github.io/osint-timeline-other/",
    "https://bormaxi8080.github.io.example.org/osint-timeline/",
    "../../../another-project/",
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
