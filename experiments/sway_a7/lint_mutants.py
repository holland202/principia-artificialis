"""Hand-written mutants of scripts/method_lint.py check_floors (C-BUILD, Amendment 7 D8).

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
 ("by-material set not compared", 'if material != BY_MATERIAL:', 'if False:'),
 ("by-material set may grow", 'if material != BY_MATERIAL:', 'if not material >= BY_MATERIAL:'),
 ("by-material set may shrink", 'if material != BY_MATERIAL:', 'if not material <= BY_MATERIAL:'),
 ("check never called", '    errs += check_floors(text, defs)\n', ''),
 ("Amendment 6 rows skipped again", '"A5", "A6", "A7"}', '"A5", "A7"}'),
]
killed = 0
for name, a, b in M:
    assert src.count(a) == 1, (name, src.count(a))
    d = R/'scripts'/'_mutant_method_lint.py'
    d.write_text(src.replace(a, b), encoding='utf-8')
    try:
        s = importlib.util.spec_from_file_location('mut', d); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc = m.selftest()
    finally: d.unlink()
    missed = [l.split()[1] for l in buf.getvalue().split('\n') if l.startswith('MISSED')]
    killed += rc != 0
    print(f"{'KILLED  ' if rc else 'SURVIVED'} {name:34s} missed: {', '.join(missed) or '-'}")
print(f"mutants killed {killed} of {len(M)}")
sys.exit(0 if killed == len(M) else 1)
