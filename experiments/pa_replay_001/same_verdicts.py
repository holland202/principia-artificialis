"""Do two runs come to the same verdicts? Digests only repeat with the same build of EPANET, so this compares what was concluded.

    python same_verdicts.py REGISTERED.txt NEW.txt     prints both, exit 1 if a verdict differs or is missing
"""
import re
import sys

VERDICT = re.compile(r"^(P\d+|all four)\b(.*?)\b(HELD|REFUTED)\b(.*)$", re.M)


def verdicts(path):
    with open(path, encoding="utf-8") as handle:
        return {m[1]: (m[3], (m[2].strip() + " " + m[4].strip()).strip()) for m in VERDICT.finditer(handle.read())}


def main(registered, new):
    a, b = verdicts(registered), verdicts(new)
    if not a:
        raise SystemExit(f"no verdict found in {registered}")
    different = 0
    for name, (word, detail) in a.items():
        other, seen = b.get(name, ("MISSING", ""))
        different += other != word
        print(f"{name:<9}{word:<8} {detail}\n{'  here:':<9}{other:<8} {seen}{'' if other == word else '   <-- DIFFERENT'}")
    print(f"\n{len(a) - different} of {len(a)} verdicts are the same")
    return int(different > 0)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
