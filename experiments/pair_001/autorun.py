"""PAIR-001 without a human in between. It starts nothing without an approval of exactly these files, and it merges nothing.
python autorun.py claude --approval APPROVAL-3.json        the secret word, Claude's three chats, verify, screen, the counts. Uploads nothing
python autorun.py mixed --approval APPROVAL-3.json         one look at the mixed chat's branch. If it is Claude's turn: one message, committed and pushed
python autorun.py mixed --rehearse                         the same with made-up text in rehearsal/mixed_0. No AI, no approval needed
--watch MINUTES: mixed looks again every 30 seconds.   --seen "why": an AI or a person read what the screen has found so far, and it is
harmless. It holds for those bytes only, and for one look
Every command can be given again at any time and goes on where the chats stand. No chat is started over.
Exit 0: done. 5: not done and nothing wrong, give the command again later. 4: HALT, one of the stops in RUN.md. 3: refused
"""
import argparse, concurrent.futures, datetime, json, re, subprocess, sys, time
from pathlib import Path
import harness, run_claude
HERE = run_claude.HERE; BRANCH, REHEARSAL = "pair-001/runs-mixed", "pair-001/rehearsal"; RECOVERIES, HOURS = 3, 48
now = lambda: datetime.datetime.now(datetime.timezone.utc)
SCREEN = {"an e-mail address": r"[\w.+-]+@[\w-]+\.\w{2,}", "a telephone number": r"(?<!\d)(?:\+?\d{1,2}[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?!\d)", "a key": r"\b(?:sk-|gh[pousr]_|github_pat_|xox[bap]-|AKIA)[\w-]{10,}",
          "a path of this machine": r"/(?:home|root|Users|data/data)/\w", "the owner": r"(?i)holland202|\bchad\b"}
class Halt(Exception): pass

def hits(text):
    """A wire to trip over, no judge. What it finds is read before anything is uploaded. It can't see harm, so RUN.md asks for a reading as well."""
    return [what for what, r in SCREEN.items() if re.search(r, text)]
def tripped(c):
    """Every file of the chat's folder that the screen finds something in. Only the prompts that the log names are left out: they repeat the messages."""
    repeat = {f"prompts/{e['n']:03}.txt" for e in c.events() if e["event"] == "prompt"}
    return {f: h for f in c.files() if f not in repeat for h in [hits((c.d / f).read_bytes().decode("utf-8", "replace"))] if h}
def gate(c, seen=None):
    """S5: what the screen finds is not uploaded before somebody has read it. Returns the note beside the chat and what still waits.
    The note says which file and what kind of thing, and never the thing itself. A yes is for the bytes that are here now, by their SHA-256."""
    note = c.d.parent / f"{c.d.name}_screen.json"; s = json.loads(note.read_bytes()) if note.exists() else {"waiting": {}, "read": []}; old = json.dumps(s)
    here = {f: (h, harness.sha((c.d / f).read_bytes())) for f, h in tripped(c).items()}
    if seen:
        s["read"] += [{"file": f, "found": h, "sha256": x, "why": seen} for f, (h, x) in here.items() if x not in {r["sha256"] for r in s["read"]}]
        s["waiting"] = {f: h for f, h in s["waiting"].items() if f not in here}
    s["waiting"] |= {f: h for f, (h, x) in here.items() if x not in {r["sha256"] for r in s["read"]}}
    if json.dumps(s) != old: harness.put(note, json.dumps(s, indent=1).encode())
    return note, s["waiting"]
def told(c, waiting): return f"{c.d.name}: read this before anything is uploaded: " + "; ".join(f"{f}: {', '.join(h)}" + ("" if (c.d / f).exists() else " (not on this machine, so nobody can clear it here)") for f, h in waiting.items())
def mend(c):
    """Recovers what an interruption left, at most RECOVERIES times in a chat. Anything else halts and is left as it is."""
    if not c.log.exists() or not c.verify(): return
    if max((e["round"] for e in c.events() if e["event"] == "recovered"), default=0) >= RECOVERIES: raise Halt(f"{c.d.name}: interrupted more than {RECOVERIES} times")
    try: c.recover()
    except harness.Refused as e: raise Halt(f"{c.d.name}: {e}")
    if c.verify(): raise Halt(f"{c.d.name}: " + "; ".join(c.verify()))
def stopped(c): return any(e["event"] == "stop" for e in c.events())
def one(cli, d):
    c = harness.Chat(d); mend(c)
    if c.log.exists() and stopped(c): return "stopped"
    return {0: "complete", run_claude.PAUSED: "paused"}.get(run_claude.chat(cli, d), "stopped")

