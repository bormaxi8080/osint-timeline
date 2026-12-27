"""Review one public GitHub proposal locally, then explicitly approve or decline."""

import argparse
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from .editorial import HOME, decisions, now, read, report, save, web_url, workspace
from .evidence import (
    ISSUE,
    affiliation,
    document,
    github,
    history,
    inspect_chain,
    links,
    reputation,
)
from .identity import canonical, uid


def assess(ref, url, days, inspect, when):
    match = ISSUE.fullmatch(ref)
    if not match or not 1 <= days <= 365:
        raise ValueError("Expected a GitHub issue/PR and a 1–365 day window")
    item = github(f"/repos/{match[1]}/issues/{match[3]}")
    if item["html_url"] != ref:
        raise ValueError("Use the canonical public GitHub URL")
    found = links(document(item))
    if canonical(url) not in found:
        raise ValueError("Select a URL explicitly present in the public submission")
    url = found[canonical(url)]
    matches, partial, start = history(item, url, when, days)
    repos = {m["repo"].lower() for m in matches}
    near = [
        m
        for m in matches
        if abs(
            datetime.fromisoformat(m["date"])
            - datetime.fromisoformat(item["created_at"])
        )
        <= timedelta(days=7)
    ]
    burst = len({m["repo"].lower() for m in near} - {match[1].lower()}) >= 2
    urls = list(dict.fromkeys([url, *found.values()]))
    chains = [inspect_chain(link) for link in urls[:10]] if inspect else []
    hosts = {urlsplit(link).hostname for link in urls}
    hosts.update(urlsplit(h["url"]).hostname for chain in chains for h in chain)
    return dict(
        ref=ref,
        url=url,
        author=item["user"]["login"],
        created=item["created_at"],
        date=when.isoformat(),
        start=start,
        matches=matches,
        partial=partial,
        repositories=len(repos),
        near=len(near),
        burst=burst,
        affiliations=affiliation(item, url, matches),
        chains=chains,
        urls=urls,
        reputation=reputation(hosts, when.isoformat()),
    )


def record(folder, case, action, reason="", checks=()):
    path = folder / "decisions.json"
    log = read(path, [])
    if action != "pending" and not reason.strip():
        raise ValueError("Record the reason for this decision")
    if action == "approve" and (len(checks) != 3 or not all(checks)):
        raise ValueError("Confirm relevance, credibility and reproducibility")
    log.append(
        dict(
            ref=case["ref"],
            url=case["url"],
            reviewed=case["date"],
            action=action,
            date=now().isoformat(),
            reason=reason,
            checks=dict(zip(("relevance", "credibility", "reproducibility"), checks, strict=False)),
        )
    )
    save(path, log)


def approved(folder, case):
    log = decisions(folder, case["url"])
    if (
        not log
        or log[-1]["action"] != "approve"
        or any(
            log[-1][k] != case[v]
            for k, v in (("ref", "ref"), ("url", "url"), ("reviewed", "date"))
        )
    ):
        raise ValueError("This exact submission needs explicit approval")
    return web_url(case["url"])


def run(args):
    folder = workspace(args.workspace)
    web_url(args.url)
    if not ISSUE.fullmatch(args.ref):
        raise ValueError("Use the full GitHub issue or pull request link")
    key = uid(args.ref + " " + canonical(args.url))
    snapshot = folder / f"submission-{key}.json"
    if args.action == "inspect":
        case = assess(args.ref, args.url, args.days, args.inspect_links, now())
        case["citations"] = []
        for kind, stamp, citation in args.evidence or []:
            if kind not in ("maintainer", "owner", "promotion", "confirmed-threat"):
                raise ValueError("Use maintainer, owner, promotion or confirmed-threat")
            case["citations"].append(
                (kind, date.fromisoformat(stamp).isoformat(), web_url(citation))
            )
        save(snapshot, case)
        record(folder, case, "pending")
    else:
        case = read(snapshot)
        if not case or case["ref"] != args.ref or case["url"] != args.url:
            raise ValueError(
                "Inspect the submission first and use the exact URL from its report"
            )
        if args.action == "export":
            # Only a single reviewed URL can leave the workflow. No write to the archive.
            print(approved(folder, case))
            return
        if args.action in ("approve", "decline"):
            record(
                folder,
                case,
                args.action,
                args.reason,
                (args.relevant, args.credible, args.reproducible),
            )
    path = snapshot.with_suffix(".html")
    report(path, draft=False, case=case, log=decisions(folder, case["url"]))
    print(path.as_uri())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace", type=Path, default=HOME)
    commands = p.add_subparsers(dest="action", required=True)
    for action in ("inspect", "show", "approve", "decline", "export"):
        cmd = commands.add_parser(action)
        cmd.add_argument("ref")
        cmd.add_argument("url")
        if action == "inspect":
            cmd.add_argument("--days", type=int, default=90)
            cmd.add_argument("--inspect-links", action="store_true")
            cmd.add_argument(
                "--evidence", nargs=3, action="append", metavar=("KIND", "DATE", "URL")
            )
        if action in ("approve", "decline"):
            cmd.add_argument("--reason", required=True)
            for flag in ("relevant", "credible", "reproducible"):
                cmd.add_argument("--" + flag, action="store_true")
    try:
        run(p.parse_args())
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
