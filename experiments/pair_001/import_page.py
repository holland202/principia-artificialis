"""PAIR-001, amendment 4: puts the chats of page/index.html into the chat folders of harness.py, which stays as it is. It asks no AI.
python import_page.py EXPORT.json --approval APPROVAL-4.json      EXPORT: {"msgs": [...], "asks": [...], "checks": {...}}, as the page's store gives them
Every prompt is built again by harness.py and has to be the one the page used. Failed and lost questions become entries of the log, in their order.
The times in the log are those of this program. The times of the page stand in runs/claude_page.json. Exit 0: done. 3: refused, and nothing was written
"""
import argparse, hashlib, json, sys, tempfile, shutil
from pathlib import Path
import harness
HERE = Path(__file__).resolve().parent; MODEL = "claude-opus-5-6"
HOW = ("one new question to Claude per message from the page page/index.html (amendment 4): no memory, no tools, nothing but the prompt from us. "
       "The platform adds a framing text of its own, which is unknown. The page stored each answer as it came")
sha = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()

def check(x):
    """The chats in order, or Refused. Nothing is repaired here."""
    c = x["checks"]
    if c.get("start", {}).get("approved") != "Amendment 4, by the Start button": raise harness.Refused("the page was not started by its button")
    if c.get("isolation", {}).get("passed") is not True or c["isolation"]["word"] in c["isolation"]["word_answer"]: raise harness.Refused("the first check was not passed")
    out = {}
    for chat in (1, 2, 3):
        m = sorted((d for d in x["msgs"] if d["chat"] == chat), key=lambda d: d["n"]); a = sorted((d for d in x["asks"] if d["chat"] == chat), key=lambda d: (d["n"], d["k"])); prev = ""; texts = []
        if [d["n"] for d in m] != list(range(1, len(m) + 1)) or len(m) > harness.LAST: raise harness.Refused(f"chat {chat}: a message is missing or there are too many")
        for d in m:
            p = sha(harness.prompt(texts))
            if d["prompt_sha256"] != p or d["sha256"] != sha(d["text"]) or d["prev"] != prev or d["link"] != sha("\n".join((prev, p, d["sha256"]))) or d["model"] != MODEL: raise harness.Refused(f"chat {chat}, message {d['n']}: prompt, text, chain or model is not right")
            mine = [q for q in a if q["n"] == d["n"]]
            if [q["k"] for q in mine] != list(range(1, d["k"] + 1)) or any(q["prompt_sha256"] != p for q in mine) or mine[-1]["state"] == "failed" or any(q["state"] == "answered" for q in mine[:-1]): raise harness.Refused(f"chat {chat}, message {d['n']}: the questions don't lead to this answer")
            prev = d["link"]; texts.append(d["text"])
        rest = [q for q in a if q["n"] > len(m)]
        if any(q["n"] != len(m) + 1 or q["state"] == "answered" for q in rest): raise harness.Refused(f"chat {chat}: a question for a message that is not there")
        out[chat] = (m, a)
    if len(x["msgs"]) != sum(len(v[0]) for v in out.values()) or len(x["asks"]) != sum(len(v[1]) for v in out.values()): raise harness.Refused("something belongs to no chat")
    return out
def build(chats, root):
    for chat, (m, a) in chats.items():
        c = harness.Chat(Path(root) / f"claude_{chat}"); c.new("claude", MODEL, HOW)
        for n in range(1, len(m) + 2):
            for q in (q for q in a if q["n"] == n):
                c.next()
                if q["state"] == "failed": c.write("failed", n=n, attempt=1, failure=q["failure"])
            if n <= len(m): c.add(m[n - 1]["text"].encode("utf-8"), 0, {"models": [MODEL], "tries": 1})
        if c.verify(): raise harness.Refused(f"claude_{chat}: " + "; ".join(c.verify()))
def approved(path):
    try: a = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError): raise harness.Refused("there is no readable approval")
    b = (HERE / "MANIFEST-page.sha256").read_bytes()
    if a.get("approved_by") != "Chad Edward Holland" or a.get("manifest_page_sha256") != hashlib.sha256(b).hexdigest(): raise harness.Refused("the approval is not for these files")
    for line in b.decode().splitlines():
        h, f = line.split("  ", 1)
        if hashlib.sha256((HERE / f).read_bytes()).hexdigest() != h: raise harness.Refused(f"{f} differs from the approved file")
def main(a=None):
    p = argparse.ArgumentParser(); p.add_argument("export"); p.add_argument("--approval", required=True); p.add_argument("--out", default=str(HERE / "runs")); a = p.parse_args(a); out = Path(a.out)
    try:
        approved(a.approval); raw = Path(a.export).read_bytes(); x = json.loads(raw); chats = check(x)
        if any((out / f"claude_{i}").exists() for i in chats): raise harness.Refused("the chats are here already")
        with tempfile.TemporaryDirectory() as t:
            build(chats, t); out.mkdir(exist_ok=True)
            for i in chats: shutil.copytree(Path(t) / f"claude_{i}", out / f"claude_{i}")
        (out / "claude_page.json").write_bytes(raw)
        (out / "claude_preflight.json").write_text(json.dumps({"sees the secret word": False, "answer": x["checks"]["isolation"]["word_answer"], "about the person": x["checks"]["isolation"]["person_answer"], "models": [MODEL], "way": "page"}, indent=1), encoding="utf-8")
    except (harness.Refused, KeyError, TypeError, ValueError) as e: print("REFUSED:", e, file=sys.stderr); return 3
    print("\n".join(f"claude_{i}: {len(m)} messages, {len(a) - len(m)} questions without an answer" for i, (m, a) in chats.items())); return 0
if __name__ == "__main__": sys.exit(main())
