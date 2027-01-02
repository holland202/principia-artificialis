"""How often does a development run visit state 0? usage: python state_zero.py ENGINE_FOLDER. Seeds 0 to 19 only, runs that are already in the ledger."""
import sys
from multiprocessing import Pool
sys.path.insert(0, sys.argv[1])
import run_dev as rd, skn_primary as sp
def visits(job):
    s, a = job; e = sp.Engine(rd.make_tape(s, rd.REV1), a).run()
    x = [int(ln.split()[4]) for ln in e.trace if ln[0] == "S"]
    return x.count(0), len(set(x)), sum(q.f_hat is not None and not q.f_hat for q in e.agents)
if __name__ == "__main__":
    with Pool() as p: r = p.map(visits, [(s, a) for s in rd.DEV_SEEDS for a in sp.ARMS])
    n = sum(d for _, d, _ in r) / len(r)
    print("agent-steps on state 0 in 120 runs:", sum(z for z, _, _ in r), " different states per run, mean:", round(n, 1), f" chance that one run touches state 0, if states were random: {n / 2**20:.5f}, that 600 runs (100 worlds) do: {1 - (1 - n / 2**20) ** 600:.3f}")
