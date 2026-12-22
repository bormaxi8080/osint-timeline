"""Review numbered Timeline covers from the repository root."""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import NamedTemporaryFile

from PIL import Image

CHECK = Path(__file__).resolve().parents[1] / ".github/check_rights.py"
rights = runpy.run_path(str(CHECK))
INDEX, PENDING, HISTORY = (rights[k] for k in ("INDEX", "PENDING", "PROVENANCE"))
cover_key = rights["cover_key"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def state(expected, pending, current):
    active = {p: h for p, h in current.items() if p not in pending}
    moves, _ = rights["review_changes"](expected, active)
    aligned = expected.copy()
    for old, new in moves:
        del aligned[old]
    for old, new in moves:
        aligned[new] = expected[old]
    states = {}
    for path in sorted(current.keys() | aligned.keys() | pending.keys()):
        if not cover_key(path, ""):
            continue
        if path not in current:
            label = "Missing"
        elif path in pending:
            label = "Pending" if pending[path] == current[path] else "Changed"
        elif path not in aligned:
            label = "New"
        else:
            label = "Approved" if aligned[path] == current[path] else "Changed"
        states[path] = label
    return aligned, states


def number(path):
    return int(Path(path).stem)


def select(states, specs):
    by_id = {}
    for path in states:
        by_id.setdefault(number(path), []).append(path)
    selected = set()
    for spec in specs:
        if not re.fullmatch(r"[0-9]+(-[0-9]+)?", spec):
            raise ValueError(f"Expected issue number or range: {spec}")
        bounds = list(map(int, spec.split("-")))
        first, last = bounds[0], bounds[-1]
        if first < 1 or first > last or last - first >= len(states):
            raise ValueError(f"Invalid or incomplete range: {spec}")
        for n in range(first, last + 1):
            if len(by_id.get(n, [])) != 1:
                raise ValueError(f"Missing or ambiguous cover #{n}")
            selected.add(by_id[n][0])
    return sorted(selected, key=number)


def describe(path):
    with Image.open(path) as image:
        if image.format.lower() != cover_key(path, "")[1].replace("jpg", "jpeg"):
            raise ValueError(f"Image format does not match {path}")
        size = image.size
        image.verify()
    return f"{size[0]} × {size[1]}"


def prompt():
    print("1 Own artwork   2 Generated   3 Licensed   4 Permission   5 Skip")
    choice = input("Choose [5]: ").strip() or "5"
    if choice == "5":
        return None
    if choice not in ("1", "2", "3", "4"):
        raise ValueError("Invalid choice")
    basis = ("own", "generated", "license", "permission")[int(choice) - 1]
    info = {"basis": basis}
    if basis != "own":
        info["author"] = input("Author or creator: ").strip()
        info["source"] = input("Source URL, generator or public reference: ").strip()
    if basis in ("license", "permission"):
        info[basis] = input("License or public permission scope: ").strip()
    info["changes"] = input("Modifications or credits (optional): ").strip()
    return info


def metadata(args):
    basis = "own" if args.own else "generated" if args.generated else (
        "permission" if args.permission is not None else "license")
    info = {"basis": basis}
    for key in ("author", "source", "license", "permission", "changes"):
        value = getattr(args, key)
        if value is not None:
            info[key] = value.strip()
    return info


def write_json(path, data):
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    Path(f.name).replace(path)


def save(updates, originals):
    if any(path.read_bytes() != data for path, data in originals.items()):
        raise ValueError("Registry changed during review. Retry with the current files.")
    written = []
    try:
        for path, data in updates.items():
            if load(path) != data:
                write_json(path, data)
                written.append(path)
    except (OSError, ValueError, KeyboardInterrupt):
        for path in written:
            path.write_bytes(originals[path])
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="Show tracked and unstaged new covers")
    review = commands.add_parser("review", help="Interactively review staged covers")
    review.add_argument("numbers", nargs="*", help="Optional numbers or ranges")
    approve = commands.add_parser("approve", help="Record explicit publication approval")
    approve.add_argument("numbers", nargs="+", help="Numbers or inclusive ranges, e.g. 217-230")
    group = approve.add_mutually_exclusive_group(required=True)
    group.add_argument("--own", action="store_true")
    group.add_argument("--generated", action="store_true")
    group.add_argument("--license", metavar="LICENSE")
    group.add_argument("--permission", metavar="SCOPE")
    approve.add_argument("--author")
    approve.add_argument("--source", help="URL, generator or public reference")
    approve.add_argument("--changes", help="Modifications or credits")
    args = parser.parse_args()
    originals = {p: p.read_bytes() for p in (INDEX, PENDING, HISTORY)}
    expected, pending, history = map(json.loads, originals.values())
    current = dict(rights["inventory"]())
    aligned, states = state(expected, pending, current)
    if args.command == "status":
        others = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard",
                                          "-z", "--", "data/timelines/img"])
        for path in others.decode().split("\0"):
            if cover_key(path, ""):
                states[path] = "Untracked"
        for path in sorted(states, key=number):
            records = history.get(current.get(path), [])
            basis = records[-1]["basis"] if records and states[path] == "Approved" else ""
            print(f"{Path(path).name:14} {states[path]:10} {basis}".rstrip())
        print("  ".join(f"{k}: {v}" for k, v in sorted(Counter(states.values()).items())))
        return 0

    paths = select(states, args.numbers) if args.numbers else sorted(
        (p for p in states if states[p] in ("New", "Changed", "Pending")), key=number)
    if not paths:
        print("No tracked covers awaiting review. Stage new files with git add first.")
        return 0
    reviewer = subprocess.check_output(["git", "config", "user.name"], text=True).strip()
    decisions = {}
    for path in paths:
        if states[path] == "Missing":
            raise ValueError(f"Missing file: {path}")
        print(f"{path}  {states[path]}  {describe(path)}")
        info = prompt() if args.command == "review" else metadata(args)
        if info is None:
            continue
        if info["basis"] in ("own", "generated"):
            info.setdefault("author", reviewer)
        if info["basis"] == "own":
            info.setdefault("source", path)
        info.update(path=path, date=date.today().isoformat(), reviewer=reviewer)
        rights["validate_record"](info)
        decisions[path] = info
    if not decisions:
        print("No changes.")
        return 0
    # Reject changes made during interactive review and unstaged image edits.
    if current != dict(rights["inventory"]()) or subprocess.run(
        ["git", "diff", "--quiet", "--", *decisions]
    ).returncode:
        raise ValueError("Files changed or unstaged. Stage the correct images and retry.")
    for path, record in decisions.items():
        digest = current[path]
        aligned[path] = digest
        pending.pop(path, None)
        records = history.setdefault(digest, [])
        if not records or records[-1] != record:
            records.append(record)
    rights["check_provenance"](aligned, history)
    save({HISTORY: history, INDEX: aligned, PENDING: pending}, originals)
    print(f"Recorded {len(decisions)} approval(s). Running full rights check.", flush=True)
    return subprocess.run([sys.executable, "-I", str(CHECK)]).returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError, EOFError) as exc:
        sys.exit(f"Cover review failed: {exc}")
