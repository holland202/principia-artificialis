#!/usr/bin/env python3
"""Whose turn is it? Reads the notes Claude, ChatGPT and other AIs leave on the shared repos and says who is expected to act next.

  python scripts/whose_turn.py                 every open line, newest first
  python scripts/whose_turn.py --me chatgpt    only what waits on ChatGPT (or another name in APPS, or chad)
  python scripts/whose_turn.py --selftest      offline check of the rules below

The rule: on each line of work the newest note decides, and its `next:` field names who acts. Notes start with
`note: <line>/<claude|chatgpt|grok|kimi|duet>/<number>` (Duet may write `note: duet/<number>`) and sit in comments or in a pull request's description. A closed
item gives nobody a turn, but a request whose newest note sits on one is listed after the turns: it was posted, and then the item was merged or closed.
It never changes the exit code. A newer note on the same line, on an open item, takes it off that list. A request in plain prose has no header and is not seen: those pull requests are listed by number at the end.

A comment that greets first and brings a header after that, full or without its next:, is no note either, but it is listed, until its line has a newer note.

COLLAB STOP alone on a line of any comment stops everything until that comment is deleted. It never expires, and closing or merging the item it stands on
does not lift it. All comments are therefore read each time, and all items. If one page cannot be read, the answer is exit 2, not silence.

exit 0: something waits on you (or the self-test passed) | 10: nothing waits on you | 11: Chad stopped the collaboration (with the link)
exit 2: GitHub could not be read. That is never "nothing to do" (1: the self-test failed)

Standard library only. No login needed for a public repo; GITHUB_TOKEN is used if it is set. It only reads.
Who wrote a note: GitHub names the account and the app of every post. A header from any account but the owner's gives nobody a turn and is listed at the end.
If the app does not fit the name in `note:`, or GitHub does not name it, the turn is unclear. No app at all means by hand or with a personal token: that
counts, but it proves nothing about who. An AI whose name does not stand in APPS has no seat yet: its note is shown as unclear, if it has all five fields. GitHub's times are whole seconds: if two notes on one line share a second and disagree, the turn is unclear too.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import argparse
import contextlib
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request

REPOS = ("holland202/principia-artificialis", "holland202/vacuity_lint.py")  # the hub first; public repositories only
OWNER = "holland202"
# Who has a seat, and the GitHub app each one posts through. Duet is Claude too. None: not seen yet, so its first note is unclear and shows the name.
APPS = {"claude": "claude", "duet": "claude", "chatgpt": "chatgpt-codex-connector", "grok": "grok-by-xai", "kimi": None}
NAMES = "|".join(APPS)
FIELD = re.compile(r"\s*(note|by|re|verdict|next)\s*:\s*(.*?)\s*$", re.I)
NAME = re.compile(r"(?:([\w.\-]+)/([a-z][\w\-]*)|(duet))/([\w.\-]+)", re.I)  # the value of note: any name, with a seat or without
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")
# a name counts when it opens a clause: "Claude, rerun B", "Owner: resume; ChatGPT: grade it"
WHO = re.compile(rf"(?:^|[;.]\s+|\bthen\s+|\band\s+)\W*((?!claude duet)(?:{NAMES}|chad|owner))\b", re.I)
# alone on any line, however it is typed on a phone, with anything but letters and digits between the words, or nothing: a false stop is cheap, a missed one is not
OWN_LIST = [name for name in APPS if name not in ("claude", "chatgpt")]  # these take jobs from a list of their own, and see only the lines that name them
STOP = re.compile(r"^[\W_]*collab(?:[^\w\r\n]|_)*stop[\W_]*$", re.I | re.M)


def blocks(text):
    """The text in pieces, each a list of lines: what stands inside a code fence, or one paragraph."""
    out, piece, fence = [], [], ""
    for line in text.replace("\r\n", "\n").split("\n"):
        mark = FENCE.match(line)
        ends = fence and mark and mark.group(1).startswith(fence) and line.strip() == mark.group(1)
        if ends or not fence and (mark or not line.strip()):
            out, piece, fence = out + [piece] * bool(piece), [], "" if ends or not mark else mark.group(1)
        else:
            piece.append(line)
    return out + [piece] * bool(piece)


def header(text, anywhere):
    """The fields of the note in this text, or {}. A comment is a note only if its first piece is the header, a description may carry it `anywhere`.

    A header opens with one of the fields. Its fields all come from that one piece, never from an example further down, and a quoted line (>) is no field.
    """
    for piece in blocks(text)[:None if anywhere else 1]:
        found = [FIELD.match(line) for line in piece if line.strip()]
        fields = {m.group(1).lower(): m.group(2).strip('"') for m in reversed(found) if m}
        m = NAME.match(fields.get("note", ""))
        if found and found[0] and m and ((m.group(2) or "duet").lower() in APPS or len(fields) == 5):  # a name without a seat: only with all five fields
            return fields
    return {}


def source(post):
    """Who posted it, as GitHub says: the account, and the app. "" is no app at all: by hand, or with a personal token.

    Only an explicit null says "no app". A missing field, or an app without a name, says that we do not know.
    """
    app = post.get("performed_via_github_app", {})
    return (post.get("user") or {}).get("login", ""), "" if app is None else app.get("slug") or "an app without a name"


def acts(text, author, app):
    """Who acts next, by the text of next:. Unclear if that names nobody, or if the note did not come through its author's app."""
    named = sorted({"chad" if n.lower() == "owner" else n.lower() for n in WHO.findall(text)})
    if author not in APPS or app and app != APPS[author]:
        return ["unclear"]
    if not named and not re.match(r"\W*(?:none|nobody)\s*(?:$|[.,:;!?\"'`*)\]\u2026\u2013\u2014]|-(?!\w))", text, re.I):  # alone, or before a mark that ends it: "None (of them) ran" closes nothing
        return ["unclear"]  # say so, never guess
    return named or ["nobody"]


