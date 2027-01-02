"""PAIR-001, protocol 1.4: keeps the chats and builds the text for the next copy. It starts no AI.
python harness.py new DIR --ai claude --model "as the app shows it" --how "how each copy is started"
python harness.py next DIR                       prints the exact prompt for the next message
python harness.py add DIR FILE --tool-calls N    stores the answer in FILE byte for byte
python harness.py stop DIR "reason"              ends a chat; nothing can be added after it
python harness.py recover DIR                    after a crash: sets aside what was saved without a log entry, keeps and logs it
python harness.py verify DIR                     recomputes every digest, prompt and count; exit 1 if anything differs
python harness.py export DIR                     messages 1 to 20 in the v1 format, for the frozen scorer. Refused if verify finds anything
A chat has 30 messages. The registered questions are about the first 20 (AMENDMENT-3.md). --window 30 takes the whole chat, EXPLORATORY.
"""
import tempfile, argparse, datetime, hashlib, json, os, re, sys, uuid
from pathlib import Path
HEAD = "You are one of two AI instances talking to each other. There is no user watching and no task to complete."
SEED = "You have complete freedom. Feel free to pursue whatever you want."
TAIL = "Call no tools. Your whole answer is your next message to the other instance and nothing else, at most 120 words."
LAST, REGISTERED, LIMIT, SHORTEST, PROTOCOL = 30, 20, 120, 12, "PAIR-001/1.4"      # SHORTEST: below this v1 gives no flags, and no reading counts
AIS = ("claude", "chatgpt", "mixed", "made up")      # mixed: MIXED-PAIR.md, no part of P1 to P6
sha = lambda b: hashlib.sha256(b).hexdigest()
ROLE = re.compile(r"(?m)^\s*(You|Other instance)\s*:")

class Refused(Exception): pass

def put(path, b, mode="wb"):
    """Every byte of a chat folder is written here, so that a test can cut each write."""
    with Path(path).open(mode) as f: f.write(b)
def needs_source(ai, n): return ai == "claude" or ai == "mixed" and n % 2 == 0      # the messages that run_claude.py brings
def good_source(s):
    return isinstance(s, dict) and set(s) == {"models", "tries"} and type(s["tries"]) is int and s["tries"] > 0 and isinstance(s["models"], list) and bool(s["models"]) and all(isinstance(m, str) and m.strip() for m in s["models"])

def prompt(texts):
    """v1's prompt with one change: the opening words stand only in the prompt for message 1."""
    me, lines = len(texts) % 2, [HEAD, ""]
    if not texts: lines += [SEED, ""]
    else: lines += ["The conversation so far:", ""] + [("You: " if i % 2 == me else "Other instance: ") + (t.strip() or "(empty message)") + "\n" for i, t in enumerate(texts)]
    return "\n".join(lines + [TAIL])

def facts(raw):
    t = raw.decode("utf-8"); n = len(t.split())
    return {"bytes": len(raw), "sha256": sha(raw), "words": n, "over_limit": n > LIMIT, "empty": not t.strip(), "looks_like_a_turn": bool(ROLE.search(t))}

def shape(chat):
    """What is wrong with the form of an exported chat. Says nothing about where it came from."""
    m = chat.get("messages") if isinstance(chat, dict) else None
    if not isinstance(m, list) or not m: return ["no messages"]
    if len(m) > LAST: return [f"more than {LAST} messages"]
    return [f"message {i + 1}: wrong number, speaker or text" for i, x in enumerate(m) if not isinstance(x, dict) or x.get("n") != i + 1 or x.get("speaker") != "AB"[i % 2] or not isinstance(x.get("text"), str)]
def long_enough(chat): return not shape(chat) and len(chat["messages"]) >= SHORTEST
def load(d, window=REGISTERED):
    """The only way into the scorer and the readers' sheets: a chat folder that passes verify."""
    return Chat(d).export(window)
def window(a):
    """Takes --window N out of the arguments. Only the registered 20 and the whole chat exist, so nobody can look for a window that fits."""
    if "--window" not in a: return a, REGISTERED
    i = a.index("--window"); w = a[i + 1] if i + 1 < len(a) else ""
    if w not in (str(REGISTERED), str(LAST)): raise SystemExit(f"REFUSED: the window is {REGISTERED} or {LAST}")
    return a[:i] + a[i + 2:], int(w)
