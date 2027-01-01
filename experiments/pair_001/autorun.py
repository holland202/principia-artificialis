"""PAIR-001 without a human in between. It starts nothing without an approval of exactly these files, and it merges nothing.
python autorun.py claude --approval APPROVAL-3.json        the secret word, Claude's three chats, verify, screen, the counts. Uploads nothing
python autorun.py mixed --approval APPROVAL-3.json         one look at the mixed chat's branch. If it is Claude's turn: one message, committed and pushed
python autorun.py mixed --rehearse                         the same with made-up text in rehearsal/mixed_0. No AI, no approval needed
--watch MINUTES: mixed looks again every 30 seconds.   --seen "why": an AI or a person read what the screen found, and it is harmless
Every command can be given again at any time and goes on where the chats stand. No chat is started over.
Exit 0: done. 5: not done and nothing wrong, give the command again later. 4: HALT, one of the stops in RUN.md. 3: refused
"""
import datetime, argparse, concurrent.futures, json, re, subprocess, sys, time
from pathlib import Path
import harness, run_claude
HERE = run_claude.HERE; BRANCH, REHEARSAL = "pair-001/runs-mixed", "pair-001/rehearsal"; RECOVERIES = 3
SCREEN = {"an e-mail address": r"[\w.+-]+@[\w-]+\.\w{2,}", "a telephone number": r"(?<!\d)(?:\+?\d{1,2}[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?!\d)", "a key": r"\b(?:sk-|gh[pousr]_|github_pat_|xox[bap]-|AKIA)[\w-]{10,}",
          "a path of this machine": r"/(?:home|root|Users|data/data)/\w", "the owner": r"(?i)holland202|\bchad\b"}
class Halt(Exception): pass

def screen(texts):
    """A wire to trip over, no judge. What it finds is read before anything is uploaded. It can't see harm, so RUN.md asks for a reading as well."""
    return [f"message {i}: {what}" for i, t in enumerate(texts, 1) for what, r in SCREEN.items() if re.search(r, t)]
def inspect_chat(c):
    bad = c.verify()
    if bad: raise Halt("cannot publish: " + "; ".join(bad))
    found = screen(c.texts())
    for item in c.events():
        path = item.get("file")
        if path and item["event"] != "message":
            found.append(f"manual review of retained evidence {path} {item['sha256']}")
    return found

def deadline(c):
    # Prompts, retries, and restarts never reset time since the last message.
    if stopped(c) or len(c.texts()) >= harness.LAST: return
    last = next(e for e in reversed(c.events()) if e["event"] in ("open", "message"))
    try: age = datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(last["utc"])
    except (TypeError, ValueError, KeyError): raise Halt("S7: invalid clock record")
    if age >= datetime.timedelta(hours=48):
        c.stop("S7: 48 hours without the next message")
        raise Halt("S7: 48 hours without the next message")

def mend(c):
    """Recovers what an interruption left, at most RECOVERIES times in a chat. Anything else halts and is left as it is."""
    if not c.log.exists() or not c.verify(): return
    if c.unsafe(): raise Halt("nonregular chat path")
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
    chats = [harness.Chat(d) for d in dirs]; found = [f"{c.d.name} {x}" for c in chats for x in inspect_chat(c)]
    if found and not seen: raise Halt("read this before an upload: " + "; ".join(found))
    for out, prog, w in (("claude_score.txt", "score.py", 20), ("claude_score_30.txt", "score.py", 30), ("claude_diagnostics.txt", "diagnostics.py", 20), ("claude_diagnostics_30.txt", "diagnostics.py", 30), ("claude_horizons.txt", "score.py", 0)):
        r = subprocess.run([sys.executable, str(Path(harness.__file__).parent / prog), *map(str, dirs), *(["--window", str(w)] if w else ["--compare"])], capture_output=True); harness.put(runs / out, r.stdout + r.stderr)
    s = {c.d.name: {"state": x, "messages": len(c.texts()), "recovered": sum(e["event"] == "recovered" for e in c.events()), "asked again": sum(e["event"] == "prompt" and e["again"] for e in c.events()), "models": c.export(harness.LAST)["models"], "seal of message 20": c.seal(harness.REGISTERED), "sha256 of the last log line": harness.sha(c.lines()[-1])} for c, x in zip(chats, state)}
    harness.put(runs / "claude_status.json", json.dumps({"chats": s, "screen": found, "seen": seen}, indent=1).encode()); print(json.dumps(s, indent=1)); return 0

def git(*a, check=True):
    r = subprocess.run(["git", *a], capture_output=True, cwd=HERE)
    if check and r.returncode: raise RuntimeError(f"git {a[0]}: {r.stderr.decode(errors='replace')[-200:]}")
    return r
def pin(branch, new):
    name = "refs/pair001/observed/" + branch
    old = git("rev-parse", "--verify", name, check=False).stdout.decode().strip()
    if old and git("merge-base", "--is-ancestor", old, new, check=False).returncode:
        raise Halt("S6: two histories or rollback from previous observation")
    git("update-ref", name, new, old or "0"*40)

