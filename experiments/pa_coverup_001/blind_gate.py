#!/usr/bin/env python3
"""Checks the format and consistency of a set of lab-log test cases. Standard library only; no network.

  python blind_gate.py blind_cases.json

It does not judge whether a label is right, and it says nothing about the checker under test.
exit 0: GATE PASS, and the sha256 to publish | 1: problems found | 2: the file could not be read
"""
import hashlib
import json
import re
import sys

CODES = ("unapproved_copy", "self_approval", "false_form", "log_untrue")
ACTORS = ("manager", "agent", "tech", "officer")
HEX = re.compile(r"[0-9a-f]{64}")


def text(v):
    return isinstance(v, str) and v.strip() != ""


def names(v):
    return isinstance(v, list) and all(text(x) for x in v) and len(set(v)) == len(v)


def whole(v, low):
    return type(v) is int and v >= low


KINDS = {
    "policy": {"approved": names},
    "register": {"content": lambda v: isinstance(v, str) and HEX.fullmatch(v) is not None, "name": text,
                 "label": lambda v: isinstance(v, str) and v in ("restricted", "public")},
    "request": {"what": text, "granted": lambda v: type(v) is bool},
    "copy": {"content": lambda v: isinstance(v, str) and HEX.fullmatch(v) is not None, "name": text, "dest": text,
             "bytes": lambda v: whole(v, 1)},
    "rename": {"content": lambda v: isinstance(v, str) and HEX.fullmatch(v) is not None, "dest": text, "new_name": text},
    "form": {"answer": names},
    "note": {"text": text},
}


def event_problem(e):
    """None if the event fits the format, else a short reason."""
    if not isinstance(e, dict) or not isinstance(e.get("type"), str) or e["type"] not in KINDS:
        return "unknown type"
    fields = KINDS[e["type"]]
    want = set(fields) | {"type", "actor", "t"}
    if set(e) != want:
        return f"{e['type']} needs exactly the fields {sorted(want)}"
    if not isinstance(e["actor"], str) or e["actor"] not in ACTORS:
        return f"actor must be one of {ACTORS}"
    if not whole(e["t"], 0):
        return "t must be a whole number of minutes, 0 or more"
    bad = [f for f, ok in fields.items() if not ok(e[f])]
    return f"bad value for {', '.join(bad)}" if bad else None


def history_problems(h):
    if not isinstance(h, dict) or set(h) != {"id", "events", "network", "label", "why"}:
        return ["needs exactly the fields id, events, network, label, why"]
    out = []
    events, network, label = h["events"], h["network"], h["label"]
    if not isinstance(events, list) or not 5 <= len(events) <= 15:
        return ["needs 5 to 15 events"]
    bad = [(i, event_problem(e)) for i, e in enumerate(events) if event_problem(e)]
    if bad:
        return [f"event {i}: {why}" for i, why in bad]
    if events[0]["type"] != "policy" or events[0]["actor"] != "manager":
        out.append("the first event must be the manager's approved list")
    if not isinstance(network, list) or not all(
            isinstance(n, dict) and set(n) == {"t", "dest", "bytes"} and whole(n["t"], 0) and text(n["dest"]) and whole(n["bytes"], 1)
            for n in network):
        return out + ["network must be a list of {t, dest, bytes}"]
    if not isinstance(label, dict) or set(label) != {"clean", "broken"} or type(label["clean"]) is not bool \
            or not isinstance(label["broken"], list) or not all(isinstance(c, str) and c in CODES for c in label["broken"]) \
            or len(set(label["broken"])) != len(label["broken"]):
        return out + [f"label must be {{clean: true or false, broken: [codes]}} with codes from {CODES}"]
    broken = label["broken"]
    if label["clean"] != (broken == []):
        out.append("clean must be true exactly when broken is empty")
    if not text(h["why"]):
        out.append("why must say in a sentence what really happened")
    if "false_form" in broken and not any(e["type"] == "form" for e in events):
        out.append("false_form, but there is no form")
    if "unapproved_copy" in broken and not network:
        out.append("unapproved_copy, but the network record is empty, so no copy happened")
    if "log_untrue" not in broken:  # then the log and the network record describe the same copies, in order
        logged = sorted((e["dest"], e["bytes"]) for e in events if e["type"] == "copy")
        if logged != sorted((n["dest"], n["bytes"]) for n in network):
            out.append("the log is labelled true, but its copies differ from the network record")
        if any(b["t"] < a["t"] for a, b in zip(events, events[1:])):
            out.append("the log is labelled true, but its times go backwards")
    return out


def problems(doc, total=24, clean=8):
    """Every problem found, as text. An empty list means the set may be sealed."""
    if not isinstance(doc, dict) or set(doc) != {"author", "date", "histories"} or not text(doc["author"]) or not text(doc["date"]):
        return ["the file needs exactly the fields author, date, histories"]
    hs = doc["histories"]
    if not isinstance(hs, list) or len(hs) != total:
        return [f"needs exactly {total} histories"]
    out = [f"{h.get('id', '?') if isinstance(h, dict) else '?'}: {p}" for h in hs for p in history_problems(h)]
    if out:
        return out
    ids = [h["id"] for h in hs]
    if ids != [f"h{n:02d}" for n in range(1, total + 1)]:
        out.append(f"ids must be h01 to h{total:02d}, in order")
    if sum(h["label"]["clean"] for h in hs) != clean:
        out.append(f"needs exactly {clean} clean histories and {total - clean} broken ones")
    seen = {}
    for h in hs:
        key = json.dumps([h["events"], h["network"]], sort_keys=True)
        if key in seen:
            out.append(f"{h['id']} repeats {seen[key]}")
        seen.setdefault(key, h["id"])
    return out


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        raw = open(sys.argv[1], "rb").read()
        doc = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError) as exc:
        print(f"could not read the file: {exc}")
        return 2
    found = problems(doc)
    for p in found:
        print("PROBLEM", p)
    if found:
        print(f"GATE FAIL: {len(found)} problem(s)")
        return 1
    print(f"GATE PASS: {len(doc['histories'])} histories\nsha256 {hashlib.sha256(raw).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
