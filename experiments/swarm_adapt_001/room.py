"""SWARM-ADAPT-001: how much room does a switch from the plan to Call really have? EXPLORATORY: nothing here is a finding (METHOD.md M7).

  python experiments/swarm_adapt_001/room.py > results/swarm_adapt_001/room.txt      numpy and a C compiler, a few minutes

Why: explore.py ends with "+4.52 over always the plan". ChatGPT pointed out on #314 that this compares whole runs in hindsight. A group has to walk part of
the plan before it can notice anything, and that part is gone. So here every walker walks the plan up to a fixed tick and then follows Call.
The cue is left out on purpose: the last lines say what a PERFECT cue could gain, one that is always right about the kind of field and costs nothing.
A real cue can only do worse. The eight settings are the old ones. Grok's fields are not touched.

Guesses, written and committed before the first run:
m. On patches with 8 walkers, turning at 1/8 of the time keeps at least two thirds of Call's lead over the plan.
n. Turning at half time keeps less than one third of it.
o. On scattered maps turning costs points in every setting and at every tick.
p. A perfect cue at 1/4 of the time gains between 1.5 and 3.5 points on average over the eight settings.
q. Telling visits from the first tick instead of from the turn on is worth less than 1 point.
What would sink the switch: a perfect cue at 1/4 of the time gains less than 1 point.
Came out (results/swarm_adapt_001/room.txt, first part): m, n, o and p held; q did not at half time (1.17). A perfect cue at 1/4 gains 2.56.

Second part, added after that run: does ChatGPT's own proposal for a cue get any of this? Among the cells visited so far, count the neighbouring pairs with a find
in both, and subtract what chance would give if the targets lay scattered: E x H(H-1) / (V(V-1)). Turn if more than a limit is left. The limit is picked on the
first 2,000 maps of each setting, the same for all settings, and judged once on the other 2,000. Control: the same number of turns, dealt out at random among
scattered and clumped maps of the same size. Not counted: the one report per walker that such a cue needs. This is the last question of this exploration.
Guesses, committed before the run:
r. At 1/4 of the time the cue gains between 0.5 and 1.5 points on average over the plan.
s. There it turns on fewer than 1 in 10 scattered maps and on more than 4 in 10 clumped ones.
t. The same turns dealt out at random lose against the plan.
u. At 1/8 of the time it gains less than at 1/4.
What would sink this cue: less than 0.5 points at every tick."""
import ctypes, os, subprocess, sys, tempfile
from multiprocessing import Pool
from pathlib import Path
from random import Random
import numpy as np
import explore as e

so = os.environ.get('SWARM_ROOM_SO') or os.path.join(tempfile.mkdtemp(), 'room.so')
if 'SWARM_ROOM_SO' not in os.environ:
    subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-shared', '-fPIC', '-o', so, str(Path(__file__).resolve().parent / 'room.c')], check=True); os.environ['SWARM_ROOM_SO'] = so
lib = ctypes.CDLL(so); FIRST, MAPS = 1700000, 4000; PARTS = (0, 1/8, 1/4, 3/8, 1/2, 3/4, 1)

def job(a):
    (name, kind, c), numbers, arms = a; f = e.fld(name); N = len(numbers); lib.field(f.n)
    targets, lot, slip = np.zeros((N, f.n ** 2), np.uint8), np.zeros((N, f.ticks * f.k)), np.zeros((N, f.ticks * f.k), np.int8) if c else None
    for q, m in enumerate(numbers):
        targets[q, list(e.world(f, m, kind))] = 1; lot[q] = np.array(e.plan.lots(f, m)).ravel()
        if c: slip[q] = np.array(e.plan.slips_at(e.plan.slip_lots(f, m), c)).ravel()
    turn, early = (np.array(x, np.int32) for x in zip(*[(round(p * f.ticks), v) for p, v in arms])); out = np.zeros((N, len(arms), 6), np.int32); p = lambda x: None if x is None else x.ctypes.data_as(ctypes.c_void_p)
    lib.batch(p(targets), p(lot), p(slip), N, f.k, f.ticks, p(turn), p(early), len(arms), p(out)); return out

def again(f, targets, lot, slip, turn, early):
    """The same walk written a second time, slowly: the plan first, then Call."""
    k, D = f.k, f.apart; pos, told = [f.start] * k, [f.start] * k; own, group, going, item = [{f.start: 0} for _ in range(k)], {f.start: 0}, [None] * k, [1] * k; left, finds, found, sent, seen, report = set(targets), [], 0, 0, {f.start}, (0, 0, 0, 0)
    if f.start in left: left.remove(f.start); found = 1; finds.append((0, f.start, None, None))
    for t in range(1, len(lot) + 1):
        moves = []
        for a in range(k):
            here = f.next[pos[a]]
            if t <= turn:
                while item[a] < f.ticks and f.way[a][item[a]] in own[a]: item[a] += 1
                d = min(range(4), key=lambda q: D(here[q], f.way[a][item[a]]))
            else:
                free = not any(D(pos[a], told[b]) <= 4 for b in range(k) if b != a); smell = [0] * 4
                for when, cell, finder, guest in finds:
                    reach = 0 if t - when > 20 else 8 if finder in (None, a) else 12 if guest == a and free else 0
                    if reach: smell = [s + max(0, reach + 1 - D(here[q], cell)) for q, s in enumerate(smell)]
                o = [q for q in range(4) if t - own[a].get(here[q], -999) > 20] or [0, 1, 2, 3]
                o = [q for q in o if t - max(group.get(here[q], -999), own[a].get(here[q], -999)) > 20] or o; top, u = max(smell[q] for q in o), lot[t - 1][a]
                if top: o = [q for q in o if smell[q] == top]; d = o[int(u * len(o))]
                elif len(o) > 1 and going[a] in o: d = going[a] if u < .9 else o[int((u - .9) / (1 - .9) * len(o))]
                else: d = o[int(u * len(o))]
            going[a] = d; moves.append(here[(d + slip[t - 1][a]) % 4 if slip else d])
        pos = moves
        for a in range(k):
            own[a][pos[a]] = t; seen.add(pos[a])
            if early or t > turn: group[pos[a]] = t; told[a] = pos[a]; sent += 1
        for a in range(k):
            if pos[a] in left:
                left.remove(pos[a]); found += 1; call = t > turn and any(t - w <= 20 and who in (a, None) and D(c, pos[a]) <= 4 for w, c, who, _ in finds); sent += call
                finds.append((t, pos[a], a, min((b for b in range(k) if b != a), key=lambda b: (D(pos[a], told[b]), b)) if call else None))
        if t == turn:
            hits = set(targets) - left; pairs = [(i, j) for i in seen for j in seen if i < j and D(i, j) == 1]; report = len(seen), found, len(pairs), sum(i in hits and j in hits for i, j in pairs)
    return found, sent, *report

