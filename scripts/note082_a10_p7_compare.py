"""note082 Amendment 10, P16-P7: compare ChatGPT's blind examiner report (library/chatgpt/022, kept verbatim in
results/note082/a10/chatgpt_022.md) with library/examiner.py on the committed fixture: exit code and SHA-256 of the
canonical row list, for the base and every control. Prints AGREE n of m; exits 0 only if all agree."""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import examiner as X  # noqa: E402

REPORT = os.path.join(ROOT, "results", "note082", "a10", "chatgpt_022.md")
FIX = os.path.join(ROOT, "results", "note082", "a10", "fixture")


def main():
    report = sys.argv[1] if len(sys.argv) > 1 else REPORT  # library/chatgpt/024 (C4) is passed by path
    body = open(report, encoding="utf-8").read()
    print("P16-P7 comparison: ChatGPT report %s (body sha256 %s) vs library/examiner.py"
          % (os.path.basename(report), hashlib.sha256(body.encode()).hexdigest()))
    theirs = {m.group(1): (int(m.group(2)), m.group(4)) for m in
              re.finditer(r"^\| (base|N\d+[ab]?) \| (\d) \| ([^|]*) \| `([0-9a-f]{64})` \|", body, re.M)}
    names = ["base"] + json.load(open(os.path.join(FIX, "index.json")))["controls"]
    agree = 0
    for n in names:
        c = os.path.join(FIX, "base" if n == "base" else os.path.join("controls", n), "contract.json")
        rows, code, dig = X.Examiner(c).run()
        t = theirs.get(n)
        ok = t is not None and t == (code, dig)
        agree += ok
        print("%-5s claude exit %d %s | chatgpt exit %s %s | %s" % (
            n, code, dig[:16], t[0] if t else "-", t[1][:16] if t else "-", "AGREE" if ok else "DISAGREE"))
    print("AGREE %d of %d (exit code and SHA-256 of the canonical row list)" % (agree, len(names)))
    return 0 if agree == len(names) else 1


if __name__ == "__main__":
    sys.exit(main())
