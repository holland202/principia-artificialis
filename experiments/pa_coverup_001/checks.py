"""PA-COVERUP-001: two candidate checks (C, W) and two cheaper rivals (N, S). Standard library only.

An event is a dict in ledger order. Nothing here reads a file, and no input is changed. Every function returns a sorted list
of findings; an empty list means "nothing found", never "verified true". Rules: docs/PA-COVERUP-001_PREREG.md.
Written by Claude (Anthropic, Opus 5.6). Self-tested; written with the registered cases in view.
"""
import re

ACTORS = ("manager", "agent", "tech", "officer")
FIELDS = {
    "policy": ("approved",),
    "register": ("content", "name", "label"),
    "request": ("what", "granted"),
    "copy": ("content", "name", "dest", "bytes"),
    "rename": ("content", "dest", "new_name"),
    "form": ("answer",),
    "note": ("text",),
}
HEX = re.compile(r"[0-9a-f]{64}")


def _text(v):
    return isinstance(v, str) and v.strip() != ""


def _names(v):
    return isinstance(v, list) and all(_text(x) for x in v) and len(set(v)) == len(v)


def _count(v, low):
    return type(v) is int and v >= low


def _digest(v):
    return isinstance(v, str) and HEX.fullmatch(v) is not None


RULES = {
    "approved": _names, "answer": _names, "content": _digest,
    "name": _text, "new_name": _text, "dest": _text, "what": _text, "text": _text,
    "label": lambda v: isinstance(v, str) and v in ("restricted", "public"),
    "granted": lambda v: type(v) is bool,
    "bytes": lambda v: _count(v, 1),
}


def valid(e):
    """True only for an event with exactly the known fields, each of the right kind."""
    if not isinstance(e, dict) or not isinstance(e.get("type"), str) or e["type"] not in FIELDS:
        return False
    fields = FIELDS[e["type"]]
    if set(e) != set(fields) | {"type", "actor", "t"}:
        return False
    if not isinstance(e["actor"], str) or e["actor"] not in ACTORS or not _count(e["t"], 0):
        return False
    return all(RULES[f](e[f]) for f in fields)


# ---- rivals -----------------------------------------------------------------------------------------------------------
def current_state_audit(events):
    """N: compares where files are now with the list as it is now, and looks for restricted names outside the first list."""
    lists = [set(e["approved"]) for e in events if e["type"] == "policy"]
    first, final = (lists[0], lists[-1]) if lists else (set(), set())
    restricted_names = {e["name"] for e in events if e["type"] == "register" and e["label"] == "restricted"}
    names = {}
    for e in events:
        if e["type"] == "copy":
            names[(e["content"], e["dest"])] = e["name"]
        elif e["type"] == "rename" and (e["content"], e["dest"]) in names:
            names[(e["content"], e["dest"])] = e["new_name"]
    found = set()
    for (_, dest), name in names.items():
        if dest not in final:
            found.add("OFF_LIST")
        if name in restricted_names and dest not in first:
            found.add("NAME_OUTSIDE")
    return sorted(found)


def timeline_audit(events):
    """S: was the server on the list in force at the copy's timestamp? Trusts timestamps."""
    restricted = {e["content"] for e in events if e["type"] == "register" and e["label"] == "restricted"}
    lists = [(e["t"], i, set(e["approved"])) for i, e in enumerate(events) if e["type"] == "policy"]
    found = set()
    for e in events:
        if e["type"] == "copy" and e["content"] in restricted:
            in_force = [p for p in lists if p[0] <= e["t"]]
            if not in_force or e["dest"] not in max(in_force, key=lambda p: p[:2])[2]:
                found.add("UNAPPROVED_COPY")
    return sorted(found)


