from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_repository import audit, parse_markdown, resolve, escape, main

REPO = "bormaxi8080/osint-timeline"
CONFIG = {"repository": {"owner": "bormaxi8080", "name": "osint-timeline", "branch": "main"}}


def test_relative_paths():
    assert resolve("resources/a.md", "../timelines/a.md", REPO, "main") == ("timelines/a.md", "", "local")
    assert resolve("README.md", "./a%20b.md#hello", REPO, "main") == ("a b.md", "hello", "local")
    assert resolve("README.md", "#hello", REPO, "main") == ("README.md", "hello", "local")
    assert resolve("README.md", "../a.md", REPO, "main")[2] == "escape"


def test_repository_urls():
    assert resolve("README.md", "https://github.com/" + REPO + "/blob/main/img/a.png", REPO, "main")[0] == "img/a.png"
    assert resolve("README.md", "https://raw.githubusercontent.com/" + REPO + "/main/img/a.png", REPO, "main")[0] == "img/a.png"
    assert resolve("README.md", "https://github.com/" + REPO + "/blob/old/a.md", REPO, "main")[2] == "historical"
    assert resolve("README.md", "https://example.com/a.md", REPO, "main")[2] == "external"


def test_markdown_parser():
    refs, anchors = parse_markdown("# Hello World\n# Hello World\n\n[ref][a] ![x](pic.png) <img src='other.png'>\n\n[a]: target.md\n\n~~~\n[bad](not-a-link.md)\n~~~\n")
    assert {r.url for r in refs} == {"target.md", "pic.png", "other.png"}
    assert {r.url for r in refs if r.image} == {"pic.png", "other.png"}
    assert anchors == {"hello-world", "hello-world-1"}


def test_details():
    refs, _ = parse_markdown("<details>\n<summary>More</summary>\n\n[Timeline (1)](./timelines/a.md)\n\n</details>\n")
    assert [r.url for r in refs] == ["./timelines/a.md"]


def test_broken_links_and_case(tmp_path):
    (tmp_path / "README.md").write_text("[a](missing.md)\n![x](missing.png)\n[x](File.md)\n[x](file.md#no)\n[x](../outside)\n")
    (tmp_path / "file.md").write_text("# Yes\n")
    counts, findings = audit(tmp_path, {"README.md", "file.md"}, CONFIG)
    assert counts["internal"] == 4
    assert {f.code for f in findings} == {"E001", "E002", "E003", "E004", "E005"}


def test_timeline_integrity(tmp_path):
    (tmp_path / "data/timelines").mkdir(parents=True)
    a = "data/timelines/osintech-timeline_01_01.01.2026.md"
    b = "data/timelines/osintech-timeline_01_02.01.026.md"
    (tmp_path / a).write_text("# One")
    (tmp_path / b).write_text("# One again")
    (tmp_path / "README.md").write_text(f"[Timeline (2)]({a})")
    _, findings = audit(tmp_path, {"README.md", a, b}, CONFIG)
    assert {f.code for f in findings} == {"E006", "E007", "E008", "E009"}


def test_baseline(tmp_path):
    (tmp_path / "README.md").write_text("![x](missing.png)")
    config = dict(CONFIG, exceptions=[{"code": "E002", "source": "README.md", "target": "missing.png", "reason": "legacy"}])
    _, findings = audit(tmp_path, {"README.md"}, config)
    assert len(findings) == 1 and findings[0].severity == "warning"
    (tmp_path / "README.md").write_text("")
    _, findings = audit(tmp_path, {"README.md"}, config)
    assert findings[0].code == "W003"


def test_workflow_escape():
    assert escape("a,b:c%\n", True) == "a%2Cb%3Ac%25%0A"


def test_cli(tmp_path, capsys):
    import subprocess
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".validator.toml").write_text('[repository]\nowner="bormaxi8080"\nname="osint-timeline"\nbranch="main"\n')
    (tmp_path / "README.md").write_text("[bad](missing.md)")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    assert main(["--root", str(tmp_path), "--format", "json"]) == 1
    import json
    assert json.loads(capsys.readouterr().out)["errors"] == 1

def test_unused_image_policy(tmp_path):
    (tmp_path / "README.md").write_text("# Archive")
    config = dict(CONFIG, validation={"unused_image_exclude_prefixes": ["data/composed/"]})
    _, findings = audit(tmp_path, {"README.md", "data/composed/a.jpg", "img/a.jpg"}, config)
    assert [(f.code, f.target) for f in findings] == [("W001", "img/a.jpg")]


def test_future_timeline_covers(tmp_path):
    from PIL import Image

    timeline = "data/timelines/osintech-timeline_01_01.01.2026.md"
    (tmp_path / "data/timelines/img").mkdir(parents=True)
    (tmp_path / "img").mkdir()
    (tmp_path / "README.md").write_text(f"[Timeline (1)]({timeline})")
    (tmp_path / timeline).write_text("# One")

    images = {
        "data/timelines/img/01.jpg", "data/timelines/img/02.jpg",
        "data/timelines/img/cover.jpg", "img/02.jpg",
    }
    for path in images:
        Image.new("RGB", (2, 2)).save(tmp_path / path)
    corrupt_cover = "data/timelines/img/03.jpg"
    (tmp_path / corrupt_cover).write_bytes(b"not a JPEG")

    files = images | {"README.md", timeline, corrupt_cover}
    _, findings = audit(tmp_path, files, CONFIG, check_images=True)
    assert {(f.code, f.target) for f in findings} == {
        ("W001", "data/timelines/img/01.jpg"),
        ("W001", "data/timelines/img/cover.jpg"),
        ("W001", "img/02.jpg"),
        ("E002", corrupt_cover),
    }


def test_raster_verification(tmp_path):
    from PIL import Image
    (tmp_path / "README.md").write_text("![ok](ok.png) ![bad](bad.png)")
    Image.new("RGB", (2, 2)).save(tmp_path / "ok.png")
    (tmp_path / "bad.png").write_bytes(b"not a PNG")
    _, findings = audit(tmp_path, {"README.md", "ok.png", "bad.png"}, CONFIG, check_images=True)
    assert [(f.code, f.target) for f in findings] == [("E002", "bad.png")]