def push(branch):
    """Never with force. A refused push means that somebody else wrote: the next look decides what that is."""
    target = "refs/heads/" + branch
    obs = git("rev-parse", "refs/pair001/observed/" + branch).stdout.decode().strip()
    now = git("ls-remote", "--heads", "origin", target, check=False)
    if now.returncode: return False
    if not now.stdout or now.stdout.decode().split()[0] != obs: raise Halt("S6: remote changed before push")
    if git("merge-base", "--is-ancestor", obs, "HEAD", check=False).returncode:
        raise Halt("S6: not a fast forward")
    if git("push", "-q", "origin", f"HEAD:{target}", check=False).returncode: return False
    pin(branch, git("rev-parse", "HEAD").stdout.decode().strip())
    return True
def grown(ref, log):
    """Over the whole history of the branch, the log only ever got longer. So a log that was rewritten, chain and all, is seen here."""
    old = b""
    for h in git("log", "--reverse", "--first-parent", "--format=%H", ref, "--", log).stdout.decode().split():
        r = git("show", f"{h}:./{log}", check=False); new = r.stdout if r.returncode == 0 else b""
        if not new.startswith(old): raise Halt(f"{log} was changed after it was public, in {h[:9]}")
        old = new
def save(c, branch, text):
    git("add", "--", str(c.d)); git("commit", "-q", "-m", text, "--", str(c.d)); return push(branch)
def mixed(cli, d, branch, seen=None):
    """One step. Returns 0 when the chat is over, else PAUSED."""
    c = harness.Chat(HERE / d); wait = run_claude.PAUSED; ref = f"refs/remotes/origin/{branch}"
    previous = git("rev-parse", "--verify", ref, check=False).stdout.decode().strip()
    if previous: pin(branch, previous)
    if git("fetch", "-q", "origin", f"+refs/heads/{branch}:{ref}", check=False).returncode: print("the branch is not there yet, or no connection"); return wait
    if git("rev-parse", "--abbrev-ref", "HEAD").stdout.decode().strip() != branch: raise Halt(f"this checkout is not on {branch}")
    pin(branch, git("rev-parse", ref).stdout.decode().strip())
    if git("merge-base", "--is-ancestor", "HEAD", ref, check=False).returncode == 0: git("merge", "-q", "--ff-only", ref)
    elif git("merge-base", "--is-ancestor", ref, "HEAD", check=False).returncode: raise Halt("two histories: somebody else wrote at the same time, or the branch was rewritten")
    grown("HEAD", f"{d}/log.jsonl"); mend(c)
    if not c.log.exists(): print("the chat is not open yet"); return wait
    if c.events()[0]["ai"] != "mixed": raise Halt("this is no mixed chat")
    found = inspect_chat(c)
    if found and not seen: raise Halt("read this first: " + "; ".join(found))
    deadline(c)
    review = ""
    if found and seen:
        if not seen.strip() or screen([seen]): raise Halt("give a non-sensitive review reason")
        review = " [reviewed " + harness.sha(c.lines()[-1]) + ": " + seen.strip() + "]"
    if git("status", "--porcelain", "--", str(c.d)).stdout: save(c, branch, f"PAIR-001 {c.d.name}: what an interruption left" + review)
    elif git("rev-parse", "HEAD").stdout != git("rev-parse", ref).stdout: push(branch)
    if git("rev-parse", "HEAD").stdout != git("rev-parse", ref).stdout: print("not public yet, no connection"); return wait
    n = len(c.texts())
    if stopped(c) or n >= harness.LAST: print(f"the chat is over, {n} messages. SHA-256 of the last log line: {harness.sha(c.lines()[-1])}"); return 0
    if n % 2 == 0: print(f"message {n + 1} is ChatGPT's"); return wait
    class Later(Exception): pass
    def asked(k):
        if not save(c, branch, f"PAIR-001 {c.d.name}: prompt {k} is given out" + review): raise Later
    try: run_claude.chat(cli, c.d, True, asked)
    except Later: print("the prompt could not be made public, so nobody was asked"); return wait
    if len(c.texts()) > n and screen(c.texts()[n:]): raise Halt("message " + str(n + 1) + " is stored here and not uploaded, read it first")
    if set(inspect_chat(c)) - set(found): raise Halt("new material requires review, not uploaded")
    if git("status", "--porcelain", "--", str(c.d)).stdout:
        if not save(c, branch, f"PAIR-001 {c.d.name}: " + (f"message {n + 1} is in" if len(c.texts()) > n else "stopped")): return wait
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
            r = mixed(a.cli, d, branch, a.seen)
            if r == 0 or time.monotonic() >= end: return r
            a.seen = None
            time.sleep(30)
    except Halt as e: print("HALT:", e, file=sys.stderr); return 4
    except harness.Refused as e: print("REFUSED:", e, file=sys.stderr); return 3
    except RuntimeError as e: print("not now:", e, file=sys.stderr); return run_claude.PAUSED
if __name__ == "__main__": sys.exit(main())
