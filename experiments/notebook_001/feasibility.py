"""NOTEBOOK-001, counts before the registration (C-FEAS): the lowest and the highest score this world allows. No group is run.
Worlds 0 to 199 under the key 9001, which the registered run never uses."""
import numpy as np
from world import *

def main():
    floor, top, targets, kinds = [], [], [], np.zeros(7, int)
    for w in range(200):
        v, chance = law(rng(9001, w, 0)); kind, hit, lot = maps(rng(9001, w, 1), 20, chance)
        for weights, out in ((np.zeros((20, SIGNS), np.int16), floor), (np.tile(v, (20, 1)), top)):
            out.append(int(np.take_along_axis(hit, look(weights, kind, lot), 1).sum()))
        targets += hit.sum(1).tolist(); kinds += np.bincount((BITS[kind] @ v).ravel() + 3, minlength=7)
    n = 200 * 20
    print(f"maps {n}, targets on a map: mean {sum(targets)/n:.2f}, least {min(targets)}, most {max(targets)}")
    print("places by (good signs - bad signs), -3 to 3:", kinds.tolist())
    print(f"no notebook, 40 looks: {sum(floor)/n:.3f} targets a map (by formula {LOOKS*FLAT:.3f})")
    print(f"the law itself as notebook: {sum(top)/n:.3f} targets a map, {sum(top)/sum(floor):.2f} times as many")
if __name__ == "__main__": main()
