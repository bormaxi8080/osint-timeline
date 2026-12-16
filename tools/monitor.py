"""Scheduled, limited HEAD checks of published references only."""

import ipaddress
import json
import socket
import subprocess
import time
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from .parse_issues import catalog, parse, uid
from .sources import classify, health


def check(url):
    # No cookies, redirects, credentials, arbitrary ports, IP literals or private networks.
    u = urlsplit(url)
    host = u.hostname
    if (
        u.scheme not in {"https", "http"}
        or not host
        or u.netloc != host
        or "." not in host
        or u.query
    ):
        return None
    port = 443 if u.scheme == "https" else 80
    try:
        ipaddress.ip_address(host)
        return None
    except ValueError:
        pass
    try:
        addresses = [
            ipaddress.ip_address(x[4][0])
            for x in socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)
        ]
        if not addresses or not all(
            a.is_global and not a.is_multicast for a in addresses
        ):
            return None
        response = subprocess.run(
            [
                "curl",
                "-q",
                "--silent",
                "--head",
                "--globoff",
                "--noproxy",
                "*",
                "--max-time",
                "6",
                "--proto",
                "=https,http",
                "--resolve",
                f"{host}:{port}:{addresses[0]}",
                "-o",
                "/dev/null",
                "-w",
                "%{http_code}\n%{redirect_url}",
                "--",
                url,
            ],
            capture_output=True,
            text=True,
            timeout=8,
        )
        if response.returncode:
            return 0, None
        code, _, location = response.stdout.partition("\n")
        return int(code), uid(location) if location else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return 0, None


def main():
    resources = catalog(list(parse()))
    records = health(resources)
    now = date.today()
    start = time.monotonic()
    count = 0
    for key, r in resources.items():
        events = records.get(key, [])
        last = events[-1] if events else None
        if last and (now - date.fromisoformat(last["date"])).days < 7:
            continue
        recent = (now - date.fromisoformat(r["mentions"][0]["date"])).days < 8
        due = last and last["status"] not in ("available", "redirected")
        if not (recent or due or int(key, 16) % 30 == now.toordinal() % 30):
            continue
        if time.monotonic() - start > 600:
            break
        result = check(r["url"])
        if result is None:
            continue
        code, target = result
        event = dict(
            date=now.isoformat(), status=classify(code, last, target), code=code
        )
        if target:
            event["target"] = target
        records[key] = (events + [event])[-12:]
        count += 1
        time.sleep(0.45)
    Path("reports/health.json").write_text(json.dumps(records))
    print("Updated", count, "public references")


if __name__ == "__main__":
    main()
