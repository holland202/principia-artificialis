"""Part E, what amendment 2 promised to report without a verdict. Written before any of the 18 traces was opened, except the last six lines, which were added after the picture had been seen.

    python3 side_e.py TRACES"""
import json
import sys

D = {}
for f in sys.argv[1:]:
    d = json.load(open(f)); D.setdefault(d["arm"], {})[d["seed"]] = d["rows"]
flat = lambda m: [v for layer in m for v in layer]
counts = lambda r: [h for h in range(4) if flat(r["content"])[h] >= 0.3 and flat(r["follow"])[h] >= 0.5]
two = lambda xs: "[" + ", ".join(f"{x:.2f}" for x in xs) + "]"


def fall(series):
    """Largest fall, the first row of its maximum, and the first row at least 0.5 below that maximum."""
    best, at, top, where = 0.0, 0, series[0], 0
    for i, v in enumerate(series):
        if top - v > best: best, at = top - v, where
        if v > top: top, where = v, i
    down = next((j for j in range(at + 1, len(series)) if series[at] - series[j] >= 0.5), None)
    return best, at, down


print("REPEAT, last checkpoint. Heads: 0 and 1 in layer 1, 2 and 3 in layer 2")
for s, R in sorted(D.get("repeat", {}).items()):
    e = R[-1]; b = e["borrowed"]["layer 2"]
    print(f"{s}: accuracy {e['acc']:.3f} content {two(flat(e['content']))} share on the right places {two(flat(e['follow']))} heads that count {counts(e)}")
    print(f"    E1 accuracy without one head {({k: round(v, 3) for k, v in e['without'].items()})}, without layer 2 {e['without_layer2']:.3f}")
    print(f"    E4 borrowed: own {b['own']:.3f}, same length {b['same length']:.3f}, other length {b['other length']:.3f}")
    print(f"    E5 blind keys: accuracy {e['blind']['acc']:.3f}, share {two(e['blind']['follow'])}" + (f" | relabelled keys: accuracy {e['relabel']['acc']:.3f}, share {two(e['relabel']['follow'])}" if "relabel" in e else " | relabelled keys: not measured"))
    for h in counts(e):
        g, at, down = fall([r["top"][h] for r in R]); start = next((r["step"] for r in R if flat(r["follow"])[h] >= 0.15), None)
        print(f"    E6 head {h}: falls {g:.2f} from its maximum at step {R[at]['step']}, 0.5 lower after {'never' if down is None else R[down]['step'] - R[at]['step']} steps, share reaches 0.15 at step {start}")
for arm in ("fixed", "shuffled"):
    print(arm.upper())
    for s, R in sorted(D.get(arm, {}).items()):
        e = R[-1]; layer = [fall([(r["top"][2 * l] + r["top"][2 * l + 1]) / 2 for r in R])[0] for l in (0, 1)]; seen = [max(map(abs, flat(r["content"]))) for r in R if "content" in r]
        print(f"{s}: accuracy at the fixed distance {e['fixed_acc']:.3f}, gain from the context {e['gain']:.2f}, largest content at the end {max(map(abs, flat(e['content']))):.3f}, at any checkpoint {max(seen):.3f} ({len(seen)} measured), "
              f"fall of all heads {fall([sum(r['top']) / 4 for r in R])[0]:.2f}, layer 1 {layer[0]:.2f}, layer 2 {layer[1]:.2f}, last top value of layer 2 {(e['top'][2] + e['top'][3]) / 2:.2f}")
r = [R[-1]["relabel"]["acc"] <= 0.15 for R in D.get("repeat", {}).values() if "relabel" in R[-1]]
print(f"Claude's guess for the relabelled keys (accuracy 0.15 or less in at least 5 of 6): {sum(r)} of {len(r)}")
print("LAST TOP VALUE of layer 2, repeat", two(sorted((R[-1]["top"][2] + R[-1]["top"][3]) / 2 for R in D.get("repeat", {}).values())))
for arm in ("repeat", "fixed", "shuffled"):
    m = [[sum(r["top"]) / 4 for r in R] for _, R in sorted(D.get(arm, {}).items())]
    print(f"{arm}: average of all four heads, last top value {two(sorted(x[-1] for x in m))}, last value minus the earlier maximum before the largest fall {two(sorted(x[-1] - x[fall(x)[1]] for x in m))}")
e = [R[-1] for _, R in sorted(D.get("repeat", {}).items())]
print("REPEAT ranges: accuracy", two([min(r["acc"] for r in e), max(r["acc"] for r in e)]), "content of layer 2", two([min(min(r["content"][1]) for r in e), max(max(r["content"][1]) for r in e)]),
      "share of layer 2", two([min(min(r["follow"][1]) for r in e), max(max(r["follow"][1]) for r in e)]))
