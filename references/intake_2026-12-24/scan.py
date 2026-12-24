"""Third trial of the research scan: the same words in alphaXiv and Exa. Registered in REGISTRATION.md at b3247e2.

  python scan.py                 judges hits.json; exit 0 if both services pass their controls
  python scan.py --sabotage      the date screen is off: the outside control gets in, both must fail (exit 1)
  python scan.py --drop          ExpGuard is taken out of the answers: both must fail (exit 1)
  python scan.py --collect DIR   makes hits.json from the raw answers A0.txt ... E3.txt, which are not in the repository

Stdlib only. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
START, END = "2026-11-23", "2026-12-22"
INSIDE, SECOND, OUTSIDE, OUTSIDE_DATE = "2611.32085", "2611.32088", "2611.20488", "2026-11-16"
SERVICES = {"alphaXiv": ("A1", "A2", "A3"), "Exa": ("E1", "E2", "E3")}
ALPHA = re.compile(r"^(\d+)\. \[ID=([^\]]+)\] \*\*(.*?)\*\* \(\S+\)\. Published (\d{4}-\d\d-\d\d)", re.M)
NUMBER = re.compile(r"\b(\d{4}\.\d{4,5})(?:v\d+)?\b")


def collect(folder):
    out = {"sha256_of_the_raw_answers": {}, "queries": {}, "without_an_arxiv_number": {}}
    for q in ("A0", "A1", "A2", "A3", "E1", "E2", "E3"):
        raw = (Path(folder) / (q + ".txt")).read_bytes()
        text, rows, other = raw.decode("utf-8"), [], 0
        if q[0] == "A":
            found = list(ALPHA.finditer(text))
            starts = len(re.findall(r"^\d+\. \[ID=", text, re.M))
            assert found and [int(m.group(1)) for m in found] == list(range(1, starts + 1)), "a result of %s was not understood" % q
            items = [(m.group(2) if NUMBER.fullmatch(m.group(2)) else None, m.group(4), m.group(3)) for m in found]
        else:
            blocks = re.split(r"^Title: ", text, flags=re.M)[1:]
            items = []
            for b in blocks:
                url = re.search(r"^URL: (\S+)", b, re.M).group(1)
                date = re.search(r"^Published: (\d{4}-\d\d-\d\d)", b, re.M)
                n = NUMBER.search(url)
                items.append((n and n.group(1), date and date.group(1), b.splitlines()[0]))
        for number, date, title in items:
            known = next((r for r in rows if r["id"] == number), None)
            if number is None:
                other += 1
            elif known is None:
                rows.append({"id": number, "date": date, "title": title})
            elif date and date != known["date"]:  # D1: a page of a later version carries that version's date; the earliest one counts
                print("  two dates for", number, known["date"], date)
                known["date"] = min(date, known["date"] or date)
        out["queries"][q], out["without_an_arxiv_number"][q] = rows, other
        out["sha256_of_the_raw_answers"][q] = hashlib.sha256(raw).hexdigest()
        print(q, "results", len(items), "| papers", len(rows), "| without an arXiv number", other)
    (HERE / "hits.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def screen(date, off=False):
    if not date:
        return "DEFER"
    return "PASS" if off or START <= date <= END else "OUT"


def judge(off=False, drop=False):
    hits = json.loads((HERE / "hits.json").read_text(encoding="utf-8"))["queries"]
    if drop:
        hits = {q: [r for r in rows if r["id"] != INSIDE] for q, rows in hits.items()}
    where = lambda number, qs: ["%s place %d of %d" % (q, i, len(hits[q])) for q in qs for i, r in enumerate(hits[q], 1) if r["id"] == number]
    good = True
    for name, qs in SERVICES.items():
        seen = {}
        for q in qs:
            tally = {k: sum(screen(r["date"], off) == k for r in hits[q]) for k in ("PASS", "OUT", "DEFER")}
            print("%s: %d papers %s" % (q, len(hits[q]), tally))
            for r in hits[q]:
                seen.setdefault(r["id"], r)
        inside = INSIDE in seen and screen(seen[INSIDE]["date"], off) == "PASS"
        outside = screen(seen.get(OUTSIDE, {"date": OUTSIDE_DATE})["date"], off) == "OUT"
        if name == "alphaXiv":  # these searches carried the dates, so the paper must not come back at all
            outside = outside and OUTSIDE not in seen
        early = sorted(i for i in seen if i[:4] < "2611")
        passed = [r for r in seen.values() if screen(r["date"], off) == "PASS"]
        print("%s: distinct %d, in the window %d, numbered before 2611: %d %s" % (name, len(seen), len(passed), len(early), early))
        print("  ExpGuard returned: %s | BiDE-Mem returned: %s | EVIDENT returned: %s, rejected: %s" % (
            where(INSIDE, qs) or "no", where(SECOND, qs) or "no", where(OUTSIDE, qs) or "no", outside))
        ok = inside and outside
        print("  OUTCOME %s: %s" % (name, "CONTROLS PASS" if ok else "INSTRUMENT FAIL"))
        good &= ok
    a = [r for q in SERVICES["alphaXiv"] for r in hits[q]]
    undated = [r["id"] for r in hits["A0"] if screen(r["date"]) == "OUT"]
    print("A0 (no dates asked for): %d papers, outside the window: %d" % (len(hits["A0"]), len(undated)))
    for t, held in (("T1", bool(where(INSIDE, SERVICES["alphaXiv"]))), ("T2", bool(where(INSIDE, SERVICES["Exa"]))),
                    ("T3", all(r["id"][:4] >= "2611" for r in a)), ("T4", bool(undated))):
        print(t, "HELD" if held else "REFUTED")
    return 0 if good else 1


def listing():
    hits = json.loads((HERE / "hits.json").read_text(encoding="utf-8"))["queries"]
    seen = {}
    for q in sum(SERVICES.values(), ()):
        for r in hits[q]:
            seen.setdefault(r["id"], dict(r, q=[]))["q"].append(q)
    for r in sorted(seen.values(), key=lambda r: (-len(r["q"]), r["id"])):
        if screen(r["date"]) == "PASS":
            print(r["id"], r["date"], ",".join(r["q"]), "|", r["title"])


if __name__ == "__main__":
    if "--collect" in sys.argv:
        collect(sys.argv[sys.argv.index("--collect") + 1])
    elif "--list" in sys.argv:
        listing()
    else:
        sys.exit(judge("--sabotage" in sys.argv, "--drop" in sys.argv))
