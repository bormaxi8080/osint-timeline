from tools.sources import classify, substack
from tools.monitor import check
from tools.inventory import inventory


def test_health_states():
    assert classify(403) == classify(429) == "restricted"
    assert classify(404) == "unconfirmed"
    assert classify(410, {"code": 404}) == "unavailable"
    assert classify(301, {"target": "a"}, "b") == "changed"
    assert classify(200) == "available"
    assert classify(503) == "unconfirmed"


def test_monitor_skips_unsafe_addresses(monkeypatch):
    monkeypatch.setattr(
        "socket.getaddrinfo",
        lambda *args: [(None, None, None, None, ("127.0.0.1", 443))],
    )
    for url in [
        "https://127.0.0.1",
        "http://example.test/",
        "file:///tmp/test",
        "https://example.com/?key=123",
        "http://localhost:80",
    ]:
        assert check(url) is None


def test_verified_substack():
    issues = list(inventory())
    substack(issues)
    assert all(i["substack"] for i in issues if i["id"] <= 192)
    assert sum(len(i["substack"]) for i in issues if i["id"] <= 192) == 195


def test_only_match_both_number_and_date():
    issue = {"id": 987654, "date": "2027-01-01"}
    feed = """<rss><item><title>OSINTech's Timeline (987654) - 01.01.2027</title><link>https://osintech.substack.com/p/example</link></item></rss>"""
    substack([issue], feed)
    assert len(issue["substack"]) == 1
    substack([issue], feed.replace("01.01", "02.01"))
    assert not issue["substack"]
