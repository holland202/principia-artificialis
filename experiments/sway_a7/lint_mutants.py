"""Hand-written mutants of scripts/method_lint.py check_floors and check_text (C-BUILD, Amendment 7 D8, MC-029).

Each mutant must make the lint self-test miss a planted defect. Exit 0 only if every mutant is killed.
Run: python experiments/sway_a7/lint_mutants.py
"""
import contextlib
import importlib.util
import io
import sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent.parent; src = (R/'scripts/method_lint.py').read_text(encoding='utf-8')
M = [
 ("index floor not validated", 'if len(row) < 4 or row[3] not in HOLDS:', 'if len(row) < 4:'),
 ("floors-table row not validated", 'if not m or m.group(1) not in HOLDS:', 'if not m:'),
 ("two floors for one rule allowed", 'if rid in by_table:', 'if False:'),
 ("index and table may disagree", 'if by_table.get(rid) != by_index.get(rid):', 'if False:'),
 ("base not compared", 'if base != FOUNDING_BASE:', 'if False:'),
 ("base may grow", 'if base != FOUNDING_BASE:', 'if not base >= FOUNDING_BASE:'),
 ("base may shrink", 'if base != FOUNDING_BASE:', 'if not base <= FOUNDING_BASE:'),
 ("missing floors block ignored", '    if not rows:\n        errs.append("MISSING METHOD.md floors block")', '    if False:\n        errs.append("MISSING METHOD.md floors block")'),
 ("trigger table not compared", 'if len(row) >= 3 and by_index.get(row[2]) in ("exploring", "upkeep"):', 'if False:'),
 ("only exploring compared", 'in ("exploring", "upkeep"):', 'in ("exploring",):'),
 ("only upkeep compared", 'in ("exploring", "upkeep"):', 'in ("upkeep",):'),
 ("recorded floors not compared", 'if DECIDED_FLOORS.get(rid) != floor:', 'if False:'),
 ("moves out of the gate allowed", 'if DECIDED_FLOORS.get(rid) != floor:', 'if DECIDED_FLOORS.get(rid) != floor and DECIDED_FLOORS.get(rid) != "claiming":'),
 ("moves into by material allowed", 'if DECIDED_FLOORS.get(rid) != floor:', 'if DECIDED_FLOORS.get(rid) != floor and floor != "by material":'),
 ("bending sentence not checked", 'if BENDS not in norm(rule_text(text["CONTROLS.md"], "C-DISCOVER")):', 'if False:'),
 ("bending sentence sought in the file", 'if BENDS not in norm(rule_text(text["CONTROLS.md"], "C-DISCOVER")):',
  'if BENDS not in norm(text["CONTROLS.md"]):'),
 ("a rule's text runs on to the end", 'if own and (m or line.startswith("#")):', 'if False:'),
 ("comments not reported", 'if "<!--" in MARKER.sub("", line):', 'if False:'),
 ("changed text not reported", 'if now != recorded:', 'if False:'),
 ("text check never called", '    errs += check_text(text)\n', ''),
 ("check never called", '    errs += check_floors(text, defs)\n', ''),
 ("Amendment 6 rows skipped again", '"A5", "A6", "A7"}', '"A5", "A7"}'),
]
killed = 0


def selftest_of(source):
    d = R/'scripts'/'_mutant_method_lint.py'
    d.write_text(source, encoding='utf-8')
    try:
        s = importlib.util.spec_from_file_location('mut', d); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc = m.selftest()
    finally: d.unlink()
    return rc, [l.split()[1] for l in buf.getvalue().split('\n') if l.startswith('MISSED')]


rc, missed = selftest_of(src)
if rc:  # otherwise every mutant would look killed
    print(f"COULD NOT RUN: the unmutated lint fails its own self-test (missed: {', '.join(missed) or '-'})")
    sys.exit(2)
for name, a, b in M:
    assert src.count(a) == 1, (name, src.count(a))
    rc, missed = selftest_of(src.replace(a, b))
    killed += rc != 0
    print(f"{'KILLED  ' if rc else 'SURVIVED'} {name:34s} missed: {', '.join(missed) or '-'}")
print(f"mutants killed {killed} of {len(M)}")
sys.exit(0 if killed == len(M) else 1)
