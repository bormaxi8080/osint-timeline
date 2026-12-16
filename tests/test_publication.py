"""Exercise consecutive pushes without editing the working archive."""

import json
import shutil
import subprocess
from pathlib import Path
import pytest
from PIL import Image
from tools.build_site import build
from tools.inventory import inventory
from tools.parse_issues import TOPICS
from tools.exports import cell


def test_rebuild_boundary(tmp_path, monkeypatch):
    root = Path.cwd()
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

    stage()
    build()
    assert "older" in Path("_site/search.json").read_text()
    b = issue(2, "second")
    stage()
    with pytest.raises(ValueError):
        list(inventory())
    issue(1, "corrected")
    Path("README.md").write_text(f"[Two]({b})\n\n[One]({a})")
    stage()
    build()
    for file in [
        "search.json",
        "resources.json",
        "feed.json",
        "mentions.csv",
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


def test_csv_formula():
    assert cell("  =4+4").startswith("'")
