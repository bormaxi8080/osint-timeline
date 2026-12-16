from bs4 import BeautifulSoup
import pytest

from tools.build_site import BASE
from tools.navigation import apply_navigation, is_external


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
    <a href="../resources.json" download>Resources JSON</a>
    """
    result = BeautifulSoup(apply_navigation(html, "about/", BASE), "html.parser")
    source, contents, download = result.find_all("a")
    assert source["href"] == "https://example.org/?a=1&b=2#L47"
    assert source["target"] == "_blank"
    assert set(source["rel"]) == {"noopener", "noreferrer", "nofollow"}
    assert "target" not in contents.attrs
    assert "target" not in download.attrs
    assert download.has_attr("download") and download["href"] == "../resources.json"
