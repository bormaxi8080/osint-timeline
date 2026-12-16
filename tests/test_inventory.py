from tools.inventory import inventory, select


def test_boundary():
    a = "data/timelines/osintech-timeline_01_06.04.2023.md"
    files = {
        a,
        "DRAFT.md",
        "data/timelines/DRAFT.md",
        "draft/x.md",
        "data/timelines/img/02.jpg",
    }
    assert list(select(files, "\n\n".join(f"[x]({x})" for x in files))) == [
        (1, "2023-04-06", a)
    ]
    assert not list(select(files, ""))


def test_published_covers():
    issues = list(inventory())
    assert set(range(1, 193)) <= {i["id"] for i in issues}
    assert all(int(i["cover"].split("/")[-1].split(".")[0]) == i["id"] for i in issues)
