"""Does the gate of SWARM-ADAPT-001 refuse what it must refuse, and does every bar sit where the registration puts it?

  python -B -m unittest -v test_score        in this folder; numpy and a C compiler

The example is walked on small fields that are in neither panel, with other map numbers. These are open checks of the instrument, by its author. No blind cases."""
import contextlib, copy, csv, gzip, hashlib, io, json, shutil, tempfile, unittest, unittest.mock
from fractions import Fraction as F
from pathlib import Path
import panels, score, verify

A = {'A1': (20, 3, 40, 10, 0, 0, 0), 'A2': (24, 4, 48, 23, 4, 5, 10)}
B = {'B1': (22, 4, 40, 20, 2, 5, 10, 5), 'B2': (24, 6, 48, 24, 3, 7, 0, 6), 'B3': (20, 3, 40, 15, 3, 5, 5, 5), 'B4': (20, 8, 24, 16, 2, 7, 0, 3)}
FIRST, MAPS = {'A': 7_000_000, 'B': 7_100_000}, 6
TA = {x: dict(zip(score.SETTING, s), guess=F(1), sign=1) for x, s in A.items()}; TB = {x: dict(zip([*score.SETTING, 'turn'], s)) for x, s in B.items()}

def setUpModule():
    global folder, intact, pins
    folder = Path(tempfile.mkdtemp()); panels.make(folder, A, B, MAPS, FIRST, 2); intact = score.load(folder); pins = {x: hashlib.sha256(score.content(folder / x)).hexdigest() for x in score.PINNED}

def quiet(f, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): return f(*a), out.getvalue()

