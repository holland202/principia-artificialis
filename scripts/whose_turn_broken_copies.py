#!/usr/bin/env python3
"""Does the self-test of whose_turn.py notice a defect? Each one below is put back in a temporary copy, and the self-test must then fail.

  python scripts/whose_turn_broken_copies.py        exit 0: every broken copy is caught and the unchanged copy passes | 1: not

Copies 1, 4b and 4d are defects ChatGPT found on #248, 9d to 9f stand for the ones it found on #251, 12 and 13 for the ones on #254.
14 to 14h belong to the requests on closed items. 15 and 15b belong to the words that close a line. 16 to 16f belong to Grok's seat, 17 to 17e to any other AI's. 18 to 18f come from puzzles 2 and 3 by Kimi (Moonshot AI, K3), 19 to 19f from its comparison of page and script. Written by Claude (Anthropic, Opus 5.6), who also wrote the script: SELF-TESTED.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

src = Path(__file__).with_name("whose_turn.py").read_text(encoding="utf-8")
BREAKS = [
    ("0 control: unchanged, must pass", "", ""),
    ("1 looks for the stop on the first line only", 'STOP.search(p.get("body") or "")', 'STOP.match(p.get("body") or "")'),
    ("2 wants the stop in capitals", 'STOP = re.compile(r"^[\\W_]*collab(?:[^\\w\\r\\n]|_)*stop[\\W_]*$", re.I | re.M)', 'STOP = re.compile(r"^[\\W_]*COLLAB(?:[^\\w\\r\\n]|_)*STOP[\\W_]*$", re.M)'),
    ("3 a failed read beats a stop", '    if stops:\n        print("COLLAB STOP is posted', '    if trouble:\n        return 2\n    if stops:\n        print("COLLAB STOP is posted'),
    ("4 any mention of the words stops", 'STOP = re.compile(r"^[\\W_]*collab(?:[^\\w\\r\\n]|_)*stop[\\W_]*$"', 'STOP = re.compile(r"collab(?:[^\\w\\r\\n]|_)*stop"'),
    ("4b knows only the plain space and the tab", "collab(?:[^\\w\\r\\n]|_)*stop", "collab[ \\t]+stop"),
    ("4c a stop expires with the item it stands on", "for p in items + comments if", "for p in items + [c for c in comments if int(c['issue_url'].rsplit('/', 1)[1]) in open_items] if"),
    ("4d a stop expires after a while", 'read(repo, "issues/comments")', 'read(repo, "issues/comments?since=2026-10-24T00:00:00Z")'),
    ("5 a failed read is nothing to do", "        print(trouble, file=sys.stderr)\n        return 2", "        return 10"),
    ("6 no notes at all is nothing to do", 'raise ValueError("no note at all, and there is always at least the hub")', "return 10"),
    ("7 does not read Duet's short header", "([a-z][\\w\\-]*)|(duet))/", "([a-z][\\w\\-]*)|(never))/"),
    ("8 Duet's note takes over the hub's turn", '(m.group(1) or "duet").lower()', '(m.group(1) or "a").lower()'),
    ("9 drops open items without a note", "sorted(set(open_items) - noted)", "[]"),
    ("9b reads 400 characters of a comment and no more", "header(body, anywhere=description)", "header(body if description else body[:400], anywhere=description)"),
    ("9c takes a header from anywhere in a comment", "header(body, anywhere=description)", "header(body, anywhere=True)"),
    ("9d does not know a code fence", 'FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")', 'FENCE = re.compile(r"(never)")'),
    ("9e takes quoted lines for fields", 'FIELD = re.compile(r"\\s*(note', 'FIELD = re.compile(r"[\\s>]*(note'),
    ("9f takes a header from any piece that has a note in it", "if found and found[0] and m and (", "if m and ("),
    ("10 the oldest note decides", "in sorted(posts):", "in sorted(posts, reverse=True):"),
    ("11 takes a header from any account", "if fields and account != OWNER:", "if False:"),
    ("11b takes one when GitHub names no account", "if fields and account != OWNER:", 'if fields and account not in ("", OWNER):'),
    ("11c checks the account of comments only", 'i["html_url"], True, *source(i))', 'i["html_url"], True, OWNER, source(i)[1])'),
    ("11d drops the header of another account without a word", "visitors.append(f\"{url} ({account or 'no account'})\")", "pass"),
    ("11e believes the name in the note, whatever the app", "if author not in APPS or app and app != APPS[author]:", "if author not in APPS:"),
    ("11f refuses a note posted by hand", "if author not in APPS or app and app != APPS[author]:", "if author not in APPS or app != APPS[author]:"),
    ("11g does not say that a note was posted by hand", '"" if app == APPS.get(author) else', '"" if app in ("", APPS.get(author)) else'),
    ("11h expects Duet to have an app of its own", '"duet": "claude", "chatgpt": "chatgpt-codex-connector", "grok": "grok-by-xai", "kimi"', '"duet": "duet", "chatgpt": "chatgpt-codex-connector", "grok": "grok-by-xai", "kimi"'),
    ("11i obeys a stop from the owner's account only", 'if STOP.search(p.get("body") or "")', 'if source(p)[0] == OWNER and STOP.search(p.get("body") or "")'),
    ("12 takes an app without a name for no app", 'app.get("slug") or "an app without a name"', 'app.get("slug", "")'),
    ("12b takes a missing field for no app", 'post.get("performed_via_github_app", {})', 'post.get("performed_via_github_app")'),
    ("13 lets the wording decide between two notes in the same second", 'if any(n["waits_on"] != row["waits_on"] for n in notes):', "if False:"),
    ("13b links to one of the two only", 'url=" ".join(n["url"] for n in notes)', 'url=notes[-1]["url"]'),
    ("13c calls every such pair unclear", 'if any(n["waits_on"] != row["waits_on"] for n in notes):', "if len(notes) > 1:"),
    ("13d keeps a pair after a later note", 'if n["at"] == at] + [note]', "] + [note]"),
    ("14 forgets the closed items", 'late += [dict(r', 'late += [] and [dict(r'),
    ("14b lists a request that was answered on an open item", "turns(items + closed, comments)[1]", "turns(closed, comments)[1]"),
    ("14c calls a request on a closed item a turn", "return 0 if rows else 10", "return 0 if rows or late else 10"),
    ("14d shows everybody's to everybody", "(me in r[\"waits_on\"] if me else", "(True if me else"),
    ("14e does not count the unclear ones", 'if unclear and me not in OWN_LIST:', "if False:"),
    ("14f lists the open items there too", 'comments)[1] if r["number"] not in still_open]', "comments)[1]]"),
    ("14g reads the closed items before it looks for a stop", '            items, comments = read(repo, "issues?state=open")', '            read(repo, "issues?state=closed")\n            items, comments = read(repo, "issues?state=open")'),
    ("14h does not read descriptions of closed items", "turns(items + closed, comments)[1]", 'turns(items + [dict(i, body="") for i in closed], comments)[1]'),
    ("15 does not know the word nobody", "(?:none|nobody)", "none"),
    ("15b takes any words without a name for a closed line", 'not re.match(r"\\W*(?:none|nobody)\\s*(?:$|[.,:;!?\\"\'`*)\\]\\u2026\\u2013\\u2014]|-(?!\\w))", text, re.I)', 'not text.strip()'),
    ("16 has no seat for Grok", '"grok": "grok-by-xai", "kimi"', '"kimi"'),
    ("16b never gives Grok the turn", 'NAMES = "|".join(APPS)', 'NAMES = "|".join(n for n in APPS if n != "grok")'),
    ("16c believes a note by Grok through any app", "if author not in APPS or app and app != APPS[author]:", 'if author not in APPS or app and author != "grok" and app != APPS[author]:'),
    ("16d thinks that Grok posts through Claude's app", '"grok": "grok-by-xai", "kimi"', '"grok": "claude", "kimi"'),
    ("16e shows Grok every unclear line, and the Queue", 'if name not in ("claude", "chatgpt")]', 'if name not in ("claude", "chatgpt", "grok")]'),
    ("16f sends everybody to Grok's list", 'Open for {me.capitalize()}', 'Open for Grok'),
    ("17 drops a note by an AI without a seat", "([a-z][\\w\\-]*)|(duet))/", "(claude|chatgpt|grok|kimi|duet)|(duet))/"),
    ("17b believes a note by an AI without a seat", "if author not in APPS or app and app != APPS[author]:", "if author in APPS and app and app != APPS[author]:"),
    ("17c takes a header with fields missing for a newcomer's note", "in APPS or len(fields) == 5)", "in APPS or fields)"),
    ("17d takes an app it does not know for Kimi's", "if author not in APPS or app and app != APPS[author]:", "if author not in APPS or app and APPS[author] and app != APPS[author]:"),
    ("17e does not say that a name has no seat", '", and has no seat yet"', '""'),
    ("18 closes a line on any sentence that starts with none", '\\s*(?:$|[.,:;!?\\"\'`*)\\]\\u2026\\u2013\\u2014]|-(?!\\w))', "\\b"),
    ("18b drops a note that greets first without a word", 'late.append((second["note"], at, url))', "pass"),
    ("18c lists it although the line has a newer note", 'if all(n["at"] < at for n in', 'if True or all(n["at"] < at for n in'),
    ("18d lists one that lacks a field", '{"note", "by", "re", "verdict"} <= set(second := header(body, anywhere=True))', "(second := header(body, anywhere=True))"),
    ("18e lists one by another account", 'elif account == OWNER and {"note"', 'elif {"note"'),
    ("18f finds it and does not print it", "    if buried:\n", "    if False:\n"),
    ("19 closes a line on none before any mark, a bracket too", '\\s*(?:$|[.,:;!?\\"\'`*)\\]\\u2026\\u2013\\u2014]|-(?!\\w))', "\\s*(?:$|[^\\w\\s])"),
    ("19b takes a hyphen inside a word for a dash", "|-(?!\\w))", "|-)"),
    ("19c closes a line on none alone only", '\\s*(?:$|[.,:;!?\\"\'`*)\\]\\u2026\\u2013\\u2014]|-(?!\\w))', "\\s*$"),
    ("19d does not call a name after then", "|\\bthen\\s+", ""),
    ("19e does not call a name after and", "|\\band\\s+", ""),
    ("19f drops a greeted header without next: again", '{"note", "by", "re", "verdict"} <= set(second', '{"note", "by", "re", "verdict", "next"} <= set(second'),
]
bad = 0
for name, a, b in BREAKS:
    assert not a or src.count(a) == 1, (name, src.count(a))
    with tempfile.TemporaryDirectory() as folder:
        trial = Path(folder) / "trial.py"
        trial.write_text(src.replace(a, b) if a else src, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(trial), "--selftest"], capture_output=True, text=True)
    fails = [line.strip()[5:] for line in r.stdout.splitlines() if line.strip().startswith("FAIL")]
    ok = (r.returncode == 0) == (not a)
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {name:<58} {'passes' if r.returncode == 0 else 'caught by: ' + (fails[0] if fails else (r.stderr.strip().splitlines() or ['?'])[-1])[:80]}")
print(f"{len(BREAKS) - 1 - max(0, bad)} of {len(BREAKS) - 1} broken copies caught" if not bad else f"{bad} WRONG")
sys.exit(bool(bad))
