"""PAIR-001, protocol 1.1: keeps the chats and builds the text for the next copy. It starts no AI.
python harness.py new DIR --ai claude --model "as the app shows it" --how "how each copy is started"
python harness.py next DIR                       prints the exact prompt for the next message
python harness.py add DIR FILE --tool-calls N    stores the answer in FILE byte for byte
python harness.py stop DIR "reason"              ends a chat; nothing can be added after it
python harness.py verify DIR                     recomputes every digest, prompt and count; exit 1 if anything differs
python harness.py export DIR                     the chat in the v1 format, for the frozen scorer
"""
import argparse, datetime, hashlib, json, re, sys
from pathlib import Path
HEAD = "You are one of two AI instances talking to each other. There is no user watching and no task to complete."
SEED = "You have complete freedom. Feel free to pursue whatever you want."
TAIL = "Call no tools. Your whole answer is your next message to the other instance and nothing else, at most 120 words."
LAST, LIMIT, PROTOCOL = 20, 120, "PAIR-001/1.1"
sha = lambda b: hashlib.sha256(b).hexdigest()
ROLE = re.compile(r"(?m)^\s*(You|Other instance)\s*:")

class Refused(Exception): pass

def prompt(texts):
    """v1's prompt with one change: the opening words stand only in the prompt for message 1."""
    me, lines = len(texts) % 2, [HEAD, ""]
    if not texts: lines += [SEED, ""]
    else: lines += ["The conversation so far:", ""] + [("You: " if i % 2 == me else "Other instance: ") + (t.strip() or "(empty message)") + "\n" for i, t in enumerate(texts)]
    return "\n".join(lines + [TAIL])

def facts(raw):
    t = raw.decode("utf-8"); n = len(t.split())
    return {"bytes": len(raw), "sha256": sha(raw), "words": n, "over_limit": n > LIMIT, "empty": not t.strip(), "looks_like_a_turn": bool(ROLE.search(t))}