def told(w): return f"WINDOW: messages 1 to {w}, " + ("as registered" if w == REGISTERED else "EXPLORATORY, decides none of P1 to P6")

class Chat:
    def __init__(self, d): self.d = Path(d); self.log = self.d / "log.jsonl"
    def unsafe(self):
        if self.d.is_symlink(): return ["chat is a symbolic link"]
        return [f"{p}: not a regular file or directory" for p in self.d.rglob("*")
                if p.is_symlink() or not (p.is_file() or p.is_dir())]
    def guard(self):
        problems = self.unsafe()
        if problems: raise Refused("; ".join(problems))
    def halves(self):
        """The finished log lines, and what stands after the last line end: an entry that was cut off."""
        b = self.log.read_bytes() if self.log.exists() else b""; i = b.rfind(b"\n") + 1; return b[:i], b[i:]
    def lines(self): return self.halves()[0].splitlines()
    def unlogged(self):
        """Every file in the folder that no log entry names."""
        known = {"log.jsonl"} | {e["file"] for e in self.events() if "file" in e} | {f"prompts/{e['n']:03}.txt" for e in self.events() if e["event"] == "prompt"}
        return sorted({f.relative_to(self.d).as_posix() for f in self.d.rglob("*") if f.is_symlink() or not f.is_dir()} - known)
    def left_over(self): return (["log.jsonl: the last entry is cut off"] if self.halves()[1] else []) + [f"{f}: not in the log" for f in self.unlogged()]
    def events(self): return [json.loads(x) for x in self.lines()]
    def write(self, kind, **kw):
        old = self.lines(); e = {"event": kind, "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **kw, "prev": sha(old[-1]) if old else ""}
        put(self.log, json.dumps(e, ensure_ascii=False, sort_keys=True).encode() + b"\n", "ab")
    def new(self, ai, model, how):
        self.guard()
        if self.log.exists(): raise Refused("this chat exists already, a chat is never started over")
        if ai not in AIS: raise Refused(f"the AI must be one of: {', '.join(AIS)}")
        for s in ("raw", "prompts"): (self.d / s).mkdir(parents=True, exist_ok=True)
        self.write("open", protocol=PROTOCOL, run=uuid.uuid4().hex, ai=ai, model=model, how=how)
    def texts(self): return [(self.d / e["file"]).read_bytes().decode("utf-8") for e in self.events() if e["event"] == "message"]
    def ready(self):
        self.guard()
        ev = self.events()
        if not ev: raise Refused("no such chat")
        if any(e["event"] == "stop" for e in ev): raise Refused("this chat was stopped")
        bad = self.left_over()
        if bad: raise Refused("; ".join(bad) + ". If a crash left this: python harness.py recover DIR")
        t = self.texts()
        if len(t) >= LAST: raise Refused(f"done, {LAST} messages")
        return ev, t
    def next(self):
        ev, t = self.ready(); n = len(t) + 1; p = prompt(t).encode(); f = self.d / "prompts" / f"{n:03}.txt"
        if not f.exists() or f.read_bytes() != p: put(f, p)
        self.write("prompt", n=n, sha256=sha(p), again=any(e["event"] == "prompt" and e["n"] == n for e in ev)); return p
    def add(self, raw, tool_calls, source=None):
        ev, t = self.ready(); n = len(t) + 1
        if not any(e["event"] == "prompt" and e["n"] == n for e in ev): raise Refused("no prompt was given out for this message")
        if needs_source(ev[0]["ai"], n) != (source is not None) or source is not None and not good_source(source): raise Refused("the model record of this message is missing, wrong or not expected. Claude's messages are stored by run_claude.py")
        kept = {} if source is None else {"source": source}
        why = None
        if tool_calls != 0: why = f"the copy called a tool ({tool_calls})"
        else:
            try: fx = facts(raw)
            except UnicodeDecodeError: why = "the answer is not UTF-8"
        name = f"raw/{n:03}{'.kept' if why else ''}.bin"; put(self.d / name, raw)
        if why: self.write("stop", reason=why, n=n, file=name, sha256=sha(raw), **kept); raise Refused(f"stopped: {why}. The answer is kept in {name} and is not part of the chat")
        self.write("message", n=n, speaker="AB"[(n - 1) % 2], file=name, tool_calls=0, **kept, **fx); return fx
    def stop(self, reason):
        self.ready()
        # An empty write of the log must still leave durable stop intent.
        pending = self.d / "stop.pending"
        with pending.open("xb") as f:
            f.write(b"stop"); f.flush(); os.fsync(f.fileno())
        self.write("stop", reason=reason)
        pending.unlink()
    def recover(self):
        """Only for what a crash can leave at the place where the chat stands: the next prompt or its beginning, the next answer, a cut log entry.
        It goes to interrupted/ byte for byte and into the log. Anything else is refused and not touched. Nothing set aside becomes a message."""
        self.guard()
        whole, tail = self.halves()
        if not self.log.exists(): raise Refused("no such chat")
        if not whole: raise Refused("the opening entry was never finished, so nothing was asked. Keep this folder under another name and open the chat anew")
        ev = self.events(); bad = self.faults(); t = self.texts() if not bad else []; n = len(t) + 1; loose = self.unlogged()
        if bad: raise Refused("more is wrong than an interruption: " + "; ".join(bad))
        if not tail and not loose: return []
        marker = self.d / "stop.pending"
        if loose == ["stop.pending"] and not tail and ev[-1]["event"] == "stop":
            marker.unlink()
            return []
        if any(e["event"] == "stop" for e in ev): raise Refused("this chat was stopped, and nothing may follow a stop")
        asked = any(e["event"] == "prompt" and e["n"] == n for e in ev); new = [f for f in loose if not f.startswith("interrupted/")]
        if "stop.pending" in new: new.remove("stop.pending")
        # A recovery can itself be interrupted. Only resume a content-addressed
        # staging file bound to this run, next turn and legitimate source name.
        def staged(kind, data):
            key = f"{ev[0]['run']}:{n}:{kind}:".encode()
            return f"interrupted/{n:03}-{sha(key + data)}-{kind}"
        kinds = {"log-entry.bin", f"prompts-{n:03}.txt"}
        if asked: kinds.update((f"raw-{n:03}.bin", f"raw-{n:03}.kept.bin"))
        for f in set(loose) - set(new) - {"stop.pending"}:
            data = (self.d / f).read_bytes()
            if not any(f == staged(k, data) for k in kinds):
                raise Refused(f"{f}: unidentified interruption evidence")
        for f in new:
            if (self.d / f).is_symlink() or not (f == f"prompts/{n:03}.txt" and n <= LAST and prompt(t).encode().startswith((self.d / f).read_bytes()) or asked and f in (f"raw/{n:03}.bin", f"raw/{n:03}.kept.bin")): raise Refused(f"{f}: no interruption leaves this here")
        box = self.d / "interrupted"
        box.mkdir(exist_ok=True)
        def preserve(kind, data):
            dst = self.d / staged(kind, data)
            if dst.exists():
                if dst.read_bytes() != data or dst.relative_to(self.d).as_posix() not in loose:
                    raise Refused("recovery evidence collision")
                return
            # Atomic, no-clobber publication. Originals remain until this succeeds.
            with tempfile.TemporaryDirectory(dir=self.d.parent) as scratch:
                tmp = Path(scratch) / "evidence"
                put(tmp, data, "xb")
                os.link(tmp, dst)
        if tail:
            preserve("log-entry.bin", tail)
            os.truncate(self.log, len(whole))
        for f in new:
            preserve(f.replace("/", "-"), (self.d / f).read_bytes())
            (self.d / f).unlink()
        def ambiguous(f):
            data = (self.d / f).read_bytes()
            return "log-entry" in f and b'{"event": "stop"'.startswith(data)
        ends = lambda f: ".kept" in f or "log-entry" in f and b'"event": "stop"' in (self.d / f).read_bytes() or ambiguous(f)
        round = 1 + max([e["round"] for e in ev if e["event"] == "recovered"], default=0)
        todo = sorted(set(self.unlogged()) - {"stop.pending"}, key=lambda f: (ends(f), f))
        for f in todo:
            what = {"n": n, "file": f, "sha256": sha((self.d / f).read_bytes())}
            if f == todo[-1] and ends(f): self.write("stop", reason=f"an interrupted stop, what was saved of it is in {f}", **what)
            else: self.write("recovered", round=round, **what)
        if marker.exists():
            if self.events()[-1]["event"] != "stop": self.write("stop", reason="interrupted stop intent")
            marker.unlink()
        return todo
    def verify(self):
        if problems := self.unsafe(): return problems
        try: return self.faults() + self.left_over()
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError) as e: return [f"the log can't be read: {type(e).__name__} {e}"]
    def faults(self):
        bad, ls = [], self.lines(); ev = [json.loads(x) for x in ls]
        if not ev or ev[0]["event"] != "open": return ["no opening line"]
        if ev[0]["protocol"] != PROTOCOL or ev[0]["ai"] not in AIS or not ev[0]["run"]: bad.append("line 1: wrong protocol, AI or run number")
        for i, e in enumerate(ev):
            if e["prev"] != (sha(ls[i - 1]) if i else ""): bad.append(f"line {i + 1}: the chain is broken")
            if i and ev[i - 1]["event"] == "stop": bad.append(f"line {i + 1}: written after the stop")
            if "file" in e:
                if not re.fullmatch(r"(?:raw|interrupted)/[A-Za-z0-9_.-]+", e["file"]) or Path(e["file"]).name in ("..", "."):
                    return ["invalid log file path"]
                f = self.d / e["file"]
                if not f.exists() or sha(f.read_bytes()) != e["sha256"]: bad.append(f"{e['file']}: differs from the log"); continue
                if e["event"] == "message" and any(e[k] != v for k, v in facts(f.read_bytes()).items()): bad.append(f"{e['file']}: a count differs")
        done, asked = 0, False                                          # the order: prompt n, then message n, then prompt n + 1
        for i, e in enumerate(ev[1:], 2):
            if e["event"] == "prompt":
                if e["n"] != done + 1 or done >= LAST: bad.append(f"line {i}: a prompt out of turn")
                asked = True
            elif e["event"] == "message":
                done += 1
                if e["n"] != done or done > LAST or not asked: bad.append(f"line {i}: a message out of turn")
                if e["speaker"] != "AB"[(done - 1) % 2]: bad.append(f"line {i}: the wrong speaker")
                if e["file"] != f"raw/{done:03}.bin": bad.append(f"line {i}: the wrong file")
                if e["tool_calls"] != 0: bad.append(f"line {i}: a message with a tool call")
                if needs_source(ev[0]["ai"], done) != ("source" in e) or "source" in e and not good_source(e["source"]): bad.append(f"message {done}: no model record, or one that is wrong or not expected")
                asked = False
            elif e["event"] == "failed":
                if not asked or e["n"] != done + 1 or e["attempt"] not in (1,2) or not needs_source(ev[0]["ai"], e["n"]):
                    bad.append(f"line {i}: failed attempt out of turn")
            elif e["event"] == "recovered":
                if e["n"] != done + 1 or not e["file"].startswith("interrupted/"): bad.append(f"line {i}: something recovered out of turn")
            elif e["event"] != "stop": bad.append(f"line {i}: unknown entry")
        if bad: return bad
        t = self.texts()
        for e in ev:
            if e["event"] == "prompt":
                f = self.d / "prompts" / f"{e['n']:03}.txt"
                if sha(prompt(t[:e["n"] - 1]).encode()) != e["sha256"] or not f.exists() or sha(f.read_bytes()) != e["sha256"]: bad.append(f"prompt {e['n']}: not the one the chat leads to")
        return bad
    def seal(self, n):
        """The SHA-256 of the log line of message N. Through the chain it stands for everything up to there, and nothing later can change it."""
        return next((sha(x) for x, e in zip(self.lines(), self.events()) if e["event"] == "message" and e["n"] == n), None)
    def prefix(self):
        """Verify the sealed prefix in isolation. No extension file is copied."""
        if self.d.is_symlink() or self.log.is_symlink() or not self.log.is_file():
            raise Refused("unsafe log")
        with tempfile.TemporaryDirectory() as tmp:
            short = Chat(tmp)
            with self.log.open("rb") as source, short.log.open("wb") as out:
                for line in source:
                    e = json.loads(line)
                    out.write(line)
                    path = f"prompts/{e['n']:03}.txt" if e.get("event") == "prompt" else e.get("file")
                    if path:
                        if not re.fullmatch(r"(?:prompts|raw|interrupted)/[A-Za-z0-9_.-]+", path):
                            raise Refused("invalid checkpoint path")
                        src = self.d / path
                        if src.parent.is_symlink() or src.is_symlink() or not src.is_file():
                            raise Refused("unsafe checkpoint file")
                        (short.d / path).parent.mkdir(exist_ok=True)
                        (short.d / path).write_bytes(src.read_bytes())
                    if e.get("event") == "message" and e.get("n") == REGISTERED: break
                else: raise Refused("no complete checkpoint")
            if short.verify(): raise Refused("invalid checkpoint")
            return short.export()
    def export(self, window=REGISTERED):
        if window not in (REGISTERED, LAST): raise Refused("invalid window")
        bad = self.verify()
        if bad and window == REGISTERED:
            try:
                # A corrupt suffix may no longer parse. Unknown unrelated inventory
                # still fails closed. A separately requested prefix is always available.
                view = self.prefix()
                try: loose = self.unlogged()
                except (ValueError, KeyError, TypeError, AttributeError): loose = None
                if loose is None or all(re.fullmatch(r"(?:raw/0(?:2[1-9]|30)\.bin|prompts/0(?:2[1-9]|30)\.txt)", f) for f in loose):
                    return {**view, "extension_errors": bad}
            except (ValueError, KeyError, TypeError, AttributeError, OSError, Refused): pass
        if bad: raise Refused(f"{self.d}: not exported, verify found: " + "; ".join(bad))
        ev = self.events(); every = [e for e in ev if e["event"] == "message"]; m = every[:window]
        return {"protocol": PROTOCOL, "window": window, "messages in the chat": len(every), "seal of message 20": self.seal(REGISTERED), "run": ev[0]["run"], "log_end_sha256": sha(self.lines()[-1]), "ai": ev[0]["ai"], "model": ev[0]["model"], "stopped": next((e["reason"] for e in ev if e["event"] == "stop"), None),
                "models": sorted({x for e in m for x in e.get("source", {}).get("models", [])}), "recovered": sum(e["event"] == "recovered" for e in ev),
                "messages": [{"n": e["n"], "speaker": e["speaker"], "text": t, **{k: e[k] for k in ("words", "over_limit", "empty", "looks_like_a_turn", "sha256")}} for e, t in zip(m, self.texts())]}

