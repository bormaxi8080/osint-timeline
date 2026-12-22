"""End-to-end CLI tests in isolated Git repositories."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
import pytest


ROOT = Path(__file__).resolve().parents[1]
IMG = Path("data/timelines/img")
REG = Path(".github/cover-provenance.json")
INDEX = Path(".github/rights.json")
PENDING = Path(".github/pending-covers.json")


def git(*args):
    subprocess.run(["git", *args], check=True)


def cli(*args, answers="", ok=True):
    result = subprocess.run([sys.executable, "-m", "tools.covers", *args],
                            input=answers, text=True, capture_output=True)
    output = result.stdout + result.stderr
    assert (result.returncode == 0) == ok, output
    return output


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git("init", "-q")
    git("config", "user.name", "Test Editor")
    IMG.mkdir(parents=True)
    for path in [REG, Path(".github/check_rights.py"), Path("tools/covers.py")]:
        path.parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / path, path)
    notices = {}
    for name in ["LICENSE", "RIGHTS.md"]:
        Path(name).write_text("test")
        notices[name] = digest(Path(name))
    INDEX.write_text(json.dumps(notices))
    for n in range(1, 4):
        Image.new("RGB", (16, 20), (n * 60, 0, 0)).save(IMG / f"0{n}.jpg")
    cover = IMG / "01.jpg"
    PENDING.write_text(json.dumps({str(cover): digest(cover)}))
    git("add", ".")
    return cover


def test_batch_pending_and_rename(repo):
    before = cli("status")
    assert "Pending: 1" in before and "New: 2" in before
    assert "Verified" in cli("approve", "1", "2-3", "--own")
    assert read(PENDING) == {}
    assert read(INDEX)[str(repo)] == digest(repo)
    assert read(REG)[digest(repo)][0]["author"] == "Test Editor"
    git("mv", str(repo), str(IMG / "04.jpg"))
    assert "Approved: 3" in cli("status")
    assert "Verified" in cli("approve", "2", "--own")
    assert str(repo) not in read(INDEX)


def test_invalid_batch_writes_nothing(repo):
    before = [p.read_bytes() for p in (REG, INDEX, PENDING)]
    for args in [("1-4", "--own"), ("1", "4", "--own"), ("2-1", "--own"),
                 ("1", "--license", "CC BY"), ("1", "--generated"),
                 ("1", "--permission", "  ", "--author", "A", "--source", "Photo")]:
        cli("approve", *args, ok=False)
    cli("review", answers="1\n\n", ok=False)
    repo.write_bytes((IMG / "03.jpg").read_bytes())
    assert "unstaged" in cli("approve", "1", "--own", ok=False)
    assert [p.read_bytes() for p in (REG, INDEX, PENDING)] == before


def test_interactive_and_license(repo):
    result = cli("review", answers="5\n2\nArtist\nGenerator\ncrop\n4\nSam\nArchive\nWeb use\n\n")
    assert "16 × 20" in result
    assert str(repo) in read(PENDING)
    assert read(REG)[digest(IMG / "02.jpg")][0]["changes"] == "crop"
    assert read(REG)[digest(IMG / "03.jpg")][0]["permission"] == "Web use"
    cli("approve", "1", "--license", "CC BY 4.0", "--author", "A",
        "--source", "https://example.org/image")
    assert read(REG)[digest(repo)][0]["license"] == "CC BY 4.0"
    assert "No tracked covers" in cli("review")


def test_untracked_and_changed(repo):
    cli("approve", "1-3", "--own")
    old = digest(repo)
    Image.new("RGB", (18, 18)).save(repo)
    shutil.copy(repo, IMG / "05.jpg")
    git("add", str(repo))
    status = cli("status")
    assert "Changed: 1" in status and "Untracked: 1" in status
    cli("approve", "1", "--generated", "--source", "Studio")
    assert old in read(REG) and digest(repo) in read(REG)


def test_provenance_enforced(repo):
    cli("approve", "1-3", "--own")
    data = read(REG)
    for records in ([], [{"basis": "legacy", "path": str(repo)}],
                    [{"basis": "license", "path": str(repo)}]):
        data[digest(repo)] = records
        REG.write_text(json.dumps(data))
        result = subprocess.run([sys.executable, "-I", ".github/check_rights.py"])
        assert result.returncode != 0