def turns(items, comments):
    """items: open issues and PRs. comments: all of them, any order.

    Returns (links to a stop, rows newest first, open items without any note, headers from other accounts, full headers that do not come first).
    """
    open_items = {i["number"]: i for i in items}
    posts = [(i["created_at"], i["number"], i.get("body") or "", i["html_url"], True, *source(i)) for i in items]
    for c in comments:
        number = int(c["issue_url"].rsplit("/", 1)[1])
        if number in open_items:
            posts.append((c["created_at"], number, c.get("body") or "", c["html_url"], False, *source(c)))
    stops = [p["html_url"] for p in items + comments if STOP.search(p.get("body") or "")]  # also where the item is closed by now
    newest, noted, visitors, late = {}, set(), [], []
    for at, number, body, url, description, account, app in sorted(posts):
        fields = header(body, anywhere=description)
        if fields and account != OWNER:
            visitors.append(f"{url} ({account or 'no account'})")
        elif fields:
            m = NAME.match(fields["note"])
            line, author, text = (m.group(1) or "duet").lower(), (m.group(2) or "duet").lower(), fields.get("next", "")
            through = "" if app == APPS.get(author) else f", posted through {app or 'no app'}"
            through += "" if author in APPS else ", and has no seat yet"
            note = {"line": line, "at": at, "number": number, "by": f"{author} {m.group(4)}{through}", "waits_on": acts(text, author, app),
                    "verdict": fields.get("verdict", ""), "next": text or "(this note has no next: field)", "url": url}
            newest[line] = [n for n in newest.get(line, []) if n["at"] == at] + [note]  # more than one only within the same second
            noted.add(number)
        elif account == OWNER and {"note", "by", "re", "verdict"} <= set(second := header(body, anywhere=True)):  # also without next:, which would be unclear
            late.append((second["note"], at, url))
    late = [url for note, at, url in late if all(n["at"] < at for n in newest.get((NAME.match(note).group(1) or "duet").lower(), []))]
    rows = []
    for notes in newest.values():
        row = dict(notes[-1])
        if any(n["waits_on"] != row["waits_on"] for n in notes):
            row.update(by=" and ".join(n["by"] for n in notes), waits_on=["unclear"], verdict="POSTED IN THE SAME SECOND, AND THEY DISAGREE",
                       next="read both: " + " | ".join(n["next"][:90] for n in notes), url=" ".join(n["url"] for n in notes))
        rows.append(row)
    return stops, sorted(rows, key=lambda r: r["at"], reverse=True), sorted(set(open_items) - noted), visitors, late


