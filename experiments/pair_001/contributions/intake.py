"""Files a participant's text byte for byte. python contributions/intake.py SLOT FILE"""
import hashlib, sys
from pathlib import Path
SLOTS = {"gemini-009": "gemini/GEMINI-REVIEW-009_PAIR-001.md", "gemini-010": "gemini/GEMINI-REVIEW-010_PAIR-001.md", "objections": "chatgpt/OBJECTIONS-G1-G6.md", "forecasts": "chatgpt/FORECASTS-UNBLINDED.md"}
def take(slot, src, here=Path(__file__).resolve().parent):
    raw, to = Path(src).read_bytes(), here / SLOTS[slot]
    if to.exists(): raise SystemExit(f"REFUSED: {to.name} is here already and is never replaced")
    if not raw.strip(): raise SystemExit("REFUSED: the file is empty")
    to.parent.mkdir(parents=True, exist_ok=True); to.write_bytes(raw); h = hashlib.sha256(raw).hexdigest()
    with (here / "RECEIVED.sha256").open("a") as f: f.write(f"{h}  {SLOTS[slot]}\n")
    return h
if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in SLOTS: sys.exit(__doc__ + "\nSLOT: " + ", ".join(SLOTS))
    print(take(*sys.argv[1:]))