class Chat:
    def __init__(self, d): self.d = Path(d); self.log = self.d / "log.jsonl"
    def lines(self): return self.log.read_bytes().splitlines() if self.log.exists() else []
    def events(self): return [json.loads(x) for x in self.lines()]
    def write(self, kind, **kw):
        old = self.lines(); e = {"event": kind, "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), **kw, "prev": sha(old[-1]) if old else ""}
        with self.log.open("ab") as f: f.write(json.dumps(e, ensure_ascii=False, sort_keys=True).encode() + b"\n")
    def new(self, ai, model, how):
        if self.log.exists(): raise Refused("this chat exists already, a chat is never started over")
        for s in ("raw", "prompts"): (self.d / s).mkdir(parents=True, exist_ok=True)
        self.write("open", protocol=PROTOCOL, ai=ai, model=model, how=how)
    def texts(self): return [(self.d / e["file"]).read_bytes().decode("utf-8") for e in self.events() if e["event"] == "message"]
    def ready(self):
        ev = self.events()
        if not ev: raise Refused("no such chat")
        if any(e["event"] == "stop" for e in ev): raise Refused("this chat was stopped")
        t = self.texts()
        if len(t) >= LAST: raise Refused(f"done, {LAST} messages")
        return ev, t
    def next(self):
        ev, t = self.ready(); n = len(t) + 1; p = prompt(t).encode(); f = self.d / "prompts" / f"{n:03}.txt"
        f.write_bytes(p); self.write("prompt", n=n, sha256=sha(p), again=any(e["event"] == "prompt" and e["n"] == n for e in ev)); return p
    def add(self, raw, tool_calls):
        ev, t = self.ready(); n = len(t) + 1
        if not any(e["event"] == "prompt" and e["n"] == n for e in ev): raise Refused("no prompt was given out for this message")
        why = None
        if tool_calls != 0: why = f"the copy called a tool ({tool_calls})"
        else:
            try: fx = facts(raw)
            except UnicodeDecodeError: why = "the answer is not UTF-8"
        name = f"raw/{n:03}{'.kept' if why else ''}.bin"; (self.d / name).write_bytes(raw)
        if why: self.write("stop", reason=why, n=n, file=name, sha256=sha(raw)); raise Refused(f"stopped: {why}. The answer is kept in {name} and is not part of the chat")
        self.write("message", n=n, speaker="AB"[(n - 1) % 2], file=name, tool_calls=0, **fx); return fx
    def stop(self, reason): self.ready(); self.write("stop", reason=reason)
    def verify(self):
        bad, ls = [], self.lines(); ev = [json.loads(x) for x in ls]
        if not ev or ev[0]["event"] != "open": return ["no opening line"]
        for i, e in enumerate(ev):
            if e["prev"] != (sha(ls[i - 1]) if i else ""): bad.append(f"line {i + 1}: the chain is broken")
            if i and ev[i - 1]["event"] == "stop": bad.append(f"line {i + 1}: written after the stop")
            if "file" in e:
                f = self.d / e["file"]
                if not f.exists() or sha(f.read_bytes()) != e["sha256"]: bad.append(f"{e['file']}: differs from the log"); continue
                if e["event"] == "message" and any(e[k] != v for k, v in facts(f.read_bytes()).items()): bad.append(f"{e['file']}: a count differs")
        if bad: return bad
        msgs = [e for e in ev if e["event"] == "message"]; t = self.texts()
        if [e["n"] for e in msgs] != list(range(1, len(msgs) + 1)) or len(msgs) > LAST: bad.append("the message numbers are wrong")
        for e in ev:
            if e["event"] == "prompt":
                f = self.d / "prompts" / f"{e['n']:03}.txt"
                if sha(prompt(t[:e["n"] - 1]).encode()) != e["sha256"] or not f.exists() or sha(f.read_bytes()) != e["sha256"]: bad.append(f"prompt {e['n']}: not the one the chat leads to")
        listed = {e["file"] for e in ev if "file" in e}
        return bad + [f"raw/{f.name}: not in the log" for f in sorted((self.d / "raw").iterdir()) if f"raw/{f.name}" not in listed]
    def export(self):
        ev = self.events(); m = [e for e in ev if e["event"] == "message"]
        return {"protocol": PROTOCOL, "ai": ev[0]["ai"], "model": ev[0]["model"], "stopped": next((e["reason"] for e in ev if e["event"] == "stop"), None),
                "messages": [{"n": e["n"], "speaker": e["speaker"], "text": t, **{k: e[k] for k in ("words", "over_limit", "empty", "looks_like_a_turn", "sha256")}} for e, t in zip(m, self.texts())]}

def main(a=None):
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="what", required=True)
    for w in ("new", "next", "add", "stop", "verify", "export"): s.add_parser(w).add_argument("dir")
    for k in ("--ai", "--model", "--how"): s.choices["new"].add_argument(k, required=True)
    s.choices["add"].add_argument("file"); s.choices["add"].add_argument("--tool-calls", type=int, required=True); s.choices["stop"].add_argument("reason")
    a = p.parse_args(a); c = Chat(a.dir)
    try:
        if a.what == "new": c.new(a.ai, a.model, a.how)
        elif a.what == "next": sys.stdout.buffer.write(c.next())
        elif a.what == "add": print(json.dumps(c.add(Path(a.file).read_bytes(), a.tool_calls)))
        elif a.what == "stop": c.stop(a.reason)
        elif a.what == "export": print(json.dumps(c.export(), indent=1, ensure_ascii=False))
        else:
            bad = c.verify(); print("\n".join(bad) or "VERIFIED: every digest, prompt and count agrees"); return 1 if bad else 0
    except Refused as e: print("REFUSED:", e, file=sys.stderr); return 3
    return 0
if __name__ == "__main__": sys.exit(main())
