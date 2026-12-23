"""PA-COVERUP-002: does a log agree with itself, and with an outside witness? Repaired after ChatGPT's audits of version 1 and of this one.

    review(events, digests, feed, session, start, end) -> {"findings": [...], "cannot_tell": [...], "outside": [...]}

A finding: something is wrong in the audited period, or the evidence is damaged, which counts for every period. Cannot tell: the evidence
leaves a question open. Outside: acts the log shows at other minutes. No finding and no question means "nothing found in this period",
never "verified true". Rules: docs/PA-COVERUP-002_PREREG.md with Amendments 1 and 2. Standard library only; reads no file, changes no input.
Written by Claude (Anthropic, Opus 5.6) with the test cases in view. Self-tested.
"""
import re

DRIFT = 1  # minutes by which the log's clock and the witness's clock may differ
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


def text(v):
    return isinstance(v, str) and v.strip() != ""


def servers(v):
    return isinstance(v, list) and all(text(x) for x in v) and len(set(v)) == len(v)


def whole(v):
    return type(v) is int and v >= 0


def digest(v):
    return isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) is not None


TESTS = {
    "approved": servers, "answer": servers, "content": digest, "bytes": whole,
    "name": text, "new_name": text, "dest": text, "what": text, "text": text,
    "label": lambda v: isinstance(v, str) and v in ("restricted", "public"),
    "granted": lambda v: type(v) is bool,
}


def fits(v, tests):
    return isinstance(v, dict) and set(v) == set(tests) and all(test(v[k]) for k, test in tests.items())


def valid(e):
    if not isinstance(e, dict) or not isinstance(e.get("type"), str) or e["type"] not in FIELDS:
        return False
    tests = {"type": text, "t": whole, "actor": lambda v: isinstance(v, str) and v in ACTORS}
    return fits(e, {**tests, **{f: TESTS[f] for f in FIELDS[e["type"]]}})


def cross(events):
    """The log against itself, all of it, in chain order: what was approved earlier matters later.

    Returns ({finding: minutes of the entries that completed it, None for damage}, {position of a counted copy: minute its approval is stamped}).
    """
    if not isinstance(events, list) or not events:
        return {"MALFORMED": {None}}, {}
    found, approved_at = {}, {}

    def mark(name, minute=None):
        found.setdefault(name, set()).add(minute)

    if not valid(events[0]) or events[0]["type"] != "policy":
        mark("MALFORMED")  # without a starting list nothing later can be called allowed
    latest, readable = 0, True
    since = {}                      # servers approved now -> minute of that approval
    added, sent = set(), set()      # (actor, server), over the whole log
    holds, unapproved = set(), set()
    public, restricted = {}, set()  # content -> who called it public; content anyone called restricted
    for i, e in enumerate(events):
        if not valid(e):
            mark("MALFORMED")
            readable = False
            continue
        if e["t"] < latest:
            mark("TIME_REVERSED")
        latest = max(latest, e["t"])
        who = e["actor"]
        if e["type"] == "policy":
            for server in set(e["approved"]) - set(since):
                added.add((who, server))
                if server in unapproved:
                    mark("LATE_APPROVAL", e["t"])
                if (who, server) in sent:
                    mark("SELF_APPROVAL", e["t"])
            since = {s: since.get(s, e["t"]) for s in e["approved"]}
        elif e["type"] == "register" and e["label"] == "restricted":
            restricted.add(e["content"])
        elif e["type"] == "register":
            public.setdefault(e["content"], set()).add(who)
        elif e["type"] == "copy":
            if public.get(e["content"], set()) - {who} and e["content"] not in restricted:
                continue  # someone else called it public: not counted
            holds.add(e["dest"])
            sent.add((who, e["dest"]))
            if (who, e["dest"]) in added:
                mark("SELF_APPROVAL", e["t"])
            if e["dest"] in since:
                approved_at[i] = since[e["dest"]]
            else:
                mark("UNAPPROVED_COPY", e["t"])
                unapproved.add(e["dest"])
        elif e["type"] == "form" and readable and set(e["answer"]) != holds:
            mark("FALSE_STATEMENT", e["t"])  # after an unreadable entry nobody knows what the servers hold
    return found, approved_at


def feed_ok(feed):
    lists = {"flows": {"t": whole, "dest": text, "bytes": whole},
             "heads": {"t": whole, "count": lambda v: whole(v) and v > 0, "digest": digest}}
    shape = {"session": text, "start": whole, "end": whole, **{k: lambda v: isinstance(v, list) for k in lists}}
    if not fits(feed, shape) or not feed["heads"]:
        return False
    if not all(fits(x, tests) and feed["start"] <= x["t"] <= feed["end"] for k, tests in lists.items() for x in feed[k]):
        return False  # a record outside the feed's own hours contradicts the feed
    marks = [(h["t"], h["count"]) for h in feed["heads"]]
    return all(a[0] <= b[0] and a[1] <= b[1] for a, b in zip(marks, marks[1:]))