class Gate(unittest.TestCase):
    def setUp(self): self.d = copy.deepcopy(intact)
    def refused(self, words):
        with self.assertRaises(score.Bad) as x: score.gate(self.d, TA, TB, MAPS, FIRST)
        self.assertIn(words, str(x.exception))
    def row(self, part='b', **want): return next(r for r in self.d[part] if all(r[k] == v for k, v in want.items()))
    def map(self, field='A2', layout='clustered'): return next(m for m in self.d['maps'] if (m['field'], m['layout']) == (field, layout))
    def resign(self, m):
        """Gives a changed map a digest that fits, everywhere, so that only the rule itself can notice."""
        m['sha'] = score.short(','.join(map(str, sorted(c for g in m['parts'] for c in g))))
        for r in self.d['a'] + self.d['b']:
            if (r.get('field') or r['pair']) == m['field'] and r['map'] == m['map'] and r.get('layout', m['layout']) == m['layout']: r['map_sha'] = m['sha']
    def first(self, change, field='B1', layout='clustered'):
        """Changes the first part of one row and signs it again."""
        p = next(p for p in self.d['prefix'] if (p['field'], p['layout']) == (field, layout)); change(p); p['sha'] = score.short(json.dumps([p[z] for z in ('went', 'headed', 'took', 'at', 'centre')])); self.row(pair=field, layout=layout, map=p['map'])['prefix_sha'] = p['sha']

    def test_intact(self): self.assertEqual(len(score.gate(self.d, TA, TB, MAPS, FIRST)), 2 + 8)
    def test_exit_codes(self):
        self.assertEqual(quiet(score.main, folder, (TA, TB), MAPS, FIRST, pins)[0], 0)
        bad = Path(tempfile.mkdtemp())
        for x in folder.iterdir(): (bad / x.name).write_bytes(x.read_bytes())
        lines = (bad / 'raw_b.csv').read_text().splitlines(); (bad / 'raw_b.csv').write_text('\n'.join(lines[:-1]) + '\n'); code, said = quiet(score.main, bad, (TA, TB), MAPS, FIRST, pins)
        self.assertEqual(code, 1); self.assertIn('is missing', said); self.assertNotIn('PANEL', said)
        (bad / 'raw_b.csv').unlink(); self.assertEqual(quiet(score.main, bad, (TA, TB), MAPS, FIRST, pins)[0], 1)
    def test_column_twice(self):
        bad = Path(tempfile.mkdtemp())
        for x in folder.iterdir(): (bad / x.name).write_bytes(x.read_bytes())
        (bad / 'raw_b.csv').write_text((bad / 'raw_b.csv').read_text().replace('delayed_found', 'call_found', 1))
        with self.assertRaisesRegex(score.Bad, 'other columns'): score.load(bad)
    def test_target_twice(self): m = self.map(); m['parts'][0][0] = m['parts'][0][1]; self.resign(m); self.refused('a target twice')
    def test_target_missing(self): m = self.map(); m['parts'][0].pop(); self.resign(m); self.refused('targets, not')
    def test_target_outside_field(self): m = self.map(); m['parts'][0][-1] = 24 * 24; self.resign(m); self.refused('outside the field')
    def test_allocation(self): m = self.map(); m['parts'][-1].append(m['parts'][0].pop()); self.resign(m); self.refused('shared out')
    def test_clump_width(self):
        m = self.map(); at, used = m['centres'][0], {c for g in m['parts'] for c in g}; m['parts'][0][0] = next(c for c in range(576) if c not in used and min(abs(at // 24 - c // 24), 24 - abs(at // 24 - c // 24)) == 3)
        self.resign(m); self.refused('outside its clump')
    def test_another_map(self):
        m = self.map('A1', 'scattered'); used = set(m['parts'][0]); m['parts'][0][0] = next(c for c in range(400) if c not in used); m['parts'][0].sort(); self.resign(m); self.refused('not the map that belongs')
    def test_map_digest(self): self.map()['sha'] = '0' * 16; self.refused('another digest')
    def test_map_of_another_row(self): r = self.row(layout='clustered'); r['map_sha'] = self.map('B2')['sha']; self.refused('not walked on this map')
    def test_row_missing(self): self.d['b'].pop(3); self.refused('is missing')
    def test_row_missing_a(self): self.d['a'].pop(); self.refused('is missing')
    def test_first_part_missing(self): self.d['prefix'].pop(); self.refused('is missing')
    def test_row_twice(self): self.d['b'][3] = copy.deepcopy(self.d['b'][2]); self.refused('there twice')
    def test_row_twice_a(self): self.d['a'].append(copy.deepcopy(self.d['a'][0])); self.refused('there twice')
    def test_number_of_another_field(self): self.d['a'][0]['map'] = FIRST['A'] + 20_000 + MAPS; self.refused('is missing')
    def test_stranger(self): r = copy.deepcopy(self.d['b'][0]); r['map'] += 5000; self.d['b'].append(r); self.refused('does not belong here')
    def test_arm_twice(self):
        for r in self.d['a']: r['call_found'], r['call_calls'] = r['visits_found'], 0
        self.refused('the same arm')
    def test_arm_twice_b(self):
        for z in ('found', 'visits', 'calls'): self.d['b'][0][f'delayed_{z}'] = self.d['b'][0][f'call_{z}']
        self.refused('not every visit')
    def test_same_map_twice(self): a, b = [m for m in self.d['maps'] if m['field'] == 'B2' and m['layout'] == 'scattered'][:2]; b.update(parts=copy.deepcopy(a['parts'])); self.resign(b); self.refused('the same map twice')
    def test_map_of_another_row_a(self): self.d['a'][0]['map_sha'] = self.d['a'][1]['map_sha']; self.refused('not walked on this map')
    def test_visits_a(self): self.d['a'][0]['call_visits'] += 1; self.refused('not every visit')
    def test_first_part_of_another_row(self): self.d['b'][0]['prefix_sha'] = self.d['b'][1]['prefix_sha']; self.refused('belongs to another row')
    def test_steps_missing(self): self.first(lambda p: p.update(went=p['went'][:-1])); self.refused('steps missing')
    def test_steps_unreadable(self): self.first(lambda p: p.update(headed='4' + p['headed'][1:])); self.refused('steps missing')
    def test_impossible_counts(self):
        for z, over in (('H', 'V'), ('J', 'E')):
            with self.subTest(z): self.setUp(); r = self.d['b'][0]; r[z] = r[over] + 1; self.refused('impossible counts at the turn')
    def test_calls_b(self): r = self.d['b'][0]; r['delayed_calls'] = r['delayed_found'] + 1; self.refused('impossible number of calls')
    def test_row_too_short(self):
        bad = Path(tempfile.mkdtemp())
        for x in folder.iterdir(): (bad / x.name).write_bytes(x.read_bytes())
        lines = (bad / 'raw_a.csv').read_text().splitlines(); lines[2] = lines[2].rsplit(',', 1)[0]; (bad / 'raw_a.csv').write_text('\n'.join(lines) + '\n')
        with self.assertRaisesRegex(score.Bad, 'another length'): score.load(bad)
    def test_registration(self):
        text = (Path(score.__file__).resolve().parents[2] / 'docs/SWARM-ADAPT-001_PREREG.md').read_text(encoding='utf-8'); self.assertEqual(tuple(map(len, score.registered(text))), (8, 4))
        with self.assertRaisesRegex(score.Bad, 'eight fields'): score.registered(text.replace('| A3 |', '| Q3 |'))
        with self.assertRaisesRegex(score.Bad, 'cannot read'): score.registered(text.replace('≤ −1 |', '≤ −2 |', 1))
        with unittest.mock.patch.object(score, 'PREREG', '0' * 64): code, said = quiet(score.main, folder); self.assertEqual(code, 1); self.assertIn('the registration was changed', said)
    def test_given(self):
        for part in 'ab':
            with self.subTest(part): self.setUp(); self.d[part][0]['input_sha'] = '0' * 16; self.refused('were given something else')
    def test_setting(self): self.d['b'][0]['slips'] = 3; self.refused('another setting')
    def test_turn(self): self.d['b'][0]['turn'] += 1; self.refused('another turn')
    def test_counts(self):
        for z in ('V', 'H', 'E', 'J'):
            with self.subTest(z): self.setUp(); r = next(r for r in self.d['b'] if r['H'] < r['V'] and r['J'] < r['E']); r[z] += 1; self.refused('counts at the turn are')
    def test_found(self):
        for part, z, x in (('a', 'call_found', 99), ('a', 'visits_found', -1), ('b', 'plan_found', 99), ('b', 'delayed_found', -1)):
            with self.subTest(z): self.setUp(); self.d[part][0][z] = x; self.refused('impossible number of finds')
    def test_calls(self): r = self.row('a'); r['call_calls'] = r['call_found'] + 1; self.refused('impossible number of calls')
    def test_plan_that_talks(self): self.d['b'][0]['plan_calls'] = 1; self.refused('the plan sends nothing')
    def test_visits(self): self.d['b'][0]['call_visits'] -= 1; self.refused('not every visit')
    def test_cue_flipped(self): r = self.d['b'][0]; r['cue'] = 1 - r['cue']; self.refused('against its own rule')
    def test_chosen_branch(self): r = next(r for r in self.d['b'] if r['delayed_found'] != r['plan_found']); r['cue_found'] = r['plan_found' if r['cue'] else 'delayed_found']; self.refused('not the branch')
    def test_reports_not_charged(self): r = self.row(cue=0); r['cue_reports'] = 0; self.refused('not charged')
    def test_decision_not_charged(self): r = self.row(cue=0); r['cue_decisions'] = 0; self.refused('not charged')
    def test_report_entries(self): self.d['b'][0]['report_cells'] -= 1; self.refused('other entries')
    def test_first_part_changed(self): p = self.d['prefix'][0]; p['went'] = str((int(p['went'][0]) + 1) % 4) + p['went'][1:]; self.refused('was changed')
    def test_first_part_changed_and_signed(self): self.first(lambda p: p.update(went=p['went'][:-1] + str((int(p['went'][-1]) + 1) % 4), took=[x for x in p['took'] if x != [5, 3]])); self.refused('stand somewhere else')
    def test_find_outside_the_map(self): self.first(lambda p: p['took'].append([5, 0])); self.refused('other finds')
    def test_position(self): self.first(lambda p: p['at'].__setitem__(0, (p['at'][0] + 1) % 484)); self.refused('stand somewhere else')
    def test_start_cell(self): self.first(lambda p: p.update(centre=1 - p['centre'])); self.refused('start cell')
    def test_layouts_walked_differently(self): self.first(lambda p: p.update(headed=str((int(p['headed'][0]) + 1) % 4) + p['headed'][1:])); self.refused('differently on the two layouts')

def damaged(name, change):
    """A copy of the example with one file changed."""
    bad = Path(tempfile.mkdtemp()) / 'copy'; shutil.copytree(folder, bad); (bad / name).write_bytes(change((bad / name).read_bytes())); return bad
def more_finds(data):
    """One find more in a branch and in the cue arm that took it: everything still fits together."""
    rows = list(csv.DictReader(io.StringIO(data.decode()))); r = next(r for r in rows if int(r['plan_found']) < int(r['targets']) and r['cue'] == '0'); r['plan_found'] = r['cue_found'] = str(int(r['plan_found']) + 1)
    out = io.StringIO(); w = csv.DictWriter(out, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows); return out.getvalue().encode()
def unpacked(change): return lambda data: gzip.compress(change(gzip.decompress(data)))

class Evidence(unittest.TestCase):
    """ChatGPT's audit: numbers that fit together are not yet the numbers of the run."""
    def refusal(self, f, *a):
        """Refusing means saying so and returning 1. A crash is not a refusal."""
        try: return quiet(f, *a)
        except Exception as x: self.fail(f'{type(x).__name__} got out')
    judge = staticmethod(lambda f: score.main(f, (TA, TB), MAPS, FIRST, pins)); walk = staticmethod(lambda f: panels.make(f, A, B, MAPS, FIRST, 2))
    def test_the_gate_alone_cannot_see_it(self): self.assertEqual(len(score.gate(score.load(damaged('raw_b.csv', more_finds)), TA, TB, MAPS, FIRST)), 10)
    def test_scorer_takes_only_its_files(self):
        for name, change in (('raw_b.csv', more_finds), ('maps.jsonl.gz', unpacked(lambda x: x[:-1])), ('prefix.jsonl.gz', unpacked(lambda x: x + b'\n'))):
            with self.subTest(name): code, said = quiet(self.judge, damaged(name, change)); self.assertEqual(code, 1); self.assertNotIn('PANEL', said); self.assertIn('GATE: FAIL', said)
        code, said = quiet(self.judge, damaged('raw_b.csv', more_finds)); self.assertIn('raw_b.csv: not the file of the registered run', said)
    def test_scorer_knows_its_files_by_itself(self): code, said = quiet(score.main, folder, (TA, TB), MAPS, FIRST); self.assertEqual(code, 1); self.assertIn('not the file of the registered run', said)
    def test_packed_again_is_the_same(self): self.assertEqual(quiet(self.judge, damaged('maps.jsonl.gz', lambda x: gzip.compress(gzip.decompress(x), 1)))[0], 0)
    def test_broken_packing(self):
        for spot in range(12, 200, 7):
            def flip(x): x = bytearray(x); x[spot] ^= 255; return bytes(x)
            code, said = self.refusal(self.judge, damaged('maps.jsonl.gz', flip)); self.assertEqual(code, 1); self.assertIn('GATE: FAIL', said)
    def door(self, stored, told=True):
        with unittest.mock.patch.object(verify, 'told') as t: got = quiet(verify.main, stored, self.walk, self.judge); self.assertEqual(t.called, told and 'not what' not in got[1]); return got
    def test_front_door(self): code, said = self.door(folder); self.assertEqual(code, 0); self.assertIn('FRONT DOOR', said); self.assertIn('PANEL B', said)
    def test_front_door_walks(self):
        for name, change, line in (('raw_b.csv', more_finds, None), ('raw_a.csv', lambda x: x.replace(b'A1', b'A2', 1), 2), ('raw_a.csv', lambda x: x + b'more\n', 14), ('maps.jsonl.gz', unpacked(lambda x: x.replace(b'scattered', b'clustered', 1)), 1), ('prefix.jsonl.gz', unpacked(lambda x: x[:-9]), 48)):
            with self.subTest(name + str(line)):
                code, said = self.door(damaged(name, change)); self.assertEqual(code, 1); self.assertNotIn('PANEL', said); self.assertNotIn('FRONT DOOR', said); self.assertIn(f'{name}: from line {line or ""}', said); self.assertIn('not what the programs give', said)
    def test_front_door_passes_the_verdict_on(self):
        with unittest.mock.patch.object(verify, 'told'): self.assertEqual(quiet(verify.main, folder, self.walk, lambda f: 1)[0], 1)
    def test_front_door_wants_the_frozen_programs(self):
        with unittest.mock.patch.dict(panels.FROZEN, {'experiments/swarm_adapt_001/room.c': '0' * 64}): code, said = self.door(folder, told=False); self.assertEqual(code, 1); self.assertIn('room.c is not the frozen file', said)
    def test_front_door_stops_with_the_walk(self):
        def stop(f): raise panels.Stop('map 1: something else')
        with unittest.mock.patch.object(verify, 'told'): code, said = self.refusal(verify.main, folder, stop, self.judge); self.assertEqual(code, 1); self.assertIn('map 1: something else', said)
    def test_what_is_written_about_the_run(self):
        stored = Path(verify.ROOT) / 'results/swarm_adapt_001/registered'; verify.told(stored); bad = Path(tempfile.mkdtemp())
        for x in ('run.txt', 'score.txt'): shutil.copy(stored / x, bad)
        verify.told(bad); text = (bad / 'run.txt').read_text(); (bad / 'run.txt').write_text(text.replace(score.PINNED['raw_b.csv'], '0' * 64))
        with self.assertRaisesRegex(score.Bad, 'does not name this raw_b.csv'): verify.told(bad)
        (bad / 'run.txt').write_text(text); (bad / 'score.txt').write_text((bad / 'score.txt').read_text().replace('REFUTED', 'HELD', 1))
        with self.assertRaisesRegex(score.Bad, 'another output'): verify.told(bad)

class Cue(unittest.TestCase):
    """A straight line of 12 cells with three finds in a row leaves exactly 1.5 pairs: 2 - 11 x 6 / (12 x 11). Exactly 1.5 is not more than 1.5."""
    s = dict(side=20, walkers=1, ticks=88, targets=4, clumps=0, width=0, slips=0, turn=11)
    def made(self, targets, cue):
        at, k = 10 * 20 + 10, 1; cells = [10 * 20 + (10 + q) % 20 for q in range(12)]; took = [[q, 0] for q, c in enumerate(cells) if c in targets and q]; p = dict(went='2' * 11, headed='2' * 11, took=took, at=[cells[-1]], centre=int(at in targets)); p['sha'] = score.short(json.dumps([p[z] for z in ('went', 'headed', 'took', 'at', 'centre')]))
        V, H, E, J = 12, len(took) + p['centre'], 11, sum(a in targets and b in targets for a, b in zip(cells, cells[1:])); found = 4
        r = dict(pair='B0', layout='scattered', map=1, **{x: self.s[x] for x in score.SETTING}, turn=11, map_sha='m', input_sha=score.given(self.s, targets, 1), prefix_sha=p['sha'], V=V, H=H, E=E, J=J, cue=cue, plan_found=found, plan_visits=0, plan_calls=0, call_found=found, call_visits=88, call_calls=0, delayed_found=found, delayed_visits=77, delayed_calls=0,
                 cue_found=found, cue_visits=77 * cue, cue_calls=0, cue_reports=1, cue_decisions=1, report_cells=12, report_hits=H); return r, self.s, dict(sha='m'), targets, p
    def test_equality_stays(self):
        line = {10 * 20 + 12, 10 * 20 + 13, 10 * 20 + 14, 0}; r = self.made(line, 0); self.assertEqual((r[0]['V'], r[0]['H'], r[0]['E'], r[0]['J']), (12, 3, 11, 2)); self.assertEqual(F(2) - F(11 * 6, 12 * 11), F(3, 2)); score.check_b(*r)
    def test_equality_turned_is_refused(self):
        with self.assertRaisesRegex(score.Bad, 'against its own rule'): score.check_b(*self.made({10 * 20 + 12, 10 * 20 + 13, 10 * 20 + 14, 0}, 1))
    def test_one_pair_more_turns(self):
        line = {10 * 20 + 12, 10 * 20 + 13, 10 * 20 + 14, 10 * 20 + 15}; score.check_b(*self.made(line, 1))
        with self.assertRaisesRegex(score.Bad, 'against its own rule'): score.check_b(*self.made(line, 0))
    def test_runner_and_scorer_agree(self):
        for V in range(0, 40):
            for H in range(0, 12):
                for E in range(0, 45, 3):
                    for J in range(0, 9): self.assertEqual(panels.turns(V, H, E, J), score.turns(V, H, E, J)); z = V > 1 and H > 1 and E > 0 and F(J) - F(E * H * (H - 1), V * (V - 1)) > F(3, 2); self.assertEqual(score.turns(V, H, E, J), z)

class Bars(unittest.TestCase):
    def test_statistics(self): m, z = score.stats([3, 1, 2, 2], 50); self.assertEqual((m, z), (F(4), F(2, 3) / 4 * 4))        # mean 2 of 50 is 4 points; variance 2/3 targets, over 4 maps, one target is 2 points
    def test_bands(self):
        m, z = F(1, 2), F(1, 4); self.assertTrue(score.at_least(m, z, -1)); self.assertFalse(score.at_least(m, z, F(-99, 100))); self.assertFalse(score.over(m, z, -1)); self.assertTrue(score.over(m, z, F(-101, 100)))
        self.assertTrue(score.at_most(m, z, 2)); self.assertFalse(score.at_most(m, z, F(199, 100)))
    def test_panel_a(self):
        for sign in (1, -1):
            self.assertTrue(score.held_a(F(sign), F(1, 10), sign)); self.assertFalse(score.held_a(F(99 * sign, 100), F(0), sign)); self.assertFalse(score.held_a(F(-2 * sign), F(0), sign)); self.assertFalse(score.held_a(F(sign), F(1, 9), sign))
        self.assertEqual(score.why_a(F(-2), F(0), 1), 'the other way round'); self.assertEqual(score.why_a(F(1, 2), F(0), 1), 'too small'); self.assertEqual(score.why_a(F(2), F(1), 1), 'not clear of zero')

class Verdicts(unittest.TestCase):
    """100 invented maps per layout with 100 targets, so one target in every map is one point. All bars hold, then one thing changes at a time."""
    def panel(self, **change):
        # per pair and layout: how many of the 100 maps turn, what turning gives there, what it would give on the others
        plan = {**{(f'B{j}', 'clustered'): (50, 4, 0) for j in (1, 2, 3)}, **{(f'B{j}', 'scattered'): (0, 0, -2) for j in (1, 2, 3)}, ('B4', 'clustered'): (0, 0, 0), ('B4', 'scattered'): (0, 0, 0)}
        plan.update({(k[:2], {'c': 'clustered', 's': 'scattered'}[k[2]]): x for k, x in change.items()}); zero = dict(call_found=40, call_visits=0, call_calls=0, delayed_visits=0, delayed_calls=0, cue_visits=0, cue_calls=0, cue_reports=0, cue_decisions=0, report_cells=0, report_hits=0)
        out = {k: [dict(zero, plan_found=40, delayed_found=40 + (yes if q < n else no), cue=int(q < n), cue_found=40 + (yes if q < n else 0)) for q in range(100)] for k, (n, yes, no) in plan.items()}
        signs = dict(zip(score.registered((Path(score.__file__).resolve().parents[2] / 'docs/SWARM-ADAPT-001_PREREG.md').read_text(encoding='utf-8'))[0], self.signs)); a = {x: dict(side=1, targets=100, clumps=0, guess=F(0), sign=s) for x, (s, _) in signs.items()}
        out.update({(x, 'scattered'): [dict(visits_found=40, call_found=40 + g, call_calls=0)] * 100 for x, (_, g) in signs.items()}); return quiet(score.judge, out, a, {f'B{j}': dict(targets=100) for j in range(1, 5)})[0]
    signs = [(-1, -1)] * 4 + [(1, 1)] * 4
    def test_everything_holds(self): self.assertTrue(all(self.panel().values()))
    def test_a9(self):
        for signs, want in (([(-1, -1)] * 3 + [(-1, 0)] + [(1, 1)] * 3 + [(1, 0)], True), ([(-1, -1)] * 2 + [(-1, 0)] * 2 + [(1, 1)] * 4, False), ([(-1, -1)] * 3 + [(-1, 0)] + [(1, 1)] * 2 + [(1, 0)] * 2, False)):
            self.signs = signs; v = self.panel(); self.assertEqual(v['A9'], want); self.assertEqual([v[f'A{j}'] for j in range(1, 9)], [bool(g) for _, g in signs])
    def off(self, v, *names): self.assertEqual({k for k, x in v.items() if not x}, set(names))
    def test_one_weak_field(self): self.off(self.panel(B1c=(24, 4, 0)), 'B-P1')
    def test_unsteady_gain(self): self.off(self.panel(B1c=(5, 30, 0)), 'B-P1')                                                                      # 1.5 points, not clear of zero
    def test_random_turns_nearly_as_good(self): self.off(self.panel(B1c=(20, 4, 0)), 'B-P1', 'B-C', 'FOLLOW-UP')                                   # 0.46 points over random turns
    def test_turning_too_rarely(self): self.off(self.panel(B1c=(19, 10, 0))); self.off(self.panel(B1c=(19, 10, 0), B2c=(19, 10, 0)), 'B-D', 'FOLLOW-UP')
    def test_two_weak_fields(self): self.off(self.panel(B1c=(24, 4, 0), B2c=(24, 4, 0)), 'B-P1', 'B-P2', 'FOLLOW-UP')      # 0.48 points, 0.54 over random turns
    def test_loss_on_scattered(self):
        self.off(self.panel(B3s=(10, -12, -2)), 'B-S3', 'FOLLOW-UP'); self.off(self.panel(B3s=(10, -9, -2)), 'B-S3', 'FOLLOW-UP')                  # -1.2, and -0.9 that is not clear of -1
    def test_turns_on_scattered(self): self.off(self.panel(B4s=(10, 0, 0))); self.off(self.panel(B4s=(11, 0, 0)), 'B-D', 'FOLLOW-UP')
    def test_no_better_than_random(self): self.off(self.panel(B1c=(50, 4, 4), B1s=(0, 0, 4), B2c=(50, 4, 4), B2s=(0, 0, 4)), 'B-C', 'FOLLOW-UP')
    def test_harm_in_the_crowd(self): self.off(self.panel(B4c=(50, -4, 0)), 'FOLLOW-UP')
    def test_gain_in_the_crowd(self): self.off(self.panel(B4c=(50, 4, 0)), 'B-P4')

if __name__ == '__main__': unittest.main()
