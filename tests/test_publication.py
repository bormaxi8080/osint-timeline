"""Exercise consecutive pushes without editing the working archive."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from PIL import Image

from tools.build_site import build
from tools.editorial import check_approvals
from tools.exports import exports
from tools.inventory import inventory
from tools.parse_issues import TOPICS, uid
from tools.publication import check_feeds, check_publication


def test_feed_ids_survive_domain_and_path_change(tmp_path):
    issues = [
        {"id": n, "date": "2026-12-24", "intro": "Example"} for n in (194, 1)
    ]

    def emit(name, text):
        (tmp_path / name).write_text(text)

    for base in ("https://timeline.osintech.dev/", "https://example.org/archive/"):
        exports(issues, base, emit, lambda name, obj: emit(name, json.dumps(obj)))
        check_feeds(tmp_path, issues, base)
        items = json.loads((tmp_path / "feed.json").read_text())["items"]
        assert [item["id"] for item in items] == [
            "https://timeline.osintech.dev/issues/194/",
            "https://timeline.osintech.dev/issues/1/",
        ]
        assert "<id>https://timeline.osintech.dev/</id>" in (tmp_path / "atom.xml").read_text()


def test_rebuild_boundary(tmp_path, monkeypatch):
    root = Path.cwd()
    private = tmp_path / "private"
    private.mkdir()
    for file in ("draft.html", "proposal.md", "decisions.json", "submission.html"):
        (private / file).write_text("NEVER_INCLUDE_THIS_987654")
    monkeypatch.setenv("OSINTECH_REVIEW_HOME", str(private))
    tmp_path = tmp_path / "checkout"
    tmp_path.mkdir()
    for folder in ["web", "library", "data/brand"]:
        shutil.copytree(root / folder, tmp_path / folder)
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], check=True)
    for folder in ["data/resources", "data/timelines/img", "reports", "draft"]:
        Path(folder).mkdir(parents=True)
    for topic in TOPICS.values():
        Path("data/resources", topic["file"]).write_text("# Curated\n")
    Path("reports/LINK_AUDIT_2026-12-10.md").write_text("## Confirmed broken links\n")
    Path("VERSION").write_text("1.0.0")
    Path("library/substack.json").write_text("{}")
    for path in ("DRAFT.md", "draft/editor.md", "TEMPLATE.md", "PROMO.md"):
        Path(path).write_text("NEVER_INCLUDE_THIS_987654")
    for n in (1, 2, 3):
        Image.new("RGB", (10, 10)).save(f"data/timelines/img/0{n}.jpg")

    def issue(n, word):
        path = Path(f"data/timelines/osintech-timeline_0{n}_0{n}.01.2026.md")
        path.write_text(f"![](img/0{n}.jpg)\n\n{word} https://example.org/{word}")
        return path

    a = issue(1, "older")
    Path("README.md").write_text(f"[One]({a})")

    def stage():
        subprocess.run(
            ["git", "add", "README.md", "data", "DRAFT.md", "draft"], check=True
        )

    out = Path("_site")

    def indexed(word):
        key = uid("word:" + word)
        folder = out / "lookup/search"
        files = json.loads((folder / "index.json").read_text())["files"]
        return key[:2] in files and key in json.loads(
            (folder / (files[key[:2]] + ".json")).read_text()
        )

    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    stage()
    build()
    assert indexed("older")
    assert Path("reports/editorial.json").is_file()
    Path("reports/editorial.json").unlink()
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    b = issue(2, "second")
    stage()
    with pytest.raises(ValueError):
        list(inventory())
    issue(1, "corrected")
    Path("README.md").write_text(f"[Two]({b})\n\n[One]({a})")
    stage()
    # Even an unreadable local ledger must never be consumed in GitHub Actions.
    monkeypatch.setattr("tools.build_site.check_approvals",
                        lambda items: check_approvals(items, private))
    build()
    assert not Path("reports/editorial.json").exists()
    check_publication(out)
    assert not indexed("older") and indexed("corrected") and indexed("second")
    for file in (out / "lookup").rglob("*.json"):
        assert all(
            x not in file.read_text() for x in ["example.org", "corrected", "second"]
        )
    for file in [
        "feed.json",
        "rss.xml",
        "atom.xml",
    ]:
        body = Path("_site", file).read_text()
        assert "older" not in body and "corrected" in body and "second" in body
    assert len(json.loads(Path("_site/issues.json").read_text())) == 2
    assert not Path("_site/covers/3.webp").exists()
    assert all(
        b"NEVER_INCLUDE_THIS_987654" not in f.read_bytes()
        for f in Path("_site").rglob("*")
        if f.is_file()
    )
    assert Path("VERSION").read_text() == "1.0.0"

    for file in (
        "resources.json",
        "search.json",
        "mentions.csv",
        "bookmarks.html",
        "resources.md",
        "assets/renamed.json",
        "lookup/resources/all.zip",
    ):
        dump = out / file
        assert not dump.exists()
        dump.write_text("https://example.org/second")
        with pytest.raises(AssertionError):
            check_publication(out)
        dump.unlink()

    feed_file = out / "feed.json"
    original = feed_file.read_text()
    feed = json.loads(original)
    feed["items"][0]["resources"] = ["https://example.org/second"]
    feed_file.write_text(json.dumps(feed))
    with pytest.raises(AssertionError):
        check_publication(out)
    feed_file.write_text(original)

    folder = out / "lookup/resources"
    index = json.loads((folder / "index.json").read_text())
    shard = folder / (index["files"]["r0"] + ".json")
    shard.write_text('["https://example.org/second"]')
    with pytest.raises(AssertionError):
        check_publication(out)