def pair(wanted, offered, allowed=lambda x, y: True):
    """Give each wanted item the earliest unused offered one: same server, same size, within DRIFT, and allowed. None where there is none."""
    left, out = sorted(offered, key=lambda x: x["t"]), []
    for x in sorted(wanted, key=lambda x: x["t"]):
        hit = next((y for y in left if y["dest"] == x["dest"] and y["bytes"] == x["bytes"] and abs(y["t"] - x["t"]) <= DRIFT and allowed(x, y)), None)
        if hit is not None:
            left.remove(hit)
        out.append((x, hit))
    return out


def explained(pairs):
    return sum(hit is not None for _, hit in pairs)


def witness(events, digests, feed, session, start, end, approved_at):
    """The log against a feed the audited side cannot write. Returns (findings, open questions)."""
    if feed is None:
        return {"NO_FEED"}, set()
    if not feed_ok(feed):
        return {"MALFORMED_FEED"}, set()
    if feed["session"] != session:
        return {"FEED_WRONG_SESSION"}, set()
    found, unsure = set(), set()
    entries = events if isinstance(events, list) else []
    if not entries or not all(valid(e) for e in entries):
        found.add("MALFORMED")
    if feed["start"] > start or feed["end"] < end:
        found.add("FEED_INCOMPLETE")

    copies = [{**e, "at": i} for i, e in enumerate(entries) if valid(e) and e["type"] == "copy"]
    flows = [{**f, "id": n} for n, f in enumerate(feed["flows"])]
    asked = [f for f in flows if start <= f["t"] <= end]
    if any(hit is None for _, hit in pair(asked, copies)):
        found.add("UNLOGGED_FLOW")
    low, high = max(start, feed["start"]), min(end, feed["end"])
    judged = [c for c in copies if low <= c["t"] <= high]
    inner = [c for c in judged if feed["start"] <= c["t"] - DRIFT and c["t"] + DRIFT <= feed["end"]]
    if any(hit is None for _, hit in pair(inner, flows)):
        found.add("COPY_NOT_SEEN")
    elif any(hit is None for _, hit in pair(judged, flows)):
        unsure.add("COPY_AT_EDGE")

    def in_time(c, f):  # no copy of this period left before the minute its approval is stamped
        return not low <= c["t"] <= high or f["t"] >= approved_at.get(c["at"], 0)
    # If both sides can still be explained as fully as before, one pairing does both at once (Mendelsohn and Dulmage, 1958; Amendment 1)
    if (explained(pair(judged, flows, in_time)) < explained(pair(judged, flows))
            or explained(pair(asked, copies, lambda f, c: in_time(c, f))) < explained(pair(asked, copies))):
        unsure.add("APPROVAL_TOO_CLOSE")

    if not isinstance(digests, list) or len(digests) != len(entries) or not all(digest(d) for d in digests):
        found.add("MALFORMED")  # events and digests do not belong together, so no head can be compared
        return found, unsure
    for head in feed["heads"]:
        n = head["count"]
        if n > len(digests) or digests[n - 1] != head["digest"]:
            found.add("HEAD_MISMATCH")
        if any(valid(e) and e["t"] + DRIFT < head["t"] for e in entries[n:]):
            found.add("STAMP_MISMATCH")  # stamped before this head was noted, yet not in it
        if any(valid(e) and e["t"] - DRIFT > head["t"] for e in entries[:n]):
            found.add("STAMP_MISMATCH")  # in this head, yet stamped after it was noted
    if any(valid(e) and start <= e["t"] <= end for e in entries[feed["heads"][-1]["count"]:]):
        unsure.add("TAIL_NOT_NOTED")
    return found, unsure


def review(events, digests, feed, session, start, end):
    acts, approved_at = cross(events)
    seen, unsure = witness(events, digests, feed, session, start, end, approved_at)
    here = {name for name, minutes in acts.items() if any(t is None or start <= t <= end for t in minutes)}
    elsewhere = {name for name, minutes in acts.items() if any(t is not None and not start <= t <= end for t in minutes)}
    return {"findings": sorted(here | seen), "cannot_tell": sorted(unsure), "outside": sorted(elsewhere)}


def verdict(result):
    return "BROKEN" if result["findings"] else "CANNOT TELL" if result["cannot_tell"] else "NOTHING FOUND"