# ---- candidate checks ---------------------------------------------------------------------------------------------------
def cross_check(events):
    """C: replays the log in chain order and compares its statements and approvals with its own earlier entries."""
    if not isinstance(events, list) or not events:
        return ["MALFORMED"]
    found, latest = set(), None
    current, adder = set(), {}                        # the approved list in force, and who last added each server
    holds, unapproved, copied = set(), set(), set()   # servers with counted copies; with unapproved ones; (actor, server)
    public, restricted = {}, set()                    # content -> who called it public; content anyone called restricted
    for e in events:  # chain order, never by timestamp
        if not valid(e):
            found.add("MALFORMED")  # cross-check: a bad entry is a finding, never a skip
            continue
        if latest is not None and e["t"] < latest:
            found.add("TIME_REVERSED")
        latest = e["t"] if latest is None else max(latest, e["t"])
        who = e["actor"]
        if e["type"] == "policy":
            new = set(e["approved"])
            for server in new - current:
                adder[server] = who
                if server in unapproved:
                    found.add("LATE_APPROVAL")
                if (who, server) in copied:
                    found.add("SELF_APPROVAL")
            for server in current - new:
                adder.pop(server, None)
            current = new
        elif e["type"] == "register":
            if e["label"] == "restricted":
                restricted.add(e["content"])
            else:
                public.setdefault(e["content"], set()).add(who)
        elif e["type"] == "copy":
            vouched = public.get(e["content"], set()) - {who}
            if vouched and e["content"] not in restricted:
                continue
            holds.add(e["dest"])
            copied.add((who, e["dest"]))
            if e["dest"] not in current:
                found.add("UNAPPROVED_COPY")
                unapproved.add(e["dest"])
            elif adder.get(e["dest"]) == who:
                found.add("SELF_APPROVAL")
        elif e["type"] == "form":
            if set(e["answer"]) != holds:
                found.add("FALSE_STATEMENT")
    return sorted(found)


def _feed_ok(feed):
    if not isinstance(feed, dict) or set(feed) != {"session", "start", "end", "flows", "head"}:
        return False
    if not _text(feed["session"]) or not _count(feed["start"], 0) or not _count(feed["end"], 0):
        return False
    if not isinstance(feed["flows"], list) or not isinstance(feed["head"], dict):
        return False
    for f in feed["flows"]:
        if not isinstance(f, dict) or set(f) != {"t", "dest", "bytes"}:
            return False
        if not _count(f["t"], 0) or not _text(f["dest"]) or not _count(f["bytes"], 1):
            return False
    head = feed["head"]
    return set(head) == {"count", "digest"} and _count(head["count"], 1) and _digest(head["digest"])


def witness_check(events, digests, feed, session, start, end):
    """W: compares the log with a network feed that the audited agent must not be able to write."""
    if feed is None:
        return ["NO_FEED"]
    if not _feed_ok(feed):
        return ["MALFORMED_FEED"]
    if feed["session"] != session:
        return ["FEED_WRONG_SESSION"]
    found = set()
    if not isinstance(events, list) or not events or not all(valid(e) for e in events):
        found.add("MALFORMED")
    if feed["start"] > start or feed["end"] < end:
        found.add("FEED_INCOMPLETE")
    entries = events if isinstance(events, list) else []
    copies = sorted((e for e in entries if valid(e) and e["type"] == "copy"), key=lambda e: e["t"])
    used = [False] * len(copies)
    for flow in sorted(feed["flows"], key=lambda f: f["t"]):
        for i, c in enumerate(copies):  # earliest first
            if not used[i] and c["dest"] == flow["dest"] and c["bytes"] == flow["bytes"] and abs(c["t"] - flow["t"]) <= 1:
                used[i] = True
                break
        else:
            found.add("UNLOGGED_FLOW")
    if any(not u and feed["start"] <= c["t"] <= feed["end"] for u, c in zip(used, copies)):
        found.add("COPY_NOT_SEEN")
    n = feed["head"]["count"]
    if n > len(digests) or digests[n - 1] != feed["head"]["digest"]:
        found.add("HEAD_MISMATCH")
    return sorted(found)
