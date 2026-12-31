"""Part E of RMT-IH-001: is this exact plan with these exact programs approved? Rules: AMENDMENT_E2.md. No import beyond the standard library.

    python3 hold_e.py                    says HOLD and why, or APPROVED and the lock (exit code 1 or 0)
    python3 hold_e.py --draft DATE       prints the approval file for the files in this folder. Only Chad Holland's word turns it into an approval

The approval is a file of its own, APPROVAL_E.json, and not a sentence in a text: nothing in prose can be read as an approval. It counts only once it is on the main branch of
holland202/principia-artificialis: exactly one commit on the main line there may touch it, and every approved file has to be the one of that commit (the lock)."""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPROVAL = HERE / "APPROVAL_E.json"
SOURCES = ("heads_e.py", "dip_d.py", "explore_c2.py", "tinyih.py", "../rmt_037/rmt037.py")          # what makes and measures a model
FILES = ("REGISTRATION_E.md", "AMENDMENT_E1.md", "AMENDMENT_E2.md", "check_e.py", "hold_e.py", *SOURCES)
REPOSITORY, BRANCH = r"(https://github\.com/|git@github\.com:)holland202/principia-artificialis(\.git)?/?", "origin/main"
PLANNED = datetime.date(2026, 12, 31)          # the day of amendment 2: no approval of it can be older


def digest(name):
    return hashlib.sha256((HERE / name).read_bytes()).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs): raise ValueError("duplicate JSON key")
    return obj


def approval(raw=None):
    """SHA-256 of the approval file, if it approves exactly the files of this folder. ValueError says why there is no approval."""
    if raw is None:
        if not APPROVAL.is_file(): raise ValueError("there is no APPROVAL_E.json")
        raw = APPROVAL.read_bytes()
    try: doc = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    except (UnicodeDecodeError, json.JSONDecodeError): raise ValueError("APPROVAL_E.json cannot be read") from None
    if type(doc) is not dict or set(doc) != {"approved_by", "date", "files"}: raise ValueError("APPROVAL_E.json has other fields than approved_by, date and files")
    if doc["approved_by"] != "Chad Holland": raise ValueError("approved by somebody else")
    day = doc["date"]
    if type(day) is not str or not re.fullmatch(r"\d{4}-\d\d-\d\d", day, re.ASCII): raise ValueError("the date is not written as YYYY-MM-DD")
    try: day = datetime.date.fromisoformat(day)
    except ValueError: raise ValueError("the date does not exist") from None
    if not PLANNED <= day <= datetime.datetime.now(datetime.timezone.utc).date(): raise ValueError("the date is before the plan or after today (UTC)")
    if not all((HERE / name).is_file() for name in FILES) or doc["files"] != {name: digest(name) for name in FILES}: raise ValueError("a file is not the one that was approved")
    return hashlib.sha256(raw).hexdigest()


def git(*words):
    r = subprocess.run(["git", "-C", str(HERE), *words], capture_output=True)
    if r.returncode: raise ValueError(f"git {words[0]}: {r.stderr.decode(errors='replace').strip()[:200]}")
    return r.stdout


def lock():
    """The one commit on main that brought the approval in. ValueError if there is none, more than one, or another file in this folder. The programs in ../rmt_037 count too."""
    if not re.fullmatch(REPOSITORY, git("remote", "get-url", "origin").decode().strip()): raise ValueError("this is not a clone of holland202/principia-artificialis")
    if git("rev-parse", "--is-shallow-repository").strip() != b"false": raise ValueError("the clone lacks the history, git fetch --unshallow first")
    commits = git("log", "--first-parent", "--format=%H", BRANCH, "--", APPROVAL.name).decode().split()
    if len(commits) != 1: raise ValueError(f"main holds {len(commits)} commits that touch {APPROVAL.name}, exactly one is allowed")
    for name in (APPROVAL.name, *FILES):
        if git("show", f"{commits[0]}:./{name}") != (HERE / name).read_bytes(): raise ValueError(f"{name} is not the file of the lock commit")
    return commits[0]


def held():
    """(SHA-256 of the approval, lock commit), or ValueError. This is what training and scoring ask."""
    return approval(), lock()


def draft(day):
    return json.dumps({"approved_by": "Chad Holland", "date": day, "files": {name: digest(name) for name in FILES}}, indent=1) + "\n"


def main(argv):
    if argv[:1] == ["--draft"] and len(argv) == 2: print(draft(argv[1]), end=""); return 0
    try: print("APPROVED", *held()); return 0
    except ValueError as why: print("HOLD:", why); return 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
