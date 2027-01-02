"""DEV_ONLY, no model calls. Run with approved pair_001 path as argv[1]."""
import json
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import harness, rubric, score, run_claude

def start(d, ai="chatgpt", n=12):
    c = harness.Chat(d)
    c.new(ai, "synthetic", "DEV_ONLY")
    for i in range(n):
        c.next()
        c.add(f"synthetic message {i+1} \N{EM DASH} ".encode(), 0)
    return c

def record(name, result):
    print(f"{name}: {json.dumps(result, ensure_ascii=False, sort_keys=True)}")

with tempfile.TemporaryDirectory() as root:
    d = Path(root)
    # Original finding 1: absent/short chats cannot settle verdicts, unknown reader rejected.
    dummy = {c: {"messages": []} for c in rubric.CHATS}
    record("C12 empty/no sheets", rubric.combine([], dummy)["v1 rule, first reader alone"])
    c = start(d/"claude_1", "claude")
    no = {"P5": {"answer":"NO"}, "P6":{"answer":"NO"}}
    record("C13 unknown spelling refused", rubric.check({"role":"first","reader":"OpenAI","codes":{"claude_1":no}}, {"claude_1":c.export()}))
    # Original finding 2: identical run id, with a copied directory.
    a = start(d/"a"); b = start(d/"b")
    shutil.copytree(a.d, d/"a_copy")
    try:
        score.report([a.d,d/"a_copy",b.d])
    except SystemExit as exc:
        record("C14 duplicate run refused", str(exc))
    # Original finding 3: independently tamper with raw bytes.
    c = start(d/"changed")
    (c.d/"raw/004.bin").write_bytes(b"synthetic corruption")
    record("C15 changed raw rejected", c.verify())
    try:
        c.export()
    except harness.Refused as exc:
        record("C15 export refused", str(exc))
    # C16: corruption even with a rebuilt hash chain.
    c = start(d/"forged"); out = []
    for e in c.events():
        if e["event"] == "message" and e["n"] == 2:
            e["speaker"] = "A"; e["tool_calls"] = 1
        e["prev"] = harness.sha(out[-1]) if out else ""
        out.append(json.dumps(e, ensure_ascii=False, sort_keys=True).encode())
    c.log.write_bytes(b"\n".join(out)+b"\n")
    record("C16 forged role/tool metadata rejected", c.verify())
    # C17: round-trip a valid blinded second sheet; partial coverage cannot be full.
    c = start(d/"claude_2", "claude")
    chats = {"claude_2":c.export()}
    packs,key,tell = rubric.blind(chats)
    blinded = {"role":"second","reader":"gemini","codes":{next(iter(key)):no}}
    named = rubric.unblind(blinded,key)
    first = {"role":"first","reader":"chatgpt","codes":{"claude_2":no}}
    record("C17 unblind", named["codes"])
    record("C17 partial second reader", rubric.combine([first,named],chats)["with the second reader"])
    # C18: a one-word quote of a long message is invalid.
    badquote = {"role":"first","reader":"chatgpt","codes":{"claude_2":{"P5":{"answer":"YES","quotes":[{"n":1,"text":"synthetic"}]},"P6":{"answer":"NO"}}}}
    record("C18 short quote of a longer message refused", rubric.check(badquote,chats))
    # New storage issue: simulate interruption after prompt file writes, before log append.
    c = start(d/"prompt_interrupted")
    try:
        with patch.object(c,"write",side_effect=OSError("DEV_ONLY simulated interruption")):
            c.next()
    except OSError:
        pass
    p = c.d/"prompts/013.txt"
    record("NEW orphan prompt created by interrupted write", {"exists":p.exists(),"logged":any(e["event"]=="prompt" and e["n"]==13 for e in c.events()),"verify":c.verify(),"exported_messages":len(c.export()["messages"])})
    p.write_bytes(b"unlogged synthetic prompt changed")
    record("NEW orphan prompt changed without detection", {"verify":c.verify(),"exported_messages":len(c.export()["messages"])})
    # C19 independent synthetic runner: model log is written outside the hash chain.
    c = harness.Chat(d/"claude_metadata")
    with patch.object(run_claude,"call",return_value=(b"synthetic only",["synthetic-model"])):
        rc=run_claude.chat(["unused-fake"],c.d)
    model_file=c.d/"models.jsonl"
    record("C19 synthetic runner status", {"rc":rc,"messages":len(c.export()["messages"]),"model_rows":len(model_file.read_text().splitlines()),"verify":c.verify()})
    model_file.unlink()
    record("NEW C19 entire model record removed undetected", {"verify":c.verify(),"exported_messages":len(c.export()["messages"])})
