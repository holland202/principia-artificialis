"""Planning counts only. No switch policy; no evaluation seeds."""
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'swarm_001'))
import pilot

print('evaluation: 2 layouts x 256 seeds x 5 policies = 2560 runs; 80 targets/map')
print('20480 target opportunities per policy/layout; 40960 pooled; 1280 moves/run')
for layout in ('uniform', 'clustered'):
    found = 0
    for seed in range(500, 520):
        rng = Random(10000 + seed)
        draws = [[rng.random() for _ in range(8)] for _ in range(160)]
        found += pilot.run(pilot.world(seed, layout), draws, 'avoid')[0]
    print(f'{layout} sizing seeds 500..519: avoid {found}/1600; upward room {1600-found}/1600')
