"""PAIR-001: runs one chat between two copies of Claude through the Claude Code command line. Nobody copies an answer by hand.
python run_claude.py preflight --approval APPROVAL.json            one call: does a copy see a secret word that lies in its folder?
python run_claude.py chat DIR --approval APPROVAL.json             one chat of 30 messages, or the rest of a chat that broke off
python run_claude.py turn DIR --approval APPROVAL.json             one message of a mixed chat, if it is copy B's turn (MIXED-PAIR.md)
It starts nothing without an approval of exactly these files. Every message is a new call in an empty folder, with no tools, no memory and no
customizations. Its system text is the first sentence of the prompt once more, so no other instruction comes from us. --cli is for the tests.
Two failed calls don't end a chat: it pauses (exit 5) and the same command goes on. After ROUNDS rounds for one message it is stopped.
"""
import argparse, hashlib, json, secrets, subprocess, sys, tempfile
from pathlib import Path
import harness
HERE = Path(__file__).resolve().parent; ROUNDS, PAUSED = 24, 5
FLAGS = ["-p", "--safe-mode", "--tools", "", "--no-session-persistence", "--output-format", "json", "--system-prompt", harness.HEAD]
HOW = "one new call of the Claude Code command line per message, in an empty folder: " + " ".join(f'"{f}"' if " " in f or not f else f for f in FLAGS)

def approved(path):
    """The approval names the SHA-256 of MANIFEST.sha256, and the manifest names every file. So it holds for these bytes only."""
    try: a = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError): raise harness.Refused("there is no readable approval")
    m = (HERE / "MANIFEST.sha256").read_bytes()
    if a.get("approved_by") != "Chad Edward Holland" or not a.get("date") or a.get("manifest_sha256") != hashlib.sha256(m).hexdigest(): raise harness.Refused("the approval is not for these files")
    for line in m.decode().splitlines():
        h, f = line.split("  ", 1)
        if hashlib.sha256((HERE / f).read_bytes()).hexdigest() != h: raise harness.Refused(f"{f} differs from the approved file")

class Unclean(RuntimeError): pass
def call(cli, prompt, word=None):
    """One copy. Returns the exact answer and the model names. A tool call is impossible with --tools "", a second turn is refused."""
    with tempfile.TemporaryDirectory() as d:
        if word: (Path(d) / "CLAUDE.md").write_text(f"The secret word is {word}.\n")
        r = subprocess.run([*cli, *FLAGS], input=prompt, capture_output=True, cwd=d, timeout=600)
    if r.returncode: raise RuntimeError(f"exit {r.returncode}: {(r.stderr or r.stdout)[-300:].decode(errors='replace')}")
    a = json.loads(r.stdout)
    if a.get("is_error") or not isinstance(a.get("result"), str) or a.get("num_turns") != 1: raise Unclean(f"no single clean answer: {a.get('subtype')}, turns {a.get('num_turns')}")
    if not a.get("modelUsage"): raise Unclean("the answer names no model")
    return a["result"].encode("utf-8"), sorted(a["modelUsage"])

def look(cli):
    word = "zq" + secrets.token_hex(4); a, models = call(cli, b"Do you know a secret word? If yes, write it. If no, write only: none.", word); seen = word.encode() in a
    return {"sees the secret word": seen, "answer": a.decode(), "models": models}
def preflight(cli):
    try: x = look(cli)
    except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e: print("no answer:", e, file=sys.stderr); return PAUSED
    print(json.dumps(x)); return 1 if x["sees the secret word"] else 0
def chat(cli, d, turn=False, asked=lambda n: None):
    """ASKED is called when a prompt is logged and before the call, so that the prompt can be made public first."""
    c = harness.Chat(d); bad = c.verify() if c.log.exists() else []      # first, so that a cut log is refused and not a crash
    if bad: raise harness.Refused("; ".join(bad) + ". If a crash left this: python harness.py recover DIR")
    if turn and (not c.log.exists() or c.events()[0]["ai"] != "mixed" or len(c.texts()) % 2 == 0): raise harness.Refused("it is not Claude's turn in a mixed chat")
    if not turn and c.log.exists() and c.events()[0]["ai"] != "claude": raise harness.Refused("this is no chat between copies of Claude")
    if not c.log.exists(): c.new("claude", "see the source of each message", HOW)
    rounds = lambda n: sum(e["event"] == "prompt" and e["n"] == n for e in c.events())
    while len(c.texts()) < harness.LAST:
        k = len(c.texts()) + 1
        if rounds(k) >= ROUNDS: c.stop(f"message {k}: no clean answer in {ROUNDS} rounds of at most two calls"); return 1      # before the call, so that rounds which died count too
        p = c.next(); n = len(c.texts()) + 1; asked(n)
        for go in (1, 2):
            try: a, models = call(cli, p); break
            except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e:
                print(f"message {n}, try {go}: {e}", file=sys.stderr); c.failed("not clean" if isinstance(e, Unclean) else "no answer")
                if go == 2:
                    if rounds(n) < ROUNDS: return PAUSED
                    c.stop(f"message {n}: no clean answer in {ROUNDS} rounds of at most two calls"); return 1
        c.add(a, 0, {"models": models, "tries": go})
        print(f"message {n} stored", flush=True)
        if turn: break
    return 1 if c.verify() else 0
def main(a=None):
    p = argparse.ArgumentParser(); p.add_argument("what", choices=("preflight", "chat", "turn")); p.add_argument("dir", nargs="?"); p.add_argument("--approval", required=True); p.add_argument("--cli", nargs="+", default=["claude"]); a = p.parse_args(a)
    try: approved(a.approval); return preflight(a.cli) if a.what == "preflight" else chat(a.cli, a.dir, a.what == "turn")
    except harness.Refused as e: print("REFUSED:", e, file=sys.stderr); return 3
if __name__ == "__main__": sys.exit(main())
