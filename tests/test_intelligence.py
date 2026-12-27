import json
from copy import deepcopy
from pathlib import Path

import pytest

from tools.comparisons import COMPARISONS
from tools.intelligence import FIELDS, changes, enrich, validate
from tools.parse_issues import catalog, entries, parse, uid

A = "https://github.com/Example/Project"
B = "https://second.example/tool"
ID = uid(A.lower())
SOURCE = "https://example.org/news"


def issue(number, stamp, text):
    return dict(id=number, date=stamp, entries=list(entries(text, number)))


def test_history_counts_and_gaps():
    issues = [
        issue(
            3, "2025-12-26", f"[Tool]({A}) new description\n\n[Again]({A}) [Other]({B})"
        ),
        issue(2, "2025-06-29", f"[Tool]({A}) old description"),
        issue(1, "2025-01-01", f"[Tool]({A}) initial"),
    ]
    resources = catalog(issues)
    events = [
        dict(kind="Updated", issue=3, source=SOURCE),
        dict(kind="Updated", issue=3, source=SOURCE + "/two"),
        dict(kind="Moved", source=SOURCE),
    ]
    enrich(issues, resources, {}, {ID: dict(reviewed="2025-12-26", events=events)})
    info = resources[ID]["activity"]
    assert info[1]["status"] == "New"
    assert info[2]["gap"] == 179 and info[2]["status"] == "Repeated"
    assert info[3]["gap"] == 180 and info[3]["status"] == "Rediscovered"
    assert dict(issues[0]["summary"]) == dict(
        New=1, Repeated=0, Rediscovered=1, Updated=1
    )
    assert issues[0]["resource_count"] == 2
    assert len(resources[ID]["mentions"]) == 4
    assert resources[ID]["mentions"][1]["prior"] == 2
    assert resources[ID]["mentions"][0]["diff"] == [(["old"], ["new"])]
    assert changes("same   wording", "same wording") == []


def test_failure_is_not_discontinuation():
    issues = [issue(1, "2026-01-01", f"AI [Example]({A})")]
    resources = catalog(issues)
    resources[ID]["status"] = "unavailable"
    enrich(issues, resources, {}, {})
    assert not resources[ID]["events"]
    assert not resources[ID]["facts"]
    assert resources[ID]["inferred_repo"] == A
    profile = {
        ID: dict(
            reviewed="2026-02-01", events=[dict(kind="Discontinued", source=SOURCE)]
        )
    }
    enrich(issues, resources, {}, profile)
    assert resources[ID]["events"][0]["kind"] == "Discontinued"


@pytest.mark.parametrize(
    "record",
    [
        {"events": [{"kind": "Moved"}]},
        {"events": [{"kind": "Discontinued", "source": "javascript:alert(1)"}]},
        {"events": [{"kind": "Updated", "source": SOURCE}]},
        {"events": [{"kind": "Updated", "source": SOURCE, "issue": 99}]},
        {"facts": [{"values": {"author": "A"}}]},
        {"facts": [{"source": SOURCE, "values": {"open_source": "maybe"}}]},
        {"facts": [{"source": SOURCE, "values": {"interface": ["unknown"]}}]},
        {"facts": [{"source": SOURCE, "values": {"site": "file:///home"}}]},
    ],
)
def test_reject_unsupported_claims(record):
    issues = [issue(1, "2026-01-01", A)]
    with pytest.raises((KeyError, ValueError)):
        enrich(issues, catalog(issues), {}, {ID: dict(reviewed="2026-01-02", **record)})


def test_related_is_not_an_alternative():
    issues = [
        issue(1, "2026-01-01", f"AI tool [A]({A}) [B]({B}) [C](https://third.example/)")
    ]
    resources = catalog(issues)
    profile = {
        ID: dict(reviewed="2026-01-01", alternatives=[{"id": uid(B), "source": SOURCE}])
    }
    enrich(issues, resources, {}, profile)
    assert resources[ID]["alternatives"] == {uid(B): SOURCE}
    assert resources[ID]["related"] == [(uid("https://third.example"), ["ai"])]
    resources[uid("https://third.example")]["status"] = "unavailable"
    enrich(issues, resources, {}, profile)
    assert not resources[ID]["related"]


def test_published_profiles_and_archive_totals():
    profiles = json.loads(Path("library/profiles.json").read_text())
    validate(profiles)
    issues = list(parse())
    resources = catalog(issues)
    assert profiles.keys() <= resources.keys()
    assert {
        key
        for p in profiles.values()
        for group in p["facts"]
        for key in group["values"]
    } == set(FIELDS)
    before = {k: deepcopy(v["mentions"]) for k, v in resources.items()}
    enrich(issues, resources, COMPARISONS, profiles)
    for issue_row in issues:
        ids = {k for e in issue_row["entries"] for k in e["resources"]}
        assert issue_row["resource_count"] == len(ids)
        assert sum(
            dict(issue_row["summary"])[key]
            for key in ("New", "Repeated", "Rediscovered")
        ) == len(ids)
    assert sum(dict(i["summary"])["New"] for i in issues) == len(resources)
    for k, r in resources.items():
        assert [
            {field: m[field] for field in old}
            for m, old in zip(r["mentions"], before[k], strict=True)
        ] == before[k]
    magika = resources["f9d32508e24f9cfb"]
    assert magika["activity"][105]["gap"] == 406
    assert magika["activity"][105]["events"][0]["kind"] == "Updated"
    assert not magika["inferred_repo"]
    assert "da03a413997783b7" in resources["60c94505a67998df"]["alternatives"]