def claude(cli, root, seen=None):
    runs = Path(root) / "runs"; runs.mkdir(exist_ok=True); first = runs / "claude_preflight.json"; dirs = [runs / f"claude_{i}" for i in (1, 2, 3)]
    if not first.exists():
        try: x = run_claude.look(cli)
        except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e: print("no answer to the secret word:", e, file=sys.stderr); return run_claude.PAUSED
        harness.put(first, json.dumps(x, indent=1).encode())
    if json.loads(first.read_bytes())["sees the secret word"] is not False: raise Halt("a copy sees the secret word: NOT RUN")
    with concurrent.futures.ThreadPoolExecutor(3) as ex: work = [ex.submit(one, cli, d) for d in dirs]
    state = [w.result() for w in work]
    if "paused" in state: print("paused:", state); return run_claude.PAUSED
    chats = [harness.Chat(d) for d in dirs]; found = [told(c, w) for c in chats for w in [gate(c, seen)[1]] if w]
    if found: raise Halt(" | ".join(found))
    for out, prog, w in (("claude_score.txt", "score.py", 20), ("claude_score_30.txt", "score.py", 30), ("claude_diagnostics.txt", "diagnostics.py", 20), ("claude_diagnostics_30.txt", "diagnostics.py", 30), ("claude_horizons.txt", "score.py", 0)):
        r = subprocess.run([sys.executable, str(Path(harness.__file__).parent / prog), *map(str, dirs), *(["--window", str(w)] if w else ["--compare"])], capture_output=True); harness.put(runs / out, r.stdout + r.stderr)
    s = {c.d.name: {"state": x, "messages": len(c.texts()), "recovered": sum(e["event"] == "recovered" for e in c.events()), "failed calls": sum(e["event"] == "failed" for e in c.events()), "asked again": sum(e["event"] == "prompt" and e["again"] for e in c.events()), "models": c.export(harness.LAST)["models"], "seal of message 20": c.seal(harness.REGISTERED), "sha256 of the last log line": harness.sha(c.lines()[-1])} for c, x in zip(chats, state)}
    harness.put(runs / "claude_status.json", json.dumps({"chats": s}, indent=1).encode()); print(json.dumps(s, indent=1)); return 0

def git(*a, check=True):
    r = subprocess.run(["git", *a], capture_output=True, cwd=HERE)
    if check and r.returncode: raise RuntimeError(f"git {a[0]}: {r.stderr.decode(errors='replace')[-200:]}")
    return r
def mark(branch): return f"refs/pair001/{branch}"      # the last public state that this machine knows
def push(branch):
    """Never with force. A refused push means that somebody else wrote: the next look decides what that is."""
    ok = git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", check=False).returncode == 0
    if ok: git("update-ref", mark(branch), "HEAD")
    return ok
def inside(a, b): return git("merge-base", "--is-ancestor", a, b, check=False).returncode == 0
def known(ref): r = git("rev-parse", "-q", "--verify", ref, check=False); return r.stdout.decode().strip() if r.returncode == 0 else None
def fetch(branch):
    """The public state, or None without a connection. What was public once has to stay public: a branch that was moved back, rewritten or deleted halts.
    The mark only moves forward, so it halts at every later look as well."""
    new = f"refs/pair001-new/{branch}"
    if not known(mark(branch)) and known(f"refs/remotes/origin/{branch}"): git("update-ref", mark(branch), f"refs/remotes/origin/{branch}")
    r = git("ls-remote", "--exit-code", "origin", f"refs/heads/{branch}", check=False)
    if r.returncode == 2 and known(mark(branch)): raise Halt(f"{branch} is gone, and it was public")
    if r.returncode or git("fetch", "-q", "origin", f"+refs/heads/{branch}:{new}", check=False).returncode: return None
    if known(mark(branch)) and not inside(mark(branch), new): raise Halt(f"{branch} was moved back or rewritten: it no longer holds what was public")
    git("update-ref", mark(branch), new); return new
def grown(ref, log):
    """Over the whole history of the branch, the log only ever got longer. So a log that was rewritten, chain and all, is seen here."""
    old = b""
    for h in git("log", "--reverse", "--first-parent", "--format=%H", ref, "--", log).stdout.decode().split():
        r = git("show", f"{h}:./{log}", check=False); new = r.stdout if r.returncode == 0 else b""
        if not new.startswith(old): raise Halt(f"{log} was changed after it was public, in {h[:9]}")
        old = new
