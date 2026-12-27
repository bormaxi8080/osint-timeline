import gzip

import pytest

from tools.check_legacy_urls import check_site

OLD = "bormaxi8080.github.io" + "/osint-timeline"


@pytest.mark.parametrize(
    "file, link",
    [
        ("ru/index.html", f'<a href="https://{OLD}/ru/issues/194/">'),
        ("rss.xml", f"<link>http://{OLD}</link>"),
        ("atom.xml", f'<link href="//{OLD.upper()}?q=1"/>'),
        ("feed.json", "https://" + OLD.replace("/", r"\/") + "#issue"),
        ("sitemap.xml", OLD.replace("/", "&#47;")),
        ("assets/app.js", OLD.replace("/", "%2F")),
        ("pagefind/fragment/a.pf_fragment", f"https://{OLD}/"),
    ],
)
def test_reject_old_site(tmp_path, file, link):
    (tmp_path / "index.html").write_text("Home")
    path = tmp_path / file
    path.parent.mkdir(parents=True, exist_ok=True)
    content = ("first line\n" + link).encode()
    path.write_bytes(gzip.compress(content) if file.startswith("pagefind/") else content)
    with pytest.raises(SystemExit) as error:
        check_site(tmp_path)
    assert f"{file}:2: obsolete Pages URL" in str(error.value)


def test_allow_current_site_and_unrelated_links(tmp_path):
    (tmp_path / "index.html").write_text(
        "https://timeline.osintech.dev/ https://github.com/bormaxi8080/osint-timeline "
        f"https://{OLD}-demo/ https://other.{OLD}/ https://bormaxi8080.github.io/other/"
    )
    check_site(tmp_path)
