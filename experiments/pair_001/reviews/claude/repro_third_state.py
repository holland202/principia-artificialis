"""DEV_ONLY, no model calls. argv[1] = approved pair_001 folder. Crash points are simulated by exceptions."""
import sys,tempfile,json
from pathlib import Path
from unittest.mock import patch
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
import harness as h, run_claude as r
def mk(d,n):
    c=h.Chat(d); c.new("claude","fake","DEV_ONLY")
    for i in range(n): c.next(); c.add(f"fake answer {i+1}".encode(),0)
    return c
def crash(c,f):
    try:
        with patch.object(c,"write",side_effect=OSError("crash")): f()
    except OSError: pass
def ex(c):
    try: return f"exported {len(c.export()['messages'])}"
    except h.Refused as e: return "REFUSED "+str(e).split("found:")[-1]
def resume(c):
    try:
        with patch.object(r,"call",return_value=(b"fake",["fake-model"])),patch("builtins.print"): return f"rc {r.chat(['x'],c.d)}, {len(c.texts())} messages, verify {c.verify()}"
    except h.Refused as e: return "REFUSED "+str(e)
T=Path(tempfile.mkdtemp())
c=mk(T/"control",12); (c.d/"raw/004.bin").write_bytes(b"x"); print("CONTROL changed answer     :",c.verify())
c=mk(T/"a",12); crash(c,c.next); print("S1 orphan prompt           :",c.verify(),ex(c))
(c.d/"prompts/013.txt").write_bytes(b"unrelated"); print("S1 orphan changed          :",c.verify(),ex(c)); print("S1 after resume            :",resume(c))
c=mk(T/"a2",20); (c.d/"prompts/099.txt").write_bytes(b"junk"); print("S1 extra prompt, full chat :",c.verify(),ex(c))
c=h.Chat(T/"b"); print("S2 full fake run           :",resume(c)); m=c.d/"models.jsonl"
m.write_text(m.read_text().replace("fake-model","other")); print("S2 model names changed     :",c.verify(),ex(c))
m.unlink(); print("S2 model file deleted      :",c.verify(),ex(c))
c=mk(T/"c",12); c.next(); crash(c,lambda:c.add(b"fake 13",0)); print("S3 answer saved, not logged:",c.verify(),"|",ex(c)); print("S3 resume                  :",resume(c))