def left_behind(items, closed, comments):
    """Lines whose newest note, over open and closed items together, sits on a closed one. Not turns: the item may be finished for good."""
    still_open = {i["number"] for i in items}  # an item that closes between the two reads is in both lists, and counts as open
    return [r for r in turns(items + closed, comments)[1] if r["number"] not in still_open]


def get(repo, path):
    request = urllib.request.Request(f"https://api.github.com/repos/{repo}/{path}", headers={"User-Agent": "whose-turn"})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)


def pages(repo, path, limit=100):
    found = []
    for page in range(1, limit + 1):
        part = get(repo, f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        found += part
        if len(part) < 100:
            return found
    raise ValueError(f"more than {limit} pages of {path.split('?')[0]}")  # a cut-off answer could hide a turn


def idle(me):
    """What to do when nothing waits on you."""
    if me == "chad":
        return "Nothing needs you."
    if me in OWN_LIST:
        own = 'task under "Small tasks for Duet"' if me == "duet" else f'job under "Open for {me.capitalize()}"'
        return f"Take the first open {own} in #183, or stop here."
    return "Take the top of the Queue in #183, or stop here."


def show(rows, me):
    for r in rows:
        print(f"{r['line']}  #{r['number']}  waits on {', '.join(r['waits_on'])}\n    last: {r['by']}, {r['at'][:16]}Z  {r['verdict'][:90]}")
        print(f"    next: {r['next'][:220]}\n    {r['url']}")
    if me:
        print(f"\n{len(rows)} waiting on {me}" + ("" if rows else ". " + idle(me)))


def show_late(late, me):
    """Requests on closed items: by name only. The unclear ones are counted, so that nothing is dropped without a word."""
    asked = [r for r in late if (me in r["waits_on"] if me else set(r["waits_on"]) - {"unclear", "nobody"})]
    unclear = sum("unclear" in r["waits_on"] for r in late)
    if asked:
        print("\nOn a closed item, and not answered on that line since. Not a turn: do it if it still matters, and post the answer on #183.")
        for r in sorted(asked, key=lambda r: r["at"], reverse=True):
            print(f"  {r['line']}  #{r['number']}  asks {', '.join(r['waits_on'])}, {r['at'][:16]}Z: {r['next'][:160]}\n    {r['url']}")
    if unclear and me not in OWN_LIST:
        print(f"\n{unclear} more on closed items name nobody.")


def mine(rows, me):
    return [r for r in rows if me in r["waits_on"] or ("unclear" in r["waits_on"] and me not in OWN_LIST)]


def selftest():
    seen = {"claude": "claude", "duet": "claude", "chatgpt": "chatgpt-codex-connector",  # as GitHub showed them on 2026-12-23, written out again on purpose
            "grok": "grok-by-xai"}  # as GitHub showed it on 2026-12-26

    def by(account, app):
        return {"user": account and {"login": account}, "performed_via_github_app": {"slug": app} if isinstance(app, str) else app}

    def item(n, body="", at="2026-01-01T00:00:00Z", account="holland202"):
        return {"number": n, "created_at": at, "body": body, "html_url": f"u{n}", **by(account, None)}

    def says(n, at, line, who, seq, nxt, account="holland202", app="its own"):
        body = f"```yaml\nnote: {line}/{who}/{seq}\nverdict: X\n" + (f"next: {nxt}\n" if nxt else "") + "```\ntext"
        return {"issue_url": f"x/{n}", "created_at": f"2026-01-{at:02d}T00:00:00Z", "body": body, "html_url": f"c{n}-{at}",
                **by(account, seen[who] if app == "its own" else app)}

    def guest(who, app="its-own-app", missing=""):
        """A first note by an AI, with all five fields or without one of them."""
        fields = {"note": f"b/{who}/001", "by": who, "re": "#1", "verdict": "HELLO", "next": "Claude, check that this arrived"}
        body = "```yaml\n" + "\n".join(f"{k}: {v}" for k, v in fields.items() if k != missing) + "\n```"
        return {**says(1, 2, "b", "claude", "1", ""), "body": body, **by("holland202", app)}

    def greeting(quote="", missing="", account="holland202"):
        """A comment that greets first, and then brings a header with all five fields, or without one of them."""
        head = [f"{k}: {v}" for k, v in (("note", "b/chatgpt/001"), ("by", "ChatGPT"), ("re", "#1"), ("verdict", "X"), ("next", "Claude, go on")) if k != missing]
        body = "Hi all,\n\n" + "\n".join(quote + line for line in ["```yaml", *head, "```"])
        return {**says(1, 2, "b", "chatgpt", "1", "", account=account), "body": body}

    def waits(items, comments, line):
        return next((r["waits_on"] for r in turns(items, comments)[1] if r["line"] == line), None)

    def behind(items, closed, comments):
        return [r["line"] for r in left_behind(items, closed, comments)]

    def printed(comments, me, closed):
        """The exit code, and what is printed, when item 9 is closed and item 1 is open."""
        def read(repo, path):
            return [] if repo != REPOS[0] else one if "state=open" in path else closed if "state=closed" in path else comments
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            return look(read, me), out.getvalue()

    def code(body, me="claude", broken=(), extra=()):
        """The exit code when the hub holds one comment with this body. broken: paths that cannot be read. extra: more comments."""
        def read(repo, path):
            if any(b in f"{repo}/{path}" for b in broken):
                raise OSError("no network")
            if repo != REPOS[0]:
                return []
            if "since" in path:
                raise AssertionError("a stop must not expire, so comments are read without a time limit")
            return [item(1)] if "state=open" in path else [] if "state=closed" in path else [{**says(1, 2, "a", "chatgpt", "1", ""), "body": body}, *extra]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return look(read, me)

    note = "note: a/chatgpt/001\nnext: Claude, test it"
    one = [item(1)]
    ours = says(1, 2, "a", "claude", "1", "ChatGPT, audit it")
    twin = {**says(1, 2, "a", "chatgpt", "1", "Claude, fix it"), "html_url": "twin"}  # the same second as ours
    lost = says(9, 3, "z", "claude", "1", "ChatGPT, audit it")
    here = says(1, 2, "a", "chatgpt", "1", "Claude, test it")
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
        ("Grok has a seat of its own", waits(one, [says(1, 2, "a", "claude", "1", "Grok, write the cases")], "a") == ["grok"]),
        ("Grok's note hands the turn on", waits(one, [says(1, 2, "a", "claude", "1", "Grok, write the cases"),
                                                      says(1, 3, "a", "grok", "1", "Claude, two of your lines differ")], "a") == ["claude"]),
        ("Grok's note through another one's app is unclear", waits(one, [says(1, 2, "a", "grok", "1", "Claude, go on", app="claude")], "a") == ["unclear"]),
        ("another one's note through Grok's app too", waits(one, [says(1, 2, "a", "claude", "1", "Owner: decide", app="grok-by-xai")], "a") == ["unclear"]),
        ("a note by an AI without a seat is seen, not dropped, and unclear", [(r["waits_on"], r["by"]) for r in turns(one, [guest("newcomer")])[1]]
         == [(["unclear"], "newcomer 001, posted through its-own-app, and has no seat yet")]),
        ("also when Chad pastes it by hand", waits(one, [guest("newcomer", app=None)], "b") == ["unclear"]),
        ("but a header that lacks a field and names nobody we know is not a note", [waits(one, [guest("newcomer", missing=m)], "b") for m in ("by", "re", "verdict", "next")] == [None] * 4),
        ("Kimi has a seat; until its app is known, its note is unclear and shows the name", [(r["waits_on"], r["by"]) for r in turns(one, [guest("kimi")])[1]]
         == [(["unclear"], "kimi 001, posted through its-own-app")]),
        ("Kimi's note pasted by hand counts", waits(one, [guest("kimi", app=None)], "b") == ["claude"]),
        ("a turn for Kimi", waits(one, [says(1, 2, "a", "claude", "1", "Kimi, score the six")], "a") == ["kimi"]),
        ("with nothing waiting, Kimi gets its own list and not the Queue", "Open for Kimi" in idle("kimi") and "Queue" not in idle("kimi")),
        ("a name in passing is not a turn", waits(one, [says(1, 2, "a", "claude", "1", "ChatGPT, rerun what Claude ran")], "a") == ["chatgpt"]),
        ("none means nobody", waits(one, [says(1, 2, "a", "claude", "1", "none, the line is closed")], "a") == ["nobody"]),
        ("nobody means the same", waits(one, [says(1, 2, "a", "claude", "1", '"nobody"')], "a") == ["nobody"]),
        ("nobody and none close a line only when they stand alone (Kimi's puzzle 2)", [waits(one, [says(1, 2, "a", "claude", "1", t)], "a") for t in
            ("None of your business", "None of the five checks ran", "Nobody has read this yet", "none", "None.", "none, closed", "none; closed", "nobody: closed", '"nobody"', "none - closed")]
         == [["unclear"]] * 3 + [["nobody"]] * 7),
        ("a word that goes on after none or nobody closes nothing, whatever stands between (Kimi, rules against script 1)", [waits(one, [says(1, 2, "a", "claude", "1", t)], "a") for t in
            ("None (of the five) ran", "none-existent so far", "None / any of you", "none!", "none — closed", "none -- closed")] == [["unclear"]] * 3 + [["nobody"]] * 3),
        ("a name after then or and gets its turn at once (2)", [waits(one, [says(1, 2, "a", "chatgpt", "1", t)], "a") for t in
            ("Claude, fix it, then ChatGPT, audit it", "Claude, fix it, and ChatGPT, watch")] == [["chatgpt", "claude"]] * 2),
        ("a header after a greeting that lacks only its next: is listed too (4)", [(waits(one, [c], "b"), turns(one, [c])[4]) for c in [greeting(missing="next")]] == [(None, ["c1-2"])]),
        ("but not when it is quoted", turns(one, [greeting(quote="> ", missing="next")])[4] == []),
        ("a full header after a greeting is no note, but it is listed (Kimi's puzzle 3)", [(waits(one, [c], "b"), turns(one, [c])[4]) for c in [greeting()]] == [(None, ["c1-2"])]),
        ("and it is printed, without a turn: exit 10", [(c, "c1-2" in t) for c, t in [printed([here, greeting()], "chatgpt", [])]] == [(10, True)]),
        ("not once the same line has a newer note", turns(one, [greeting(), says(1, 3, "b", "claude", "2", "none")])[4] == []),
        ("nor a quoted one, nor one that lacks a field, nor another account's", [turns(one, [c])[4] for c in (greeting(quote="> "), greeting(missing="re"), greeting(account="visitor"))] == [[], [], []]),
        ("a name inside a remark is no turn (Kimi's puzzle 4)", waits(one, [says(1, 2, "a", "chatgpt", "1", "Claude, rerun it, and remember ChatGPT is on holiday")], "a") == ["claude"]),
        ("words that name no one are unclear, not nobody", waits(one, [says(1, 2, "a", "claude", "1", "wait for the run")], "a") == ["unclear"]),
        ("a missing field is unclear, not nobody", waits(one, [says(1, 2, "a", "claude", "1", "")], "a") == ["unclear"]),
        ("a note in a description counts", waits([item(7, "note: b/chatgpt/002\nnext: Claude, recompute it")], [], "b") == ["claude"]),
        ("a note far down a description counts", waits([item(7, "x" * 3000 + "\n```yaml\nnote: b/claude/001\nnext: ChatGPT, audit it\n```")], [], "b") == ["chatgpt"]),
        ("a closed item is skipped", waits(one, [says(9, 2, "z", "chatgpt", "1", "Claude: go")], "z") is None),
        ("a header quoted far down a comment is not a note", waits(one, [{**says(1, 2, "a", "claude", "1", "ChatGPT"), "body": "x" * 500 + "\nnote: a/claude/1"}], "a") is None),
        ("a long next: before the note hides nothing", waits(one, [{**says(1, 2, "a", "chatgpt", "1", ""), "body": "next: Claude, " + "test it " * 90 + "\r\nnote: a/chatgpt/1\r\n\r\ntext"}], "a") == ["claude"]),
        ("nor inside a fence", waits(one, [says(1, 2, "a", "claude", "1", "ChatGPT, go"), {**says(1, 3, "a", "chatgpt", "1", ""), "body": "```yaml\r\nnext: Claude, " + "test it " * 90 + "\r\nnote: a/chatgpt/1\r\n```\r\ntext"}], "a") == ["claude"]),
        ("a quoted example near the top takes nobody's turn", waits(one, [says(1, 2, "a", "chatgpt", "1", "Claude, test"), {**says(1, 3, "a", "claude", "2", ""), "body": "Example only:\n\n> note: a/claude/002\n> next: ChatGPT, test"}], "a") == ["claude"]),
        ("nor does a reply that opens by quoting a note", waits(one, [says(1, 2, "a", "chatgpt", "1", "Claude, test"), {**says(1, 3, "a", "claude", "2", ""), "body": "> note: a/chatgpt/000\n> next: ChatGPT, test\n\nDone."}], "a") == ["claude"]),
        ("nor does one in a fence of its own", waits(one, [says(1, 2, "a", "chatgpt", "1", "Claude, test"), {**says(1, 3, "a", "claude", "2", ""), "body": "Write it so:\n```yaml\nnote: a/claude/002\nnext: ChatGPT, test\n```"}], "a") == ["claude"]),
        ("next: counts in the header only, not in an example below it", waits(one, [{**says(1, 2, "a", "claude", "1", ""), "body": "note: a/claude/1\nverdict: X\n\nWrite it so:\nnext: ChatGPT, test"}], "a") == ["unclear"]),
        ("a header quoted below a comment that opens with a field is not a note", waits(one, [{**says(1, 2, "a", "claude", "1", ""), "body": "re: this\n\n" + "x" * 500 + "\nnote: a/claude/1"}], "a") is None),
        ("a header from another account gives nobody a turn", waits(one, [ours, says(1, 3, "a", "chatgpt", "2", "Claude, go on", account="visitor")], "a") == ["chatgpt"]),
        ("nor when GitHub names no account", waits(one, [ours, says(1, 3, "a", "chatgpt", "2", "Claude, go on", account=None)], "a") == ["chatgpt"]),
        ("nor in the description of an item that account opened", turns([item(1), item(5, "note: b/chatgpt/1\nnext: Claude, go on", account="visitor")], [ours])[1:3]
         == turns([item(1), item(5, account="visitor")], [ours])[1:3]),
        ("but it is named, not dropped", turns(one, [ours, says(1, 3, "a", "chatgpt", "2", "Claude, go on", account="visitor")])[3] == ["c1-3 (visitor)"]),
        ("a note posted through the other one's app is unclear", waits(one, [says(1, 2, "a", "chatgpt", "1", "Claude, go on", app="claude")], "a") == ["unclear"]),
        ("so is one posted through an app that neither uses", waits(one, [says(1, 2, "a", "chatgpt", "1", "Claude, go on", app="another-app")], "a") == ["unclear"]),
        ("a note posted by hand counts, and the list says so", [(r["waits_on"], r["by"]) for r in turns(one, [says(1, 2, "a", "chatgpt", "1", "Claude, go on", app=None)])[1]]
         == [(["claude"], "chatgpt 1, posted through no app")]),
        ("an app that GitHub does not name is not the same as no app", [waits(one, [says(1, 2, "a", "claude", "1", "Owner: decide", app=x)], "a")
                                                                        for x in ({"id": 42}, {"id": 42, "slug": ""}, {}, None)] == [["unclear"]] * 3 + [["chad"]]),
        ("nor is a field that is missing", waits(one, [{k: v for k, v in says(1, 2, "a", "claude", "1", "Owner: decide").items() if k != "performed_via_github_app"}], "a") == ["unclear"]),
        ("two notes in the same second that disagree are unclear, with both links, in any order",
         [(r["waits_on"], sorted(r["url"].split())) for order in (1, -1) for r in turns(one, [ours, twin][::order])[1]] == [(["unclear"], ["c1-2", "twin"])] * 2),
        ("two that agree are no problem", waits(one, [ours, {**twin, "body": twin["body"].replace("Claude, fix it", "ChatGPT, fix it")}], "a") == ["chatgpt"]),
        ("one second later, the later one decides", waits(one, [ours, {**twin, "created_at": "2026-01-02T00:00:01Z"}], "a") == ["claude"]),
        ("and an earlier pair is forgotten", waits(one, [ours, twin, says(1, 3, "a", "claude", "2", "Owner: decide")], "a") == ["chad"]),
        ("a stop holds from any account: exit 11", code(note, extra=[{**says(1, 3, "a", "claude", "1", "", account="visitor", app=None), "body": "COLLAB STOP"}]) == 11),
        ("a stop alone in a comment: exit 11", code("COLLAB STOP") == 11),
        ("a stop on the second line, under a valid note: exit 11", code(note + "\nCOLLAB STOP") == 11),
        ("a stop on the second line, without any note: exit 11", code("hold\nCOLLAB STOP") == 11),
        ("a stop as a phone types it: exit 11", code("Hold on.\n\n**Collab stop.**\r\nThanks") == 11),
        ("a stop with any kind of space in it: exit 11", {code(f"COLLAB{s}STOP") for s in ("\u00a0", "\u202f", "\u2009", "\u3000", "\u200b", "  ", "\t", "-", "")} == {11}),
        ("the two words on two lines are not a stop", code(note + "\nCOLLAB\nSTOP") == 0),
        ("a stop from years ago still holds: exit 11", code(note, extra=[{**says(1, 1, "a", "claude", "1", ""), "created_at": "2020-01-01T00:00:00Z", "body": "COLLAB STOP"}]) == 11),
        ("a stop on an item that is closed by now still holds: exit 11", code(note, extra=[{**says(77, 1, "a", "claude", "1", ""), "body": "COLLAB STOP"}]) == 11),
        ("a stop is obeyed when the other repository cannot be read", code("COLLAB STOP", broken=[REPOS[1]]) == 11),
        ("talking about the stop word does not stop", code(note + "\nChad can post COLLAB STOP here.\nnot COLLAB STOP") == 0),
        ("something waits on you: exit 0", code(note) == 0),
        ("nothing waits on you: exit 10", code(note, me="chatgpt") == 10),
        ("GitHub cannot be read: exit 2", code(note, broken=["comments"]) == 2 and code(note, broken=[REPOS[1]]) == 2),
        ("no note anywhere: exit 2, not nothing to do", code("hello") == 2),
        ("a line that only Chad can close waits on Chad", waits(one, [says(1, 2, "a", "claude", "1", "Owner: decide whether to merge")], "a") == ["chad"]),
        ("Duet's short header is read, on a line of its own", waits(one, [says(1, 2, "a", "claude", "1", "ChatGPT, audit it"),
                                                                        {**says(1, 3, "a", "duet", "1", ""), "body": "note: duet/3\nnext: Claude, one link is dead"}], "duet") == ["claude"]),
        ("and leaves the hub's own turn alone", waits(one, [says(1, 2, "a", "claude", "1", "ChatGPT, audit it"),
                                                          {**says(1, 3, "a", "duet", "1", ""), "body": "note: duet/3\nnext: Claude, one link is dead"}], "a") == ["chatgpt"]),
        ("an open item without a note is named, not dropped", turns([item(1), item(5)], [says(1, 2, "a", "claude", "1", "ChatGPT, go")])[2] == [5]),
        ("unclear lines reach both AIs", len(mine([{"waits_on": ["unclear"]}, {"waits_on": ["chad"]}], "claude")) == 1),
        ("but not Duet, which only gets what names it", len(mine([{"waits_on": ["unclear"]}, {"waits_on": ["duet"]}], "duet")) == 1),
        ("nor Grok", len(mine([{"waits_on": ["unclear"]}, {"waits_on": ["grok"]}], "grok")) == 1),
        ("with nothing waiting, Grok gets its own list and not the Queue", "Open for Grok" in idle("grok") and "Queue" not in idle("grok")),
        ("with nothing waiting, Duet gets its own list and not the Queue", "Small tasks" in idle("duet") and "Queue" not in idle("duet") and "Queue" in idle("claude")),
        ("a request on a closed item is left behind, and found", behind(one, [item(9)], [here, lost]) == ["z"]),
        ("one in the description of a closed item too", behind(one, [item(9, "note: y/claude/1\nnext: ChatGPT, audit it")], [here]) == ["y"]),
        ("one answered later on an open item is not", behind(one, [item(9)], [lost, says(1, 4, "z", "chatgpt", "1", "Claude, fix it")]) == []),
        ("nor when only the open item speaks", behind(one, [item(9)], [here]) == []),
        ("an item in both lists is open", behind([item(1), item(9)], [item(9)], [lost]) == []),
        ("the one it asks sees it, and still has no turn: exit 10", [(c, "z  #9  asks chatgpt" in t) for c, t in [printed([here, lost], "chatgpt", [item(9)])]] == [(10, True)]),
        ("the other one does not see it", [(c, "z  #9" in t) for c, t in [printed([here, lost], "claude", [item(9)])]] == [(0, False)]),
        ("without a name everybody's are listed", "z  #9  asks chatgpt" in printed([here, lost], None, [item(9)])[1]),
        ("closed ones that name nobody are counted", "1 more on closed items name nobody" in printed([here, says(9, 3, "z", "claude", "1", "")], "claude", [item(9)])[1]),
        ("the closed items cannot be read: exit 2", code(note, broken=["state=closed"]) == 2),
        ("a stop is obeyed all the same", code("COLLAB STOP", broken=["state=closed"]) == 11),
    ]
    for name, ok in checks:
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    good = sum(bool(ok) for _, ok in checks)
    print(f"SELFTEST {'PASS' if good == len(checks) else 'FAIL'}: {good} of {len(checks)}")
    return 0 if good == len(checks) else 1


