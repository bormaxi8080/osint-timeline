"""Regression tests for the rights inventory's cover matching."""
from pathlib import Path
import runpy

import pytest

rights = runpy.run_path(str(Path(__file__).resolve().parents[1] / ".github/check_rights.py"))
review_changes = rights["review_changes"]
IMG = "data/timelines/img/"


def test_cover_renumbering_with_new_artwork():
    old = {IMG + "194.jpeg": "a", IMG + "195.jpg": "b", IMG + "196.jpg": "c"}
    new = {IMG + "216.jpeg": "a", IMG + "195.jpg": "c", IMG + "196.jpg": "b",
           IMG + "194.jpg": "d"}
    moves, pending = review_changes(old, new)
    assert len(moves) == 3
    assert pending == [IMG + "194.jpg"]
    del new[IMG + "194.jpg"]
    assert review_changes(old, new)[1] == []


def test_cover_copies_do_not_inherit_review():
    a, b, c = (IMG + f"{i}.jpg" for i in range(3))
    assert review_changes({a: "x"}, {a: "x", b: "x"}) == ([], [b])
    assert review_changes({a: "x"}, {b: "x", c: "x"}) == ([(a, b)], [c])
    assert review_changes({a: "x", b: "x"}, {a: "x"}) == ([], [b])
    assert review_changes({a: "x"}, {a: "y"}) == ([], [a])


@pytest.mark.parametrize("target", [
    "data/brand/2.jpg", IMG + "nested/2.jpg", IMG + "banner.jpg",
    IMG + "2.png", "LICENSE", "package.json",
])
def test_other_moves_still_require_review(target):
    source = IMG + "1.jpg"
    assert review_changes({source: "x"}, {target: "x"}) == ([], sorted([source, target]))


def test_jpeg_extension_alias():
    a, b = IMG + "1.jpeg", IMG + "2.jpg"
    assert review_changes({a: "x"}, {b: "x"}) == ([(a, b)], [])


def test_pending_cover_is_pinned_and_blocks_publication():
    check = rights["check_pending"]
    cover = {IMG + "194.jpg": "x"}
    check(cover, {}, cover, {193})
    with pytest.raises(SystemExit, match="before publishing"):
        check(cover, {}, cover, {194})
    for current, expected in [({}, {}), ({IMG + "194.jpg": "y"}, {}), (cover, cover)]:
        with pytest.raises(SystemExit, match="Invalid pending"):
            check(current, expected, cover, set())
    with pytest.raises(SystemExit, match="Invalid pending"):
        check({"LICENSE": "x"}, {}, {"LICENSE": "x"}, set())
