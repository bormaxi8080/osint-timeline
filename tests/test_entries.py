import pytest
from tools.parse_issues import entries, canonical, catalog, parse, uid


def test_old_inline_format_and_inert_html():
    records = list(
        entries(
            "```Name``` — https://example.org/a\n\n----\n\n<script>alert(1)</script>"
        )
    )
    assert records[0]["links"][0]["url"] == "https://example.org/a"
    assert "<script>" not in records[-1]["html"]
    assert len(records) == 3


def test_link_identity():
    assert canonical("https://github.com/Google/MAGIKA/") == canonical(
        "https://github.com/google/magika"
    )
    assert canonical("https://example.org/A") != canonical("https://example.org/a")
    assert canonical("https://example.org/?id=3") != canonical(
        "https://example.org/?id=2"
    )


def test_reject_editorial_path():
    with pytest.raises(ValueError):
        list(entries("[secret](../../DRAFT.md)"))


def test_history_and_sections():
    items = list(parse())
    resources = catalog(items)
    mentions = resources[uid("https://github.com/google/magika")]["mentions"]
    assert {(105, 85), (47, 77)} <= {(m["issue"], m["line"]) for m in mentions}
    assert len(resources) > 4800
    for i in items:
        records = i["entries"]
        assert any(e["links"] and not e["editorial"] for e in records)
        assert len({e["anchor"] for e in records}) == len(records)
    assert not any(
        r["url"] == "https://osintech.substack.com" for r in resources.values()
    )
