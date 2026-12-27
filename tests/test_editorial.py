import json
import subprocess
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from bs4 import BeautifulSoup

from tools import editorial, evidence, monitor, review_draft
from tools import review_suggestion as incoming

REF = "https://github.com/example/library/issues/4"
URL = "https://github.com/Example/Project"
WHEN = datetime(2026, 12, 27, tzinfo=UTC)


def test_offline_draft(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected network access")

    monkeypatch.setattr(review_draft, "check", forbidden)
    monkeypatch.setattr(evidence, "fetch", forbidden)
    raw = (
        "Magika. Private item <script>bad()</script> https://github.com/Google/Magika.git\n\n"
        "[Magika](https://example.org/new)\n\n"
        "AI tool https://github.com/google/magika/tree/main"
    )
    path, count = review_draft.review(raw, tmp_path, date(2025, 4, 20))
    doc = BeautifulSoup(path.read_text(), "html.parser")
    assert not count and not doc.select("script,img,iframe")
    assert doc.select_one('a[href*="/issues/47/#e-"]')
    assert doc.select_one('a[href*="/issues/105/#e-"]')
    assert "10 дн." in doc.text and "Private item" in doc.text
    assert "Проверить обновление строки" in doc.text
    assert all("Совпадения в черновике" in row.text for row in doc.select("section"))
    assert "name" in doc.select("section")[1].text
    assert "GitHub" in doc.select("section")[2].text
    token = doc.section["id"]
    monkeypatch.setattr(review_draft, "check", lambda url: (200, None))
    editorial.save(
        tmp_path / "decisions.json",
        [dict(url="https://example.org/new", action="decline")],
    )
    path, count = review_draft.review(raw, tmp_path, date.today(), [token], live=True)
    assert (
        count == 1
        and "Намеренный повтор" in path.read_text()
        and "available" in path.read_text()
    )
    assert path.stat().st_mode & 0o077 == 0


def test_boundaries(tmp_path, monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    with pytest.raises(ValueError):
        editorial.external(Path("DRAFT.md"))
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    link = tmp_path / "link"
    link.symlink_to(repo)
    with pytest.raises(ValueError):
        editorial.workspace(link / "reports")
    outside = editorial.workspace(tmp_path / "private")
    editorial.save(outside / "decisions.json", [{"url": URL, "action": "pending"}])
    assert not subprocess.check_output(
        ["git", "-C", str(repo), "status", "--porcelain"]
    )
    issues = [{"id": 1, "entries": [{"links": [{"url": URL, "line": 1}]}]}]
    with pytest.raises(ValueError, match="Review required"):
        editorial.check_approvals(issues, outside)
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    with pytest.raises(ValueError):
        editorial.workspace(outside)
    editorial.check_approvals(issues, outside)
    assert (
        "path: reports/validation.json"
        in Path(".github/workflows/validate.yml").read_text()
    )
    assert "path: _site" in Path(".github/workflows/pages.yml").read_text()


def item(ref, body=URL):
    return dict(
        html_url=ref,
        user={"login": "Example"},
        created_at="2026-12-24T12:00:00Z",
        title="Please add this project to your public catalogue",
        body=body,
    )


def test_public_history_and_risk(tmp_path, monkeypatch, capsys):
    def github(path):
        if path.startswith("/search"):
            assert "author%3AExample" in path
            return dict(
                items=[
                    item(REF),
                    item("https://github.com/a/x/pull/1"),
                    item("https://github.com/b/y/issues/2", "https://other.org"),
                ],
                incomplete_results=False,
                total_count=3,
            )
        if path.endswith("/issues/4"):
            return item(REF)
        return dict(owner={"login": "Example"}, html_url=URL)

    monkeypatch.setattr(evidence, "github", github)
    monkeypatch.setattr(incoming, "github", github)
    monkeypatch.setattr(incoming, "now", lambda: WHEN)
    monkeypatch.setattr(evidence, "fetch", lambda url: "*.bad.example\n")
    monkeypatch.setattr(incoming, "workspace", lambda path: tmp_path)
    args = SimpleNamespace(
        action="inspect",
        ref=REF,
        url=URL,
        workspace=tmp_path,
        days=90,
        inspect_links=False,
        evidence=[("maintainer", "2026-12-23", URL)],
    )
    incoming.run(args)
    case = json.loads(next(tmp_path.glob("submission*.json")).read_text())
    assert case["repositories"] == 2 and case["burst"] and not case["partial"]
    assert case["matches"][0]["repeated"] and case["matches"][1]["score"] == 100
    assert "Владелец" in case["affiliations"][0][0]
    assert "нет данных" in case["reputation"][0][1]
    assert "совпадение" in evidence.reputation({"host.bad.example"}, "today")[0][1]
    args.action = "export"
    with pytest.raises(ValueError):
        incoming.run(args)
    args.action, args.reason = "decline", "Not relevant"
    args.relevant = args.credible = args.reproducible = False
    incoming.run(args)
    args.action = "inspect"
    incoming.run(args)
    assert "Not relevant" in next(tmp_path.glob("*.html")).read_text()
    args.action, args.reason = "approve", "Checked documentation"
    with pytest.raises(ValueError):
        incoming.run(args)
    args.relevant = args.credible = args.reproducible = True
    incoming.run(args)
    args.action = "export"
    incoming.run(args)
    assert capsys.readouterr().out.strip().endswith(URL)
    with pytest.raises(ValueError):
        incoming.approved(tmp_path, dict(case, ref=REF + "2"))


def test_incomplete_search_and_unknown_reputation(monkeypatch):
    def unavailable(*args):
        raise OSError("offline")

    monkeypatch.setattr(evidence, "fetch", unavailable)
    assert evidence.history(item(REF), URL, WHEN, 30)[1]
    assert "недоступен" in evidence.reputation({"unknown.test"}, "today")[0][1]
    assert "не подтверждены" in evidence.affiliation(item(REF), URL, [])[0][0]


def test_head_policy_and_redirects(monkeypatch):
    calls = []
    monkeypatch.setattr(
        monitor.socket, "getaddrinfo", lambda *a: [(0, 0, 0, "", ("8.8.8.8", 443))]
    )

    def head(argv, **kwargs):
        calls.append(argv[-1])
        assert "--head" in argv and "--resolve" in argv and "--location" not in argv
        payload = (
            "302\ntext/plain\n\nhttps://other.test/a.zip"
            if len(calls) == 1
            else "200\napplication/zip\nattachment\n"
        )
        return SimpleNamespace(returncode=0, stdout=payload)

    monkeypatch.setattr(monitor.subprocess, "run", head)
    hops = evidence.inspect_chain("https://domain.test/")
    assert len(hops) == 2 and "смена домена" in hops[-1]["flags"]
    assert "вложение" in hops[-1]["flags"]
    for url in (
        "https://localhost/",
        "https://127.0.0.1/",
        "https://domain.test/?q=private",
    ):
        assert monitor.inspect_head(url) is None
    assert len(calls) == 2
    monkeypatch.setattr(evidence, "inspect_head", lambda url: (302, url, "", ""))
    assert "цикл" in evidence.inspect_chain(URL)[0]["flags"]
