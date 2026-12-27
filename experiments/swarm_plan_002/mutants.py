"""SWARM-PLAN-002: copies of run.py that were broken by hand (C-BUILD), with mistakes that a tool does not make: the wrong map under the right name, a check
that asks itself. Each has one place changed and is noticed if a test of test_run.py fails. Standard library only, about a minute.

  python experiments/swarm_plan_002/mutants.py      exit 0 only if run.py itself passes and every copy is noticed; kept in results/swarm_plan_002/mutants_2.txt

Twice a review by ChatGPT found a broken copy here that nobody noticed (2026-12-26, #308). Since then tool_mutants.py changes run.py at every place it can reach.
"""
import test_run
from test_run import TEXT, failed, tests

ASKED = "one.pilot.run(there, lot, mode)"
MUTANTS = {
    # found by ChatGPT, unnoticed until then
    "ChatGPT's 1: larger field, 1 slip left out, 0 slips twice": ("for (name, kind, c), part in places.items():", "for (name, kind, c), part in [(q, places[q]) for f, k, c in PLACES for q in [(f, k, 0 if (f, c) == ('large', 1) else c)]]:"),
    "ChatGPT's 2: G1 asks about the scattered maps twice": (ASKED, "one.pilot.run(one.pilot.world(m, 'uniform'), lot, mode)"),
    "ChatGPT's 3: G1 takes anything that is not empty for a yes": ("if pilot != {", "if not pilot and pilot != {"),
    # found by tool_mutants.py, no test noticed them until then: the first two by Cosmic Ray, the others by own_changes()
    'P10: the leader without slips, the others with one': ("(T['large', kind, 1, x] -", "(T['large', kind, 0, x] -"),
    'a digest that comes later in the alphabet passes': ("(held, digest) == RECORDED", "(held, digest) >= RECORDED"),
    'G3a: the last comparison is never looked at': ("for x, name in a if not (number(x)", "for x, name in a[:-1] if not (number(x)"),
    'P10 may be neither held nor refuted': ("for q, answer in outcome.items():\n        if type", "for q, answer in list(outcome.items())[:-1]:\n        if type"),
    'the table says that G1 is fine if another check failed, too': ('for reason in why) else "every', 'for reason in why[:1]) else "every'),
    'G1: a missing walk agrees with a missing answer': (".get(rule, 'no walk')", ".get(rule)"),
    'two numbers with the same map count as two maps': ("seen.add(frozenset(targets))", "seen.add(m)"),
    # G1
    'G1: asks the program itself instead of pilot.run': (ASKED, "one.walk(f, there, lot, rule)"),
    'G1: asks pilot.run about the next map': (ASKED, "one.pilot.run(one.pilot.world(m + 1, one.KINDS[kind]), lot, mode)"),
    'G1: another map, and nobody looks whether it is the same': ("there = one.pilot.world(m, one.KINDS[kind])", "there = targets = one.pilot.world(m, 'uniform')"),
    'G1: with the lots of the next map': (ASKED, "one.pilot.run(there, one.lots(f, m + 1), mode)"),
    'G1: every rule is asked for as avoid': (ASKED, "one.pilot.run(there, lot, 'avoid')"),
    'G1: the maps need not be the same': (" if there == targets else None", ""),
    'G1: looks at Personal only': ("'no walk') for rule in PILOT}", "'no walk') if rule == 'Personal' else pilot[rule] for rule in PILOT}"),
    'G1: compares with the walks at 1 slip': ("walks.get(('small', kind, m, 0), {})", "walks.get(('small', kind, m, 1), {})"),
    'G1: a missing answer passes': ("for (kind, m), pilot in said if pilot != {", "for (kind, m), pilot in said if pilot is not None and pilot != {"),
    'G1: the maps are not checked': ("('G1', [name for name, _ in said]), ", ""),
    # which walks are made
    'walks: with the lots of the next map': ("lot, table = one.lots(f, m), one.slip_lots(f, m)", "lot, table = one.lots(f, m + 1), one.slip_lots(f, m)"),
    'walks: with the slips of the next map': ("lot, table = one.lots(f, m), one.slip_lots(f, m)", "lot, table = one.lots(f, m), one.slip_lots(f, m + 1)"),
    'walks: 5 slips are really 2': ("one.slips_at(table, c)", "one.slips_at(table, 2 if c == 5 else c)"),
    'walks: the lost ones stop after tick 40': ("[80 if a in gone", "[40 if a in gone"),
    'walks: the first half is lost, not a random one': ("Random(30000 + m).sample(range(f.k), f.k // 2)", "range(f.k // 2)"),
    'walks: Team walks like Combine': ("else r, slip, stop) for r in", "else 'Combine' if r == 'Team' else r, slip, stop) for r in"),
    'walks: Follow is always without a nose': ("if sabotage == 'finds' else r,", "if sabotage == 'finds' or r == 'Follow' else r,"),
    'walks: --sabotage slips does nothing': (" or sabotage == 'slips' else", " else"),
    # which comparisons are made
    'counts are not checked': ("if len(x) != COUNTS[q]]", "if False]"),
    'names left out are not noticed': ("Counter(NAMES[q]) - Counter(made)", "Counter()"),
    'names made twice are not noticed': ("Counter(made) - Counter(NAMES[q])", "Counter()"),
    'the names of the walks are not checked': ("('walks', [r[:4] for r in rows]), ", ""),
    'right names over the wrong walks': ("for (name, kind, c), part in places.items():", "for (name, kind, c), part in [(q, places[(*q[:2], 0)] if (q[0], q[2]) == ('large', 1) else p) for q, p in places.items()]:"),
    'G3a: Loner is never looked at, Avoid twice': ("points, error = one.off([v[rule][:2]", "rule = 'Avoid' if rule == 'Loner' else rule; points, error = one.off([v[rule][:2]"),
    'G3b: scattered maps are taken in': ("elif rule in USE and kind == 'patches':", "elif rule in USE:"),
    'G3: the larger field is left out': ("in places.items():\n        f =", "in [q for q in places.items() if q[0][0] == 'small']:\n        f ="),
    # what passes
    'G2: is never asked': ("g2 = one.gate2()", "g2 = True"),
    'G2: a missing answer passes': ("g2 is not True", "g2 is False"),
    'G3a: limit 5 instead of 4': ("0 <= x <= LIMIT)]", "0 <= x <= LIMIT + 1)]"),
    'G3a: not a number passes': ("if not (number(x) and 0 <= x <= LIMIT)]", "if x > LIMIT]"),
    'G3a: only too many finds count, too few pass': ("a.append((abs(points) / error,", "a.append((points / error,"),
    'G3b: the limit itself passes': ("and x > LIMIT)]", "and x >= LIMIT)]"),
    'G3b: not a number passes': ("if not (number(x) and x > LIMIT)]", "if x <= LIMIT]"),
    'G3b: far below the share passes': ("and x > LIMIT)]", "and abs(x) > LIMIT)]"),
    'G3: True is a measurement': ("type(x) is float and isfinite(x)", "isfinite(x)"),
    'G3: infinity is a measurement': ("type(x) is float and isfinite(x)", "type(x) is float and x == x"),
    'a failed check is only reported, judging goes on': ("    if why:\n", "    if False:\n"),
    'an error counts as passed': ("VERDICT UNVERIFIED'); return 1\n\n\ndef registered_run", "VERDICT UNVERIFIED'); return 0\n\n\ndef registered_run"),
    'an error is not caught': ("except Exception as error:", "except KeyError as error:"),
    'a prediction may be neither held nor refuted': ("if type(answer) is not bool:", "if False:"),
    # the verdict
    'P10: bar 1 instead of 2 on patches': ("lead('patches', 'Team', 'Plan', 2)", "lead('patches', 'Team', 'Plan', 1)"),
    'P10: judged at 5 slips instead of 1': ("T['large', kind, 1, x] - T['large', kind, 1, y]", "T['large', kind, 5, x] - T['large', kind, 5, y]"),
    'P10: one marks rule behind is enough': ("and all(lead('scattered'", "and any(lead('scattered'"),
    'P10: either half is enough': ("'Plan', 2) and all(", "'Plan', 2) or all("),
    'totals: the last map is left out': ("for f, k, _, c, v in rows:\n        for r in one.RULES:", "for f, k, _, c, v in rows[:-1]:\n        for r in one.RULES:"),
    'totals: cells visited instead of targets found': ("+ v[r][0]\n    return T", "+ v[r][1]\n    return T"),
    'the walks are not compared with the record': ("(held, digest) == RECORDED and", "held == RECORDED[0] and"),
    'the digest is copied, not calculated': ("hashlib.sha256(raw.encode()).hexdigest(), ground", "RECORDED[1], ground"),
    'what was done with them is not compared': (" and stood_on == GROUND", ""),
    'its fingerprint is copied, not calculated': ("return hashlib.sha256('\\n'.join(sorted(lines)).encode()).hexdigest()", "return GROUND"),
    'exit 0 whatever came out': ("return 0 if same else 1", "return 0"),
    'the exit code gets lost': ("    sys.exit(main())", "    main()"),
    'the printed status is always good': ("'as recorded' if same else 'NOT the recorded outcome'", "'as recorded'"),
    'a sabotaged run overwrites the raw file': ("if save and not sabotage:", "if save:"),
}
# Changes nothing: a lead is a whole number of targets, and the bars are 921.6 and 1,843.2 targets (2% and 4% of 46,080), so no lead ever equals a bar.
SAME = {'P10: a bar is met only if beaten': (">= bar * 46080", "> bar * 46080")}


if __name__ == '__main__':
    own, count = failed(TEXT), len(tests(TEXT)); print('run.py itself:', f'passes all {count} tests' if not own else f'FAILS {own}'); noticed = 0
    for name, (old, new) in MUTANTS.items():
        assert TEXT.count(old) == 1, (name, TEXT.count(old))
        bad = failed(TEXT.replace(old, new), first=True); noticed += bool(bad)
        print(f'  {"noticed   " if bad else "UNNOTICED "} {name}\n             by: {bad[0] if bad else "-"}')
    print(f'noticed {noticed} of {len(MUTANTS)}')
    never_equal = all(bar * 46080 % 100 for bar in (2, 4)); lives = all(TEXT.count(old) == 1 and not failed(TEXT.replace(old, new)) for old, new in SAME.values())
    for name in SAME:
        print(f'  changes nothing: {name}. The bars are {2 * 460.8} and {4 * 460.8:.1f} targets, a lead is a whole number: {never_equal and lives}')
    raise SystemExit(0 if not own and noticed == len(MUTANTS) and never_equal and lives else 1)
