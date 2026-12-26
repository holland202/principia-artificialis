"""SWARM-002. The simulator owns the map. A policy sees only a local snapshot."""
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm_001"))
import pilot

POLICIES = ("personal", "avoid", "follow", "combine", "switch")
LAYOUTS = ("uniform", "clustered")
SEEDS = range(2000, 2256)
START = pilot.cell(20, 20)
LIFE, AGENTS, STEPS = 20, 8, 160
DIRECTIONS = (0, 1, 2, 3)
KERNEL = tuple(pilot.scent(i) for i in pilot.cells)


def choose(policy, own, shared, strengths, nearby, draw, *, sabotage=False):
    """Return direction and flags (switch active, changed vs Avoid on same draw).

    own/shared: four visit bits each. strengths: four local nonnegative sums.
    nearby: number of recent discoveries within 4 of the current cell.
    This function gets no coordinates, clock, seed, remaining targets or layout.
    """
    if policy not in POLICIES or not 0 <= draw < 1:
        raise ValueError("bad policy or draw")
    opts = [d for d in DIRECTIONS if not own[d]] or DIRECTIONS
    if policy in ("avoid", "combine", "switch"):
        opts = [d for d in opts if not shared[d]] or opts
    plain = opts[int(draw * len(opts))]
    active = policy == "switch" and nearby >= 2 and not sabotage
    if policy in ("follow", "combine") or active:
        high = max(strengths[d] for d in opts)
        opts = [d for d in opts if strengths[d] == high]
    direction = opts[int(draw * len(opts))]
    return direction, active, active and direction != plain


class Marks:
    """Each collected cell contributes once to each point in its radius."""
    def __init__(self):
        self.strength = [0] * len(pilot.cells)
        self.count = [0] * len(pilot.cells)
        self.expires = {}

    def advance(self, t, previous_finds):
        for source in self.expires.pop(t, ()):
            for cell, weight in KERNEL[source]:
                self.strength[cell] -= weight
                self.count[cell] -= 1
        for source in previous_finds:
            for cell, weight in KERNEL[source]:
                self.strength[cell] += weight
                self.count[cell] += 1
            self.expires.setdefault(t + LIFE, []).append(source)


def collect(remaining, positions):
    """Set intersection also handles all eight arriving at once."""
    hits = remaining.intersection(positions)
    remaining.difference_update(hits)
    return sorted(hits)


def draw_table(seed):
    rng = Random(10000 + seed)
    return tuple(tuple(rng.random() for _ in range(AGENTS)) for _ in range(STEPS))


def run(targets, draws, policy, *, frames=None, sabotage=False):
    left = set(targets)
    if (len(left) != 80 or not left.issubset(pilot.cells) or len(draws) != STEPS
            or any(len(row) != AGENTS for row in draws)):
        raise ValueError("incomplete map or draw table")
    pos = [START] * AGENTS
    own = [[-LIFE] * len(pilot.cells) for _ in pos]
    last = [-LIFE] * len(pilot.cells)
    last[START] = 0
    for visits in own:
        visits[START] = 0
    recent = collect(left, pos)
    marks = Marks()
    active_count = changed_count = 0
    if frames is not None:
        frames.append((pos, 0, 0))
    for t, row in enumerate(draws, 1):
        marks.advance(t, recent)
        new, active_bits, changed_bits = [], 0, 0
        cutoff = t - LIFE
        # Only read the old board here. No move can influence a peer this tick.
        for a, cell in enumerate(pos):
            adj = pilot.adj[cell]
            visits = own[a]
            d, active, changed = choose(
                policy, [visits[j] >= cutoff for j in adj],
                [last[j] >= cutoff for j in adj], [marks.strength[j] for j in adj],
                marks.count[cell], row[a], sabotage=sabotage)
            new.append(adj[d])
            active_bits |= active << a
            changed_bits |= changed << a
        pos = new
        active_count += active_bits.bit_count()
        changed_count += changed_bits.bit_count()
        for a, cell in enumerate(pos):
            own[a][cell] = last[cell] = t
        recent = collect(left, pos)
        if t == 40:
            early = 80 - len(left)
        if frames is not None:
            frames.append((pos, active_bits, changed_bits))
    return (80 - len(left), sum(x >= 0 for x in last), early, active_count, changed_count)