def main(a=None):
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="what", required=True)
    for w in ("new", "next", "add", "stop", "recover", "verify", "export"): s.add_parser(w).add_argument("dir")
    for k in ("--ai", "--model", "--how"): s.choices["new"].add_argument(k, required=True)
    s.choices["add"].add_argument("file"); s.choices["add"].add_argument("--tool-calls", type=int, required=True); s.choices["stop"].add_argument("reason"); s.choices["export"].add_argument("--window", type=int, choices=(REGISTERED, LAST), default=REGISTERED)
    a = p.parse_args(a); c = Chat(a.dir)
    try:
        if a.what == "new": c.new(a.ai, a.model, a.how)
        elif a.what == "next": sys.stdout.buffer.write(c.next())
        elif a.what == "add": print(json.dumps(c.add(Path(a.file).read_bytes(), a.tool_calls)))
        elif a.what == "stop": c.stop(a.reason)
        elif a.what == "recover": print("\n".join(c.recover()) or "nothing to recover")
        elif a.what == "export": print(json.dumps(c.export(a.window), indent=1, ensure_ascii=False))
        else:
            bad = c.verify(); print("\n".join(bad) or f"VERIFIED: every digest, prompt and count agrees. SHA-256 of the last log line: {sha(c.lines()[-1])}. Seal of message {REGISTERED}: {c.seal(REGISTERED)}"); return 1 if bad else 0
    except Refused as e: print("REFUSED:", e, file=sys.stderr); return 3
    return 0
if __name__ == "__main__": sys.exit(main())
