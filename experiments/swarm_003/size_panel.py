"""Planning only. No model execution and no evaluation cases."""
from pathlib import Path
from random import Random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "swarm_001"))
import pilot

print("4 conditions x 5 rules x 2 layouts x 32 seeds = 1280 runs")
print("80 targets/map; 2560 per layout; 5120 pooled per rule and condition")
print("8 nodes x 40 decision slots = 320 slots/run; 20480 slots/condition and rule")
print("160 ticks x 8 senders x 7 peers = 8960 packet opportunities/run")
print("165120 FP32 parameters = 660480 weight bytes")
for n in (1, 2, 3, 4, 25):
    length = 3 + 2*n
    print(f"{n} pairs: {length} tokens; {2*(4*length*128**2+2*128*length**2)+128*130} modeled MACs")
for l in ("uniform", "clustered"):
    score = 0
    for s in range(600,620):
        rng = Random(10000+s)
        draws = [[rng.random() for _ in range(8)] for _ in range(160)]
        score += pilot.run(pilot.world(s,l),draws,"avoid")[0]
    print(f"{l} sizing seeds 600..619: avoid {score}/1600, upward room {1600-score}/1600")
