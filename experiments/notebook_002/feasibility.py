"""NOTEBOOK-002, counts before the registration (C-FEAS): what these worlds allow. No group is run.
Worlds 0 to 199 under the key 9005, which the registered run never uses."""
from changing import *

def main():
    n, t = 200 * 20, {k: dict.fromkeys(("targets", "none", "old law", "new law"), 0) for k in ("old",) + FUTURES}; together = dict.fromkeys(t, 0)
    for w in range(200):
        ws = worlds_of(rng(9005, w, 0)); v0 = ws["old"][0]; a, b = ws["old"][2]
        for i, (k, (v, chance, pair)) in enumerate(ws.items()):
            kind, hit, lot = draw(rng(9005, w, 1 + i), 20, chance, pair); t[k]["targets"] += int(hit.sum()); together[k] += int((BITS[kind][..., a] == BITS[kind][..., b]).sum())
            for name, x in (("none", v0 * 0), ("old law", v0), ("new law", v)): t[k][name] += int(np.take_along_axis(hit, look(np.tile(x, (20, 1)), kind, lot), 1).sum())
    print("Mean over 4000 maps of each world, 40 looks a map\nworld   targets on a map   no notebook   the old law as notebook   the world's own law   the pair together")
    for k, x in t.items(): print(f"{k:6}  {x['targets']/n:16.2f}   {x['none']/n:11.3f}   {x['old law']/n:23.3f}   {x['new law']/n:19.3f}   {together[k]/(n*PLACES):17.4f}")
if __name__ == "__main__": main()
