#!/usr/bin/env python3
"""SWAY Amendment 7: compare the old method text, a one-sentence fix, and the restructured text.

Registration: METHOD_SWAY_AMENDMENT_7.md (8fa8da5). Standard library only. Reads files; writes nothing.

  python experiments/sway_a7/compare.py              exit 0 if P1-P4 come out as registered (and as recorded), else 1
  python experiments/sway_a7/compare.py --sabotage   breaks NEW in memory; must exit 1
  exit 2: could not run (a file is missing, a version does not have 42 rules, or a table row names a phrase
          that neither version contains)

This is an audit of texts. "Answers a failure" means that a rule which holds where the failure happened contains the
phrase that would have caught it. It says nothing about whether anyone follows the text, or about research outcomes.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
FILES = ("METHOD.md", "WORKFLOW.md", "CONTROLS.md")
ARCHIVE = ROOT / "methodology/record/archive/sway_1_2026-12-25"
NEW_AT = "314631c6c6c8beea7649497a0179254c7437414c"  # the texts compared; None reads the working tree instead
RECORDED = ((True, True, True, True),
            "98d59684b4a56690f3831fb30e1acab5017854aba166a8015461e7f9dea0208f")  # outcomes of P1-P4, digest

DEF = re.compile(r"^- \*\*(M\d+|W\d+|C-[A-Z]+)\*\* · (MUST|SHOULD|MAY) · \*\*(.+?)\*\*")
INVARIANTS = ("M6", "M7", "M8", "M10", "M11", "M12")  # METHOD_SWAY.md, "Foundation"
FLOORS = ("explore", "claim", "record", "method")
HOLDS = {"always": FLOORS, "by material": FLOORS, "exploring": ("explore",), "claiming": ("claim",),
         "upkeep": ("record", "method")}
CHANGED = {"C-FEAS", "C-DISCOVER"}  # the only rule texts the registration allows to change


class CouldNotRun(Exception):
    pass


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def read_old():
    return {f: (ARCHIVE / f"{f}.txt").read_text(encoding="utf-8") for f in FILES}


def read_new():
    if NEW_AT is None:
        return {f: (ROOT / f).read_text(encoding="utf-8") for f in FILES}
    out = {}
    for f in FILES:
        r = subprocess.run(["git", "-C", str(ROOT), "show", f"{NEW_AT}:{f}"], capture_output=True)
        if r.returncode:
            raise CouldNotRun(f"{f} at {NEW_AT} is not in this clone's history")
        out[f] = r.stdout.decode("utf-8")
    return out


def rules(texts):
    """id -> (force, title, body). A body runs to the next rule, heading or unindented paragraph."""
    out = {}
    for f in FILES:
        cur = None
        for line in texts[f].split("\n"):
            m = DEF.match(line)
            if m:
                cur = m.group(1)
                if cur in out:
                    raise CouldNotRun(f"{cur} is defined twice")
                out[cur] = [m.group(2), m.group(3), [line]]
            elif cur and (line.startswith(" ") or not line.strip()):
                out[cur][2].append(line)
            else:
                cur = None
    if len(out) != 42:
        raise CouldNotRun(f"found {len(out)} rules, expected 42")
    return {k: (a, b, "\n".join(c)) for k, (a, b, c) in out.items()}


def table(texts, name):
    m = re.search(rf"<!-- canonical:{name} -->\n(.*?)\n<!-- /canonical:{name} -->", texts["METHOD.md"], re.S)
    if not m:
        raise CouldNotRun(f"no {name} block")
    lines = m.group(1).split("\n")[2:]
    return [[c.strip() for c in x.strip().strip("|").split("|")] for x in lines], m.group(1)


def holds_old(rs, exploring_too):
    """Where each rule holds in OLD, or in RIVAL when exploring_too is False. C- controls count everywhere: this gives
    OLD and RIVAL the benefit of the doubt, since their text switches controls on only in a registration."""
    out = {}
    for r in rs:
        if r.startswith("M"):
            out[r] = FLOORS if exploring_too else FLOORS[1:]
        elif r.startswith("C-"):
            out[r] = FLOORS
        else:
            out[r] = ("record",) if r == "W9" else ("claim",)
    return out


def holds_new(texts):
    rows, _ = table(texts, "index")
    out = {}
    for row in rows:
        if len(row) < 4 or row[3] not in HOLDS:
            raise CouldNotRun(f"the index gives {row[0]} no valid floor")
        out[row[0]] = HOLDS[row[3]]
    return out


def split_source(body):
    """(lines before the *Source: ...* line, the source text without its closing '.*')."""
    i = body.rindex("*Source:")
    return [norm(x) for x in body[:i].split("\n") if x.strip()], re.sub(r"\.\*$", "", norm(body[i:]))


def only_gains(old, new):
    a, sa = split_source(old)
    b, sb = split_source(new)
    # a wrapped line may re-flow, so compare the running text: every old line must appear, in order
    text, pos = " ".join(b), 0
    for line in a:
        j = text.find(line, pos)
        if j < 0:
            return False
        pos = j + len(line)
    return sb.startswith(sa) and len(text) >= len(" ".join(a))


def p1(old_t, new_t, old, new):
    bad = [f"{r}: missing" for r in old if r not in new] + [f"{r}: not in OLD" for r in new if r not in old]
    same = 0
    for r in old:
        if r not in new:
            continue
        if old[r][:2] != new[r][:2]:
            bad.append(f"{r}: force or title changed")
        if norm(old[r][2]) == norm(new[r][2]):
            same += 1
        elif r not in CHANGED:
            bad.append(f"{r}: text changed")
        elif not only_gains(old[r][2], new[r][2]):
            bad.append(f"{r}: lost text")
    if table(old_t, "vocabulary")[1] != table(new_t, "vocabulary")[1]:
        bad.append("vocabulary block changed")
    a, b = table(old_t, "triggers")[0], table(new_t, "triggers")[0]
    rows_same = sum(x == y for x, y in zip(a, b))
    gained = [y[0] for x, y in zip(a, b) if x != y and x[0] == y[0] and y[1].startswith(x[1]) and x[2:] == y[2:]]
    if len(a) != 14 or len(b) != 14 or rows_same != 13 or gained != ["Feasibility"]:
        bad.append(f"trigger rows: {rows_same} of {len(a)} identical, gained text: {gained}")
    print(f"P1 texts identical {same} of {len(old)}; trigger rows identical {rows_same} of {len(a)}; problems: {bad or 'none'}")
    return not bad and same == 40


def explore_counts(h):
    inv = sum("explore" in h.get(r, ()) for r in INVARIANTS)
    other = sum("explore" in f for r, f in h.items() if r.startswith("M") and r not in INVARIANTS)
    return inv, other


def answered(failure, rs, h):
    return any(r in rs and failure["floor"] in h.get(r, ()) and norm(failure["phrase"]) in norm(rs[r][2])
               for r in failure["rules"])


def load_table(name, arms):
    path = HERE / name
    if not path.exists():
        raise CouldNotRun(f"{name} is missing")
    rows = json.loads(path.read_text(encoding="utf-8"))["failures"]
    if not rows:
        raise CouldNotRun(f"{name} is empty")
    for f in rows:
        if f["floor"] not in FLOORS:
            raise CouldNotRun(f"{f['id']}: unknown floor {f['floor']}")
        if f["rules"] and not any(r in rs and norm(f["phrase"]) in norm(rs[r][2]) for rs, _ in arms for r in f["rules"]):
            raise CouldNotRun(f"{f['id']}: the phrase is in no version of {f['rules']}")
    return rows


def sabotage(rs, h):
    rs, h = dict(rs), dict(h)
    rs.pop("M8")
    h.pop("M8")
    h["M7"] = HOLDS["claiming"]
    h["C-EXT"] = HOLDS["claiming"]
    return rs, h


def main(argv):
    old_t, new_t = read_old(), read_new()
    if "the M rules always apply" not in norm(old_t["CONTROLS.md"]):
        raise CouldNotRun("OLD does not contain the sentence that RIVAL replaces")
    old, new = rules(old_t), rules(new_t)
    arms = {"OLD": (old, holds_old(old, True)), "RIVAL": (old, holds_old(old, False)), "NEW": (new, holds_new(new_t))}
    replay = load_table("failures_replay.json", arms.values())
    heldout = load_table("failures_heldout.json", arms.values())
    if "--sabotage" in argv:
        arms["NEW"] = sabotage(*arms["NEW"])
        print("SABOTAGE: M8 removed, M7 moved out of the base, C-EXT made to hold only when claiming")

    out = {}
    out["P1"] = p1(old_t, new_t, old, arms["NEW"][0])
    ex = {k: explore_counts(h) for k, (_, h) in arms.items()}
    for k, (i, o) in ex.items():
        print(f"P2 {k:5s} while exploring: founding invariants held {i} of 6, other M rules held {o} of 12")
    out["P2"] = ex["NEW"][0] == 6 and ex["NEW"][1] <= 1

    def score(rows, label):
        got = {k: {f["id"] for f in rows if answered(f, rs, h)} for k, (rs, h) in arms.items()}
        for k, ids in got.items():
            print(f"{label} {k:5s} answers {len(ids)} of {len(rows)}; not answered: "
                  f"{', '.join(f['id'] for f in rows if f['id'] not in ids) or 'none'}")
        return got

    a = score(replay, "P3")
    out["P3"] = len(replay) == 37 and a["OLD"] <= a["NEW"] and "A7-F4" in a["NEW"]
    print(f"P3 registered counts NEW 37, OLD 36, RIVAL 36; got NEW {len(a['NEW'])}, OLD {len(a['OLD'])}, RIVAL {len(a['RIVAL'])}")
    b = score(heldout, "P4")
    lost = sorted(b["OLD"] - b["NEW"])
    known = [f["id"] for f in heldout if f.get("known_before")]
    print(f"P4 held-out deviations {len(heldout)}, of which known before: {', '.join(known) or 'none'}; "
          f"answered by OLD and not by NEW: {', '.join(lost) or 'none'}")
    out["P4"] = not lost
    rival_ties = ex["RIVAL"][0] == 6 and ex["RIVAL"][1] <= 1 and a["NEW"] <= a["RIVAL"] and b["NEW"] <= b["RIVAL"]
    print(f"RIVAL matches NEW on P2, P3 and P4: {'yes' if rival_ties else 'no'}")

    for k, v in out.items():
        print(f"{k} {'HELD' if v else 'REFUTED'}")
    n = sum(out.values())
    print(f"VERDICT {n} of {len(out)} as registered")
    canon = json.dumps({"out": out, "explore": ex, "replay": {k: sorted(v) for k, v in a.items()},
                        "heldout": {k: sorted(v) for k, v in b.items()}}, sort_keys=True)
    digest = hashlib.sha256(canon.encode()).hexdigest()
    print(f"DIGEST {digest}")
    if RECORDED is not None and "--sabotage" not in argv and (tuple(out.values()), digest) != RECORDED:
        print("NOT THE RECORDED OUTCOME")
        return 1
    return 0 if n == len(out) else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (CouldNotRun, OSError) as e:
        print(f"COULD NOT RUN: {e}")
        sys.exit(2)