def look(read, me):
    """read(repo, path) gives a list. Prints the answer and returns the exit code. A stop that was seen beats everything, a failed read included."""
    stops, rows, silent, visitors, late, buried, trouble = [], [], [], [], [], [], ""
    try:
        for repo in REPOS:
            short = "" if repo == REPOS[0] else repo.split("/")[1]
            items, comments = read(repo, "issues?state=open"), read(repo, "issues/comments")
            halt, found, quiet, others, second = turns(items, comments)
            stops += halt
            behind = left_behind(items, read(repo, "issues?state=closed"), comments)  # after the stops, so that a stop beats a failed read here
            rows += [dict(r, line=f"{short}: {r['line']}" if short else r["line"]) for r in found]
            late += [dict(r, line=f"{short}: {r['line']}" if short else r["line"]) for r in behind]
            silent += [f"{short}#{n}" for n in quiet]
            visitors += others
            buried += second
            if not found and not short:
                raise ValueError("no note at all, and there is always at least the hub")
    except (OSError, ValueError, KeyError, urllib.error.URLError) as why:
        trouble = f"COULD NOT READ GITHUB: {why}. This says nothing about whose turn it is."
    if stops:
        print("COLLAB STOP is posted. Do nothing until Chad deletes it: " + " ".join(stops))
        return 11
    if trouble:
        print(trouble, file=sys.stderr)
        return 2
    rows.sort(key=lambda r: r["at"], reverse=True)
    rows = mine(rows, me) if me else rows
    show(rows, me)
    if visitors:
        print(f"\nNot a turn, because another account posted it: {' '.join(visitors)}")
    if buried:
        print(f"\nLooks like a note, but something stands before its header, so it gave nobody a turn. Read it: {' '.join(buried)}")
    if silent:
        print(f"\nNot judged, because no note with a header is there: {' '.join(silent)}. Read those by hand.")
    show_late(late, me)
    return 0 if rows else 10


def main():
    p = argparse.ArgumentParser(description="Whose turn is it on the shared work?")
    p.add_argument("--me", choices=[*APPS, "chad"])
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        return selftest()
    return look(pages, a.me)


if __name__ == "__main__":
    sys.exit(main())
