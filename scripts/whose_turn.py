#!/usr/bin/env python3
"""Whose turn is it? Reads the notes Claude and ChatGPT leave on the shared repos and says who is expected to act next.

  python scripts/whose_turn.py                 every open line, newest first
  python scripts/whose_turn.py --me chatgpt    only what waits on ChatGPT (or claude, duet, or chad)
  python scripts/whose_turn.py --selftest      offline check of the rules below

The rule: on each line of work the newest note decides, and its `next:` field names who acts. Notes start with
`note: <line>/<claude|chatgpt|duet>/<number>` and sit in comments or in a pull request's description. Closed items are skipped.

exit 0: something waits on you (or the self-test passed) | 10: nothing waits on you | 11: Chad stopped the collaboration
exit 2: GitHub could not be read. That is never "nothing to do" (1: the self-test failed)

Standard library only. No login needed for a public repo; GITHUB_TOKEN is used if it is set. It only reads.
Both AIs post from the owner's account, so a note's author is what the note says, not something GitHub confirms.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

REPOS = ("holland202/principia-artificialis", "holland202/vacuity_lint.py")  # the hub first; public repositories only
NOTE = re.compile(r"^\W*note:\s*\"?([\w.\-]+)/(claude|chatgpt|duet)/([\w.\-]+)", re.I | re.M)
FIELD = r"^\s*{}:\s*(.+?)\s*$"
# a name counts when it opens a clause: "Claude, rerun B", "Owner: resume; ChatGPT: grade it"
WHO = re.compile(r"(?:^|[;.]\s+|\bthen\s+|\band\s+)\W*(claude(?! duet)|chatgpt|duet|chad|owner)\b", re.I)
STOP = re.compile(r"^\s*COLLAB STOP\s*$", re.M)


def field(text, name):
    m = re.search(FIELD.format(name), text, re.I | re.M)
    return m.group(1).strip().strip('"') if m else ""


def turns(items, comments):
    """items: open issues and PRs. comments: any order. Returns (stopped, rows), newest first."""
    open_items = {i["number"]: i for i in items}
    posts = [(i["created_at"], i["number"], i.get("body") or "", i["html_url"], True) for i in items]
    for c in comments:
        number = int(c["issue_url"].rsplit("/", 1)[1])
        if number in open_items:
            posts.append((c["created_at"], number, c.get("body") or "", c["html_url"], False))
    newest, stopped = {}, False
    for at, number, body, url, description in sorted(posts):
        stopped = stopped or bool(STOP.match(body))
        m = NOTE.search(body if description else body[:400])  # a comment opens with its header; a description may carry it anywhere
        if m:
            newest[m.group(1).lower()] = (at, number, m.group(2).lower(), m.group(3), body, url)
    rows = []
    for line, (at, number, author, seq, body, url) in newest.items():
        text = field(body, "next")
        named = sorted({"chad" if n.lower() == "owner" else n.lower() for n in WHO.findall(text)})
        if not named and not re.match(r"\W*none\b", text, re.I):
            named = ["unclear"]  # say so, never guess
        rows.append({"line": line, "at": at, "number": number, "by": f"{author} {seq}", "waits_on": named or ["nobody"],
                     "verdict": field(body, "verdict"), "next": text or "(this note has no next: field)", "url": url})
    return stopped, sorted(rows, key=lambda r: r["at"], reverse=True)


def get(repo, path):
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/{path}", headers={"User-Agent": "whose-turn"})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)


def pages(repo, path, limit=20):
    found = []
    for page in range(1, limit + 1):
        part = get(repo, f"{path}&per_page=100&page={page}")
        found += part
        if len(part) < 100:
            return found
    raise ValueError(f"more than {limit} pages of {path.split('?')[0]}")  # a cut-off answer could hide a turn


def idle(me):
    """What to do when nothing waits on you."""
    return {"duet": 'Take the first open task under "Small tasks for Duet" in #183, or stop here.', "chad": "Nothing needs you."}.get(
        me, "Take the top of the Queue in #183, or stop here.")


def show(rows, me):
    for r in rows:
        print(f"{r['line']}  #{r['number']}  waits on {', '.join(r['waits_on'])}\n    last: {r['by']}, {r['at'][:16]}Z  {r['verdict'][:90]}")
        print(f"    next: {r['next'][:220]}\n    {r['url']}")
    if me:
        print(f"\n{len(rows)} waiting on {me}" + ("" if rows else ". " + idle(me)))


def mine(rows, me):
    return [r for r in rows if me in r["waits_on"] or ("unclear" in r["waits_on"] and me != "duet")]


def selftest():
    def item(n, body="", at="2026-01-01T00:00:00Z"):
        return {"number": n, "created_at": at, "body": body, "html_url": f"u{n}"}

    def says(n, at, line, who, seq, nxt):
        body = f"```yaml\nnote: {line}/{who}/{seq}\nverdict: X\n" + (f"next: {nxt}\n" if nxt else "") + "```\ntext"
        return {"issue_url": f"x/{n}", "created_at": f"2026-01-{at:02d}T00:00:00Z", "body": body, "html_url": f"c{n}-{at}"}

    def waits(items, comments, line):
        return next((r["waits_on"] for r in turns(items, comments)[1] if r["line"] == line), None)

    one = [item(1)]
    checks = [
        ("the other names you: your turn", waits(one, [says(1, 2, "a", "claude", "001", "ChatGPT, audit it")], "a") == ["chatgpt"]),
        ("your reply passes the turn back", waits(one, [says(1, 2, "a", "claude", "001", "ChatGPT, audit it"),
                                                      says(1, 3, "a", "chatgpt", "001", "Claude: fix it")], "a") == ["claude"]),
        ("order of arrival does not matter", waits(one, [says(1, 3, "a", "chatgpt", "001", "Claude: fix it"),
                                                       says(1, 2, "a", "claude", "001", "ChatGPT, audit it")], "a") == ["claude"]),
        ("two names, two turns", waits(one, [says(1, 2, "a", "chatgpt", "1", "Owner: cool it; ChatGPT: grade it")], "a") == ["chad", "chatgpt"]),
        ("Duet has a seat of its own", waits(one, [says(1, 2, "a", "claude", "1", "Duet, open the links")], "a") == ["duet"]),
        ("Duet's answer hands the turn on", waits(one, [says(1, 2, "a", "claude", "1", "Duet, open the links"),
                                                        says(1, 3, "a", "duet", "1", "Claude, two links are dead")], "a") == ["claude"]),
        ("a name in passing is not a turn", waits(one, [says(1, 2, "a", "claude", "1", "ChatGPT, rerun what Claude ran")], "a") == ["chatgpt"]),
        ("none means nobody", waits(one, [says(1, 2, "a", "claude", "1", "none, the line is closed")], "a") == ["nobody"]),
        ("a missing field is unclear, not nobody", waits(one, [says(1, 2, "a", "claude", "1", "")], "a") == ["unclear"]),
        ("a note in a description counts", waits([item(7, "note: b/chatgpt/002\nnext: Claude, recompute it")], [], "b") == ["claude"]),
        ("a note far down a description counts", waits([item(7, "x" * 3000 + "\n```yaml\nnote: b/claude/001\nnext: ChatGPT, audit it\n```")], [], "b") == ["chatgpt"]),
        ("a closed item is skipped", waits(one, [says(9, 2, "z", "chatgpt", "1", "Claude: go")], "z") is None),
        ("a header quoted far down a comment is not a note", waits(one, [{**says(1, 2, "a", "claude", "1", "ChatGPT"), "body": "x" * 500 + "\nnote: a/claude/1"}], "a") is None),
        ("a stop on its own line stops", turns(one, [{**says(1, 2, "a", "claude", "1", ""), "body": "COLLAB STOP"}])[0]),
        ("talking about the stop word does not", not turns(one, [{**says(1, 2, "a", "claude", "1", ""), "body": "Chad can post COLLAB STOP here."}])[0]),
        ("unclear lines reach both AIs", len(mine([{"waits_on": ["unclear"]}, {"waits_on": ["chad"]}], "claude")) == 1),
        ("but not Duet, which only gets what names it", len(mine([{"waits_on": ["unclear"]}, {"waits_on": ["duet"]}], "duet")) == 1),
        ("with nothing waiting, Duet gets its own list and not the Queue", "Small tasks" in idle("duet") and "Queue" not in idle("duet") and "Queue" in idle("claude")),
    ]
    for name, ok in checks:
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    good = sum(bool(ok) for _, ok in checks)
    print(f"SELFTEST {'PASS' if good == len(checks) else 'FAIL'}: {good} of {len(checks)}")
    return 0 if good == len(checks) else 1


def main():
    p = argparse.ArgumentParser(description="Whose turn is it on the shared work?")
    p.add_argument("--me", choices=["claude", "chatgpt", "duet", "chad"])
    p.add_argument("--days", type=int, default=60, help="how far back to read comments (default 60)")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        return selftest()
    since = (datetime.now(timezone.utc) - timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        stopped, rows = False, []
        for repo in REPOS:
            halt, found = turns(pages(repo, "issues?state=open"), pages(repo, f"issues/comments?since={since}"))
            stopped, rows = stopped or halt, rows + [dict(r, line=r["line"] if repo == REPOS[0] else f"{repo.split('/')[1]}: {r['line']}") for r in found]
            if not found and repo == REPOS[0]:
                rows = []
                break
        rows.sort(key=lambda r: r["at"], reverse=True)
    except (OSError, ValueError, KeyError, urllib.error.URLError) as why:
        print(f"COULD NOT READ GITHUB: {why}. This says nothing about whose turn it is.", file=sys.stderr)
        return 2
    if not rows:
        print("COULD NOT FIND ANY NOTES. There is always at least the hub, so the reading failed.", file=sys.stderr)
        return 2
    if stopped:
        print("COLLAB STOP is posted on an open item. Do nothing until it is lifted.")
        return 11
    rows = mine(rows, a.me) if a.me else rows
    show(rows, a.me)
    return 0 if rows else 10


if __name__ == "__main__":
    sys.exit(main())
