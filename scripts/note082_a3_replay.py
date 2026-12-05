"""Replay the recorded A3 Crossref shelf evidence offline, including the repeat ingest."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PIN = "3fce2900ada414891094430617e7ea03914a5f85"
ROOT = Path(__file__).resolve().parents[1]
DOIS = ("10.1038/nature14539", "10.1038/nature16961", "10.1038/nature24270")


def recorded(path):
    return subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=ROOT)


def main():
    data = recorded("results/note082/a3/candidates.json")
    candidates = json.loads(data)
    ledger = recorded("library/ledger.jsonl")
    events = [json.loads(line) for line in ledger.splitlines()]
    rows = [line.split() for line in recorded("results/note082/a3/check.txt").decode().splitlines()
            if not line.startswith("Fold matches")]
    print("Offline evidence replay at", PIN)
    print("P1 reads saved crawler output. P3 reads saved disabled-gate decisions.")
    p1 = len(candidates) == 6
    p2 = p3 = len(rows) == 6 and len({row[0] for row in rows}) == 6
    for doi in DOIS:
        pair = [c for c in candidates if c["source"]["ref"] == doi]
        real = [c for c in pair if not c["title"].endswith(" [false control]")]
        p1 &= len(real) == 1 and bool(real[0]["title"].strip())
        for c in real:
            print("P1", doi, c["title"])
        correct_pair = len(real) == 1 and sorted(c["title"] for c in pair) == [
            real[0]["title"], real[0]["title"] + " [false control]"]
        p2 &= correct_pair
        p3 &= correct_pair
        for c in pair:
            q = [e for e in events if e["event"] == "QUARANTINE" and
                 e["entry"]["claim"] == c["claim"] and e["entry"]["kind"] == "reference" and
                 e["entry"]["source"] == c["source"]]
            if len(q) != 1:
                p2 = p3 = False
                continue
            eid = q[0]["id"]
            false = c["title"].endswith(" [false control]")
            want = "REJECT" if false else "ADMIT"
            decisions = [e for e in events if e["id"] == eid and e["event"] in ("ADMIT", "REJECT")]
            p2 &= len(decisions) == 1 and decisions[0]["event"] == want and decisions[0]["twin"] == "FAIL"
            if false:
                p2 &= len(decisions) == 1 and decisions[0].get("reason") == "REJECT_CHECK_FAILED"
                arm = [row[-1] for row in rows if row[:4] == [eid, doi, want, "FAIL"]]
                print("P3 gate off", eid, arm)
                p3 &= arm == ["ADMIT"]
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp / "librarian.py").write_bytes(recorded("library/librarian.py"))
        (tmp / "ledger.jsonl").write_bytes(ledger)
        (tmp / "candidates.json").write_bytes(data)
        run = subprocess.run([sys.executable, "librarian.py", "ingest", "candidates.json", "--by",
                              "ChatGPT (OpenAI Codex, GPT-6)"], cwd=tmp, capture_output=True, text=True)
        print("P4", run.stdout.strip(), "exit", run.returncode)
        p4 = run.returncode == 0 and "candidates 6, new to quarantine 0 " in run.stdout
        p4 &= (tmp / "ledger.jsonl").read_bytes() == ledger
    results = (p1, p2, p3, p4)
    for n, ok in enumerate(results, 1):
        print(f"A3-P{n}", "HELD" if ok else "REFUTED")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
