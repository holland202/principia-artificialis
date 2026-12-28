#!/usr/bin/env python3
"""Does score.py say "cannot be judged" (exit 2) when its data cannot be read? The registration promises it (C-BUILD row).

  python test_load.py       exit 0 only if every case ends as it must
Found by ChatGPT (pa-sway/chatgpt/005): a missing and a malformed archive both ended with exit 1, which also means "another outcome".
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRY = {"tokens": 9, "finished": True, "text": "2 + 2 = 4\nThe answer is 4."}
ROW = {"line": 0, "key": "4", "tries": [TRY, TRY]}


def text(*rows):
    return "".join(json.dumps(r) + "\n" for r in rows).encode()


FILES = {  # name -> (the bytes, or None for no file; the exit)
    "good.jsonl": (text(ROW), 0),
    "good.jsonl.gz": (gzip.compress(text(ROW)), 0),
    "missing.jsonl.gz": (None, 2),
    "brace.jsonl.gz": (gzip.compress(b"{\n"), 2),
    "brace.jsonl": (b"{\n", 2),
    "cut.jsonl.gz": (gzip.compress(text(ROW) * 50)[:-20], 2),
    "damaged.jsonl.gz": (gzip.compress(text(ROW))[:12] + b"\xff" * 30, 2),
    "notgzip.jsonl.gz": (text(ROW), 2),
    "bytes.jsonl": (b"\xff\xfe\x00\n", 2),
    "empty.jsonl": (b"", 2),
    "number.jsonl": (b"7\n", 2),
    "nokey.jsonl": (text({k: v for k, v in ROW.items() if k != "key"}), 2),
    "badkey.jsonl": (text(dict(ROW, key="four")), 2),
    "infinitekey.jsonl": (text(dict(ROW, key="inf")), 2),
    "notries.jsonl": (text({k: v for k, v in ROW.items() if k != "tries"}), 2),
    "notext.jsonl": (text(dict(ROW, tries=[{"tokens": 9, "finished": True}] * 2)), 2),
    "nulltext.jsonl": (text(dict(ROW, tries=[dict(TRY, text=None)] * 2)), 2),
    "tokens.jsonl": (text(dict(ROW, tries=[dict(TRY, tokens="many")] * 2)), 2),
    # readable, but no valid record (found by ChatGPT, pa-sway/chatgpt/006). One bad try among good ones is enough
    "finishedword.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, finished="false")])), 2),
    "finishedone.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, finished=1)])), 2),
    "finishednull.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, finished=None)])), 2),
    "tokensnegative.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, tokens=-9)])), 2),
    "tokensfraction.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, tokens=9.5)])), 2),
    "tokenstrue.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, tokens=True)])), 2),
    "unfinishednotext.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, finished=False, text=None)])), 2),
    "keynumber.jsonl": (text(dict(ROW, key=4)), 2),
    "unfinished.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, finished=False)])), 0),
    "tokenszero.jsonl": (text(dict(ROW, tries=[TRY, dict(TRY, tokens=0)])), 0),
}


def main():
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        there = root / "experiments" / "calc_001"  # its default archive is looked up from here, and is not there
        there.mkdir(parents=True)
        for f in ("arms.py", "score.py"):
            shutil.copy(HERE / f, there / f)
        runs = [("the registered archive is missing", [], 2)]
        for name, (raw, want) in FILES.items():
            if raw is not None:
                (root / name).write_bytes(raw)
            runs.append((name, [str(root / name)], want))
        for name, args, want in runs:
            r = subprocess.run([sys.executable, str(there / "score.py")] + args, capture_output=True, text=True)
            good = r.returncode == want and ("CANNOT BE JUDGED" in r.stdout) == (want == 2) and not r.stderr
            bad += not good
            print(f"{'ok     ' if good else 'DIFFERS'} exit {r.returncode}, wanted {want}  {name}")
        archive = root / "results" / "calc_001"
        archive.mkdir(parents=True)
        for name, raw in (("the registered archive is one brace", b"{\n"), ("the registered archive is another question", text(ROW))):
            (archive / "tries.jsonl.gz").write_bytes(gzip.compress(raw))
            r = subprocess.run([sys.executable, str(there / "score.py")], capture_output=True, text=True)
            good = r.returncode == 2 and "CANNOT BE JUDGED" in r.stdout
            bad += not good
            print(f"{'ok     ' if good else 'DIFFERS'} exit {r.returncode}, wanted 2  {name}")
    print(f"differs: {bad} of {len(runs) + 2}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