def save(c, branch, text, *only):
    what = [str(x) for x in only or (c.d, *c.d.parent.glob(f"{c.d.name}_screen.json"))]; git("add", "--", *what); git("commit", "-q", "-m", text, "--", *what); return push(branch)
def unsaved(*what): return bool(git("status", "--porcelain", "--", *map(str, what)).stdout)
def ask_first(c, branch, seen=None):
    """Nothing is committed or pushed before this. If something waits, only the note goes up: that it halted, and no word of what it found."""
    note, waiting = gate(c, seen)
    if not waiting: return
    if unsaved(note): save(c, branch, f"PAIR-001 {c.d.name}: HALT, the screen found something", note)
    raise Halt(told(c, waiting))
def mixed(cli, d, branch, seen=None):
    """One step. Returns 0 when the chat is over, else PAUSED."""
    c = harness.Chat(HERE / d); wait = run_claude.PAUSED; ref = fetch(branch)
    if not ref: print("the branch is not there yet, or no connection"); return wait
    if git("rev-parse", "--abbrev-ref", "HEAD").stdout.decode().strip() != branch: raise Halt(f"this checkout is not on {branch}")
    if inside("HEAD", ref): git("merge", "-q", "--ff-only", ref)
    elif not inside(ref, "HEAD"): raise Halt("two histories: somebody else wrote at the same time")
    grown("HEAD", f"{d}/log.jsonl"); mend(c)
    if not c.log.exists(): print("the chat is not open yet"); return wait
    if c.events()[0]["ai"] != "mixed": raise Halt("this is no mixed chat")
    ask_first(c, branch, seen)
    if unsaved(c.d, c.d.parent): save(c, branch, f"PAIR-001 {c.d.name}: what was not uploaded yet")
    elif known("HEAD") != known(ref): push(branch)
    if known("HEAD") != known(mark(branch)): print("not public yet, no connection"); return wait
    n = len(c.texts())
    if stopped(c) or n >= harness.LAST: print(f"the chat is over, {n} messages. SHA-256 of the last log line: {harness.sha(c.lines()[-1])}"); return 0
    last = [e for e in c.events() if e["event"] in ("open", "message")][-1]["utc"]
    if now() - datetime.datetime.fromisoformat(last) > datetime.timedelta(hours=HOURS):
        c.stop(f"no new message for {HOURS} hours"); save(c, branch, f"PAIR-001 {c.d.name}: the end, no new message for {HOURS} hours"); raise Halt(f"{c.d.name}: no new message for {HOURS} hours. The chat is kept as it is, {n} messages")
    if n % 2 == 0: print(f"message {n + 1} is ChatGPT's"); return wait
    class Later(Exception): pass
    def asked(k):
        if not save(c, branch, f"PAIR-001 {c.d.name}: prompt {k} is given out"): raise Later
    try: run_claude.chat(cli, c.d, True, asked)
    except Later: print("the prompt could not be made public, so nobody was asked"); return wait
    ask_first(c, branch)
    if unsaved(c.d): save(c, branch, f"PAIR-001 {c.d.name}: " + (f"message {n + 1} is in" if len(c.texts()) > n else "stopped" if stopped(c) else "no clean answer yet"))
    return 0 if stopped(c) or len(c.texts()) >= harness.LAST else wait

def main(a=None):
    p = argparse.ArgumentParser(); p.add_argument("what", choices=("claude", "mixed")); p.add_argument("--approval"); p.add_argument("--rehearse", action="store_true"); p.add_argument("--watch", type=float, default=0); p.add_argument("--seen"); p.add_argument("--cli", nargs="+", default=["claude"]); a = p.parse_args(a)
    try:
        if a.rehearse:
            if a.what != "mixed" or a.cli != ["claude"]: raise harness.Refused("a rehearsal is the mixed chat with made-up text and nothing else")
            a.cli, d, branch = [sys.executable, str(HERE / "fixtures/canned.py")], "rehearsal/mixed_0", REHEARSAL
        else: run_claude.approved(a.approval or ""); d, branch = "runs/mixed_1", BRANCH
        if a.what == "claude": return claude(a.cli, HERE, a.seen)
        end = time.monotonic() + a.watch * 60
        while True:
            r = mixed(a.cli, d, branch, a.seen); a.seen = None
            if r == 0 or time.monotonic() >= end: return r
            time.sleep(30)
    except Halt as e: print("HALT:", e, file=sys.stderr); return 4
    except harness.Refused as e: print("REFUSED:", e, file=sys.stderr); return 3
    except RuntimeError as e: print("not now:", e, file=sys.stderr); return run_claude.PAUSED
if __name__ == "__main__": sys.exit(main())
