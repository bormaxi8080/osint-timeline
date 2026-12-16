import pytest
from tools.verify import BAD
from tools.indexes import collections
from tools.inventory import inventory
from tools.parse_issues import TOPICS


@pytest.mark.parametrize(
    "url",
    [
        "../../DRAFT.md",
        "/draft/text.md",
        "reports/LINK_AUDIT",
        "/data/timelines/img/215.jpg",
        "/composed/a.jpg",
    ],
)
def test_private_paths(url):
    assert BAD.search(url)


def test_collections_and_source_numbers():
    issues = [dict(i, entries=[]) for i in inventory()]
    groups = list(collections(issues, {}, "/"))
    assert len(groups) == len(TOPICS) >= 11
    assert all(x["count"] > 0 and "/issues/" in x["html"] for x in groups)
