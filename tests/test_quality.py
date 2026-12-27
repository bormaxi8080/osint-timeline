import json
from pathlib import Path

import pytest

from tools import duplicates, identity
from tools.identity import canonical, clean_url, redirects, resource_id, uid
from tools.parse_issues import catalog, entries


def issue(text, number=1):
    return dict(id=number, date="2026-01-01", entries=list(entries(text, number)))


def test_query_identity():
    url = "https://EXAMPLE.org/A?a=1+2&utm_source=s&a=%2B&blank=&GCLID=3&ref=keep#Part"
    assert clean_url(url) == "https://EXAMPLE.org/A?a=1+2&a=%2B&blank=&ref=keep#Part"
    assert canonical("https://github.com/Org/Repo.GIT/?utm_campaign=x") == "https://github.com/org/repo"
    for a, b in [("A", "a"), ("a?id=1", "a?id=2"), ("a#x", "a#y"),
                 ("a?utm_custom=z", "a"), ("a?ref=1", "a"), ("a", "b")]:
        assert resource_id("https://example.org/" + a) != resource_id("https://example.org/" + b)
    assert canonical("https://github.com/Org/Repo/blob/Main/A") == "https://github.com/Org/Repo/blob/Main/A"


def test_entry_corrections():
    raw = "One [A](https://example.org/x)\n\nTwo [B](https://example.org/x)"
    before = list(entries(raw))
    after = list(entries("Extra paragraph\n\n" + raw.replace("Two", "Corrected")))
    assert before[0]["anchor"] != before[1]["anchor"]
    assert [e["anchor"] for e in before] == [e["anchor"] for e in after[1:]]
    source = next(Path("data/timelines").glob("*_148_*.md")).read_text()
    corrected = list(entries("Inserted line\n\n" + source, 148))
    assert "Camoufox" in next(e["text"] for e in corrected if e["anchor"] == "e-577b9180c30542d3-148")


@pytest.fixture
def registry(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("library").mkdir()
    duplicates.DISTINCT.write_text("[]")
    monkeypatch.setattr(identity, "ALIASES", {})
    monkeypatch.setattr(identity, "PINS", {})
    monkeypatch.setattr(duplicates, "ALIASES", identity.ALIASES)
    monkeypatch.setattr(duplicates, "PINS", identity.PINS)


def test_move_and_merge_keep_original_mentions(registry):
    a, b, c = "https://a.org", "https://b.org", "https://c.org"
    issues = [issue(f"[A]({a}) and [C]({c})"), issue(f"[A]({a})", 2)]
    initial = catalog(issues)
    duplicates.decide("move", uid(a), b, initial)
    identity.ALIASES.update(json.loads(Path("library/aliases.json").read_text()))
    identity.PINS.update(json.loads(Path("library/resource_ids.json").read_text()))
    moved = catalog(issues)
    assert moved[uid(a)]["url"] == b
    assert resource_id(b) == uid(a)
    assert redirects(moved)[uid(b)] == uid(a)
    duplicates.decide("merge", uid(a), uid(c), moved)
    identity.ALIASES.update(json.loads(Path("library/aliases.json").read_text()))
    merged = catalog(issues)
    assert set(merged) == {uid(c)}
    assert redirects(merged) == {uid(a): uid(c), uid(b): uid(c)}
    assert [m["url"] for m in merged[uid(c)]["mentions"]] == [a, c, a]
    assert issues[0]["entries"][0]["resources"] == [uid(c)]
    identity.ALIASES[c] = a
    with pytest.raises(ValueError, match="Circular"):
        canonical(a)


def test_review_queue(registry):
    resources = catalog([issue("[A](https://example.org/x) [B](http://example.org/x/) "
                               "[C](https://example.org/x?id=2) [D](https://example.org/other)")])
    (pair,) = duplicates.queue(resources)
    a, b = [row["id"] for row in pair]
    with pytest.raises(ValueError):
        duplicates.decide("move", a, resources[b]["url"], resources)
    duplicates.decide("distinct", a, b, resources)
    assert not list(duplicates.queue(resources))
    assert not Path("library/aliases.json").exists()
