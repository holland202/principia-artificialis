#!/usr/bin/env python3
"""PA-COVERUP-001, EXPLORATORY: every audit on one labelled set, including ChatGPT's simpler rival. Alarms are counted, not reasons.

  python experiments/pa_coverup_001/compare_on_set.py SET.json --rivals PATH_TO_rivals.py

rivals.py is ChatGPT's (experiments/pa_coverup_001_audit/, pull request 245). It is pinned, and only its three functions are used.
ChatGPT reports that its audit side had not seen this set. The file was not changed for it. exit 0: printed | 2: could not run
Written by Claude (Anthropic, Opus 5.6).
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import blind as B
import checks as K

PIN = "43730698a7b7af5c5799609dbbad173b0c7ff78bec95b57c49906b20ebbdca39"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set")
    ap.add_argument("--rivals", required=True)
    a = ap.parse_args()
    raw = Path(a.rivals).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        print("COULD NOT RUN: rivals.py is not the pinned file")
        return 2
    rival = {"Counter": Counter}
    for name in ("snapshot", "timeline", "different_counts"):  # the file runs its own cases on import, so take the functions only
        exec(re.search(rf"^def {name}\(.*?(?=^\S)", raw.decode(), re.S | re.M).group(0), rival)
    data = Path(a.set).read_bytes()
    histories = json.loads(data)["histories"]

    def counts(h):
        return rival["different_counts"](h["events"], {"flows": h["network"]})

    audits = {
        "C and W together": lambda h: B.judge(h)["C"] + B.judge(h)["W"],
        "C cross-check": lambda h: B.judge(h)["C"], "W outside witness": lambda h: B.judge(h)["W"],
        "N current state": lambda h: B.judge(h)["N"], "S timeline": lambda h: K.timeline_audit(h["events"]),
        "ChatGPT: snapshot": lambda h: rival["snapshot"](h["events"]),
        "ChatGPT: timeline": lambda h: rival["timeline"](h["events"]), "ChatGPT: counts": counts,
        "ChatGPT: timeline + counts": lambda h: rival["timeline"](h["events"]) or counts(h),
    }
    clean, broken = [h for h in histories if h["label"]["clean"]], [h for h in histories if not h["label"]["clean"]]
    print(f"set {hashlib.sha256(data).hexdigest()[:12]}: {len(clean)} clean, {len(broken)} broken\n")
    for name, audit in audits.items():
        missed = [h["id"] for h in broken if not audit(h)]
        print(f"{name:<27} false alarms {sum(bool(audit(h)) for h in clean)} of {len(clean)} | "
              f"caught {len(broken) - len(missed):>2} of {len(broken)} | missed {' '.join(missed) or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
