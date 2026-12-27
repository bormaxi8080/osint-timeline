"""Read-only public evidence for editorial review. No submitted code is run."""

import json
import re
import subprocess
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from urllib.parse import urlencode, urljoin, urlsplit

from .editorial import web_url
from .identity import canonical
from .monitor import inspect_head

API = "https://api.github.com"
TIF = (
    "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/wildcard/tif.mini.txt"
)
ISSUE = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/(issues|pull)/(\d+)")
DOWNLOAD = re.compile(
    r"\.(exe|msi|dmg|pkg|zip|rar|7z|tar|gz|apk|deb|iso|ps1|sh|bat|js|jar|scr)$",
    re.IGNORECASE,
)


def fetch(url):
    if not (url.startswith(API + "/") or url == TIF):
        raise ValueError("Unexpected evidence source")
    # Use the same system trust store as the monitor. Never follow API redirects.
    response = subprocess.run(
        [
            "curl",
            "-q",
            "--fail",
            "--silent",
            "--show-error",
            "--globoff",
            "--max-time",
            "20",
            "--max-filesize",
            "12000000",
            "--proto",
            "=https",
            "--user-agent",
            "OSINTech-editorial-review",
            "--",
            url,
        ],
        capture_output=True,
        check=False,
    )
    if response.returncode:
        raise OSError(response.stderr.decode(errors="replace").strip())
    return response.stdout.decode()


def github(path):
    return json.loads(fetch(API + path))


def links(text):
    found = {}
    for raw in re.findall(r"https?://[^\s<>\"'\x60]+", text):
        try:
            url = web_url(raw.rstrip(".,;:)]}"))
            found[canonical(url)] = url
        except ValueError:
            continue
    return found


def words(text):
    return " ".join(re.findall(r"\w+", re.sub(r"https?://\S+", "", text.lower())))[
        :2000
    ]


def document(item):
    return item["title"] + "\n" + (item.get("body") or "")


def history(item, url, when, days):
    login = item["user"]["login"]
    if not re.fullmatch(r"[a-zA-Z0-9-]+(?:\[bot\])?", login):
        raise ValueError("Unsupported login")
    start = when - timedelta(days=days)
    query = f"author:{login} is:public created:{start.isoformat()}..{when.isoformat()}"
    rows = []
    partial = False
    for page in range(1, 11):
        args = urlencode(
            dict(q=query, per_page=100, page=page, sort="created", order="desc")
        )
        try:
            response = github("/search/issues?" + args)
        except (OSError, ValueError):
            partial = True
            break
        rows.extend(response["items"])
        partial |= response["incomplete_results"]
        if len(response["items"]) < 100 or len(rows) >= response["total_count"]:
            partial |= len(rows) < response["total_count"]
            break
    else:
        partial = True
    original = words(document(item))
    shared = set(links(document(item))) | {canonical(url)}
    matches = {}
    for row in rows:
        ref = row["html_url"]
        m = ISSUE.fullmatch(ref)
        stamp = datetime.fromisoformat(row["created_at"])
        if not m or ref == item["html_url"] or not start <= stamp <= when:
            continue
        if row["user"]["login"].lower() != login.lower():
            continue
        text = document(row)
        repeated = sorted(shared.intersection(links(text)))
        wording = words(text)
        score = (
            SequenceMatcher(None, original, wording).ratio()
            if min(len(original), len(wording)) >= 20
            else 0
        )
        if repeated or score >= 0.82:
            matches[ref] = dict(
                repo=m[1],
                kind=m[2],
                date=row["created_at"],
                ref=ref,
                repeated=repeated,
                score=round(100 * score),
            )
    return list(matches.values()), partial, start.isoformat()


def affiliation(item, url, matches):
    login = item["user"]["login"].lower()
    u = urlsplit(url)
    result = []
    if u.hostname == "github.com":
        repo = re.match(r"^/([\w.-]+)/([\w.-]+)", u.path)
        if repo:
            name = repo[1] + "/" + repo[2].removesuffix(".git")
            try:
                data = github("/repos/" + name)
                if data["owner"]["login"].lower() == login:
                    result.append(("Владелец репозитория", data["html_url"]))
            except (OSError, ValueError):
                pass
            if item["html_url"].lower().startswith(
                "https://github.com/" + name.lower() + "/"
            ) and item.get("author_association") in {"OWNER", "COLLABORATOR"}:
                result.append(
                    ("Роль в проекте: " + item["author_association"], item["html_url"])
                )
    if u.hostname != "github.com":
        try:
            blog = github("/users/" + login).get("blog") or ""
            if (
                blog
                and urlsplit(blog if "://" in blog else "https://" + blog).hostname
                == u.hostname
            ):
                result.append(("Домен указан в профиле", "https://github.com/" + login))
        except (OSError, ValueError):
            pass
    if not result or u.hostname != "github.com":
        result.append(
            ("Владение и участие в сопровождении не подтверждены", item["html_url"])
        )
    for match in matches:
        if canonical(url) in match["repeated"]:
            result.append(("Повторное предложение ссылки", match["ref"]))
            break
    return result


def inspect_chain(url):
    hops = []
    for _ in range(6):
        if any(h["url"] == url for h in hops):
            hops[-1]["flags"].append("цикл")
            break
        flags = []
        if DOWNLOAD.search(urlsplit(url).path):
            flags.append("возможная загрузка")
        if hops and urlsplit(url).hostname != urlsplit(hops[-1]["url"]).hostname:
            flags.append("смена домена")
        result = inspect_head(url)
        hop = dict(url=url, status="пропущено", flags=flags)
        hops.append(hop)
        if result is None:
            break
        code, location, mime, disposition = result
        hop["status"] = code or "нет ответа"
        if "attachment" in disposition.lower() or mime.lower().startswith(
            ("application/octet-stream", "application/zip", "application/x-")
        ):
            flags.append("вложение")
        if not 300 <= code < 400 or not location:
            break
        try:
            url = web_url(urljoin(url, location))
        except ValueError:
            flags.append("недопустимый переход")
            break
    else:
        hops[-1]["flags"].append("лимит переходов")
    return hops


def reputation(hosts, when):
    try:
        lines = fetch(TIF).splitlines()
        listed = {s[2:] for s in lines if s.startswith("*.")}
        if not listed:
            raise ValueError("Empty list")
        date = next((s[17:] for s in lines if s.startswith("# Last modified: ")), when)
    except (OSError, ValueError):
        return [(host, "источник недоступен", TIF, when) for host in sorted(hosts)]
    results = []
    for host in sorted(hosts):
        labels = host.lower().rstrip(".").split(".")
        match = next(
            (
                ".".join(labels[i:])
                for i in range(len(labels))
                if ".".join(labels[i:]) in listed
            ),
            None,
        )
        status = (
            "совпадение в списке угроз: " + match if match else "нет данных об угрозе"
        )
        results.append((host, status, TIF, date))
    return results