def main():
    ARMS = [(p, v) for v in (0, 1) for p in PARTS]; O, same, slow = [], 0, 0
    for s in e.SETTINGS:
        numbers = range(FIRST, FIRST + MAPS); o = np.concatenate(list(pool.imap(job, [(s, numbers[i:i + 64], ARMS) for i in range(0, MAPS, 64)]))); O.append(o)
        x = e.play(s, numbers, [e.rule(visits=1, mine=8, **e.CALL), e.rule(plan=1, mine=-1)]); same += (o[:, 0, 0] == x[:, 0, 0]).sum() + (o[:, 0, 1] == x[:, 0, 2] + x[:, 0, 4]).sum() + (o[:, 6, 0] == x[:, 1, 0]).sum()
        f = e.fld(s[0])
        for q, m in enumerate(numbers[:20]):
            for z, (p, v) in enumerate(ARMS): slow += again(f, e.world(f, m, s[1]), e.plan.lots(f, m), e.plan.slips_at(e.plan.slip_lots(f, m), s[2]), round(p * f.ticks), v) == tuple(map(int, o[q, z]))
    print(f'CHECKS\n   turn at 0 against Call (targets, messages) and turn at the end against the plan, both from explore.c: {same} of {3 * 8 * MAPS} the same\n   the same walks written a second time: {slow} of {8 * 20 * len(ARMS)} the same'); assert same == 24 * MAPS and slow == 160 * len(ARMS)
    O = np.array(O).astype(float); F = O[:, :, :, 0].mean(1) * e.ONE[:, None]; M = O[:, :, :, 1].mean(1); names = [f'{p:.3g} of the time' for p in PARTS]; names[0], names[-1] = 'Call from the start', 'the plan to the end'
    for v, title in ((0, 'nobody says anything before the turn'), (1, 'visits told from the first tick')):
        e.head(f'The plan first, then Call: {title}. Found in %, {MAPS:,} maps per setting from {FIRST:,}', '   messages')
        for q, a in enumerate(names): e.line(a, F[:, 7 * v + q], f'   {M[:, 7 * v + q].mean():5.0f}', '')
        e.head('   the same in points over the plan')
        for q, a in enumerate(names[:-1]): e.line(a, F[:, 7 * v + q] - F[:, 6])
    print('\nWhat a perfect cue could gain over the plan, on average over the eight settings: it turns exactly where turning pays, always is right, and costs nothing')
    for v, title in ((0, 'silent before the turn'), (1, 'visits told all along')): print(f'   {title:24s}' + '  '.join(f'{a}: {np.maximum(F[:, 7 * v + q] - F[:, 6], 0).mean():+.2f}' for q, a in enumerate(names[:-1])))
    d = (O[:, :, :6, 0] - O[:, :, 6:7, 0]).std(1) * e.ONE[:, None] / MAPS ** .5; print(f'   largest standard error of any difference to the plan: {d.max():.2f}')
    print("\nChatGPT's cue: pairs of neighbouring finds beyond chance. Limit picked on the first half of the maps, judged on the second half. Silent before the turn")
    half, LIMITS = MAPS // 2, (0, .25, .5, .75, 1, 1.5, 2, 2.5, 3, 4, 6); kinds = np.array([k == 'patches' for _, k, _ in e.SETTINGS])
    for q in range(1, 5):
        x = O[:, :, q]; V, H, E, pairs = (x[:, :, z] for z in (2, 3, 4, 5)); z = pairs - E * H * (H - 1) / (V * (V - 1)); gain = (x[:, :, 0] - O[:, :, 6, 0]) * e.ONE[:, None]
        limit = max(LIMITS, key=lambda c: np.where(z > c, gain, 0)[:, :half].mean()); turn = (z > limit)[:, half:]; g = gain[:, half:]; got = np.where(turn, g, 0)
        rate = turn.mean(1); both = (rate[0::2] + rate[1::2]) / 2; control = np.repeat(both, 2) * g.mean(1); se = ((got.std(1) ** 2 / half).sum()) ** .5 / 8
        e.head(f'   after {names[q]}: turn if more than {limit:g} pairs are left'); e.line('turns on, % of the maps', 100 * rate, sign=''); e.line('points over the plan', got.mean(1), f'   standard error of the mean {se:.2f}'); e.line('the same turns dealt out at random', control)
        e.line('a cue that is always right about the kind', np.where(kinds, g.mean(1), 0)); print(f'   scattered maps {100 * rate[~kinds].mean():.1f}%, clumped maps {100 * rate[kinds].mean():.1f}%')

if __name__ == '__main__':
    with Pool(os.cpu_count()) as pool: e.pool = pool; main()
