"""Date screen of the 2026-12-23 scan pilot. Reads hits.json, prints counts, both controls and what passes.

python screen.py              exit 0 only if both controls pass
python screen.py --sabotage   turns the date screen off; the outside control must then be let in (exit 1)
"""
import json
import sys
from pathlib import Path

START, END = "2026-11-23", "2026-12-22"
INSIDE, OUTSIDE = "2611.32085", "2611.20488"


def screen(date, off=False):
    if not date:
        return "DEFER"
    return "PASS" if off or START <= date[:10] <= END else "OUT"


def main():
    off = "--sabotage" in sys.argv
    data = json.loads(Path(__file__).with_name("hits.json").read_text(encoding="utf-8"))
    seen = {}
    for q, rows in data["queries"].items():
        tally = {"PASS": 0, "OUT": 0, "DEFER": 0}
        for r in rows:
            tally[screen(r["date"], off)] += 1
            hit = seen.setdefault(r["id"], {**r, "q": []})
            hit["q"].append(q)
            hit["date"] = hit["date"] or r["date"]
        print(q, "returned", len(rows), tally)
    inside = INSIDE in seen
    outside = screen(data["outside_control_date"], off) == "OUT"
    print("inside control returned by a topic query:", inside, seen.get(INSIDE, {}).get("q", []))
    print("outside control returned by a topic query:", OUTSIDE in seen, "| rejected by the screen:", outside)
    kinds = {k: [r for r in seen.values() if screen(r["date"], off) == k] for k in ("PASS", "DEFER", "OUT")}
    print("distinct", len(seen), {k: len(v) for k, v in kinds.items()})
    for k in ("PASS", "DEFER"):
        for r in sorted(kinds[k], key=lambda r: (r["date"] or "", r["id"])):
            print(k, r["date"], r["id"], ",".join(r["q"]), "|", r["title"])
    old = [r["id"] for r in kinds["PASS"] if r["id"][:4] < "2611"]
    print("passed the screen although the arXiv number is from before November 2026:", len(old), sorted(old))
    ok = inside and outside
    print("OUTCOME", "CONTROLS PASS" if ok else "INSTRUMENT FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
