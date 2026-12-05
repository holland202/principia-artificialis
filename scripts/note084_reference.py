"""note084: every subset of the tiny engine's four heads, on three skills, for six released models.

Modes
  python scripts/note084_reference.py              replay results/note084/grid.json (no torch needed)
  python scripts/note084_reference.py --sabotage   replay with ablation turned into a no-op (must exit 1)
  python scripts/note084_reference.py --live       load the weights, run the 288-cell grid twice (needs torch, safetensors)
"""
import hashlib
import itertools
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "note084")
GRID = os.path.join(OUT, "grid.json")
HF = "https://huggingface.co/holland202/tiny-engine-165k/resolve/main/"
WORK = os.path.join(os.path.expanduser("~"), "note084_work")
SEEDS = (1, 2, 3, 4, 5, 6)
HEADS = ("L0H0", "L0H1", "L1H0", "L1H1")
SUBSETS = [tuple(s) for k in range(5) for s in itertools.combinations(range(4), k)]  # kept heads, 16 subsets
TASKS = ("periodic", "recall", "copy")
TASK_SEED = {"periodic": 228, "recall": 328, "copy": 428}   # engine.evaluate's seeds at length 128
T, N = 128, 256
RECORDED = ((True, True, True, True, False, True, True), "c84cf36142adae47c6be1eb92d40974be488eb505fd6db094621e0f0d7714206")  # results/note084/run.txt


def name(s):
    return "{" + ",".join(HEADS[i] for i in s) + "}"


# ------------------------------------------------------------------ live
def fetch(rel, dest):
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        urllib.request.urlretrieve(HF + rel, dest)


def live():
    import numpy as np
    import torch
    import torch.nn.functional as F
    from safetensors.torch import load_file
    sys.path.insert(0, os.path.join(ROOT, "experiments", "tiny_engine"))
    import engine as E

    fetch("SHA256SUMS", os.path.join(WORK, "SHA256SUMS"))
    sums = {}
    for ln in open(os.path.join(WORK, "SHA256SUMS")):
        h, f = ln.split()
        sums[f] = h
    state = {"mode": "clean", "keep": None, "means": {}, "sabotage": False}

    def make_forward(attn, layer):
        def forward(x, pos=None):
            b, t, d = x.shape
            sh = lambda z: z.view(b, t, attn.h, attn.dh).transpose(1, 2)
            q, k = sh(attn.q(x)), sh(attn.k(x))
            if attn.use_rope:
                q, k = E.rope(q, frac=attn.rope_frac, pos=pos), E.rope(k, frac=attn.rope_frac, pos=pos)
            y = F.scaled_dot_product_attention(q, k, sh(attn.v(x)), is_causal=True)   # (b, h, t, dh)
            if state["mode"] == "capture":
                state["means"][layer] = y.mean(dim=(0, 2))                             # (h, dh)
            elif state["mode"] == "ablate" and not state["sabotage"]:
                y = y.clone()
                for hd in range(attn.h):
                    if 2 * layer + hd not in state["keep"]:
                        y[:, hd] = state["means"][layer][hd][None, :, None].transpose(1, 2).expand(b, t, attn.dh)
            return attn.o(y.transpose(1, 2).reshape(b, t, d))
        return forward

    env = {"torch": torch.__version__, "python": sys.version.split()[0],
           "engine_py_sha256": hashlib.sha256(open(os.path.join(ROOT, "experiments", "tiny_engine", "engine.py"), "rb").read()).hexdigest(),
           "weights_sha256": {}}
    torch.set_num_threads(1)
    print("C-SYNTH one example per task (first 24 tokens; mask marks scored positions):")
    for task in TASKS:
        x, m = E.make_batch(np.random.default_rng(TASK_SEED[task]), N, T, task, E.PERIODS_HELD)
        print("  %-8s %s" % (task, x[0, :24].tolist()))
        print("  %-8s %s  scored positions per sequence: %d" % ("", m[0, :24].int().tolist(), int(m[0].sum())))
    runs = []
    for rep in range(2):
        grid = {}
        for seed in SEEDS:
            rel = "weights/engine2_seed%d.safetensors" % seed
            path = os.path.join(WORK, rel)
            fetch(rel, path)
            got = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if got != sums[rel]:
                raise SystemExit("checksum mismatch for %s" % rel)
            env["weights_sha256"][rel] = got
            model = E.TinyEngine(E.CFG2)
            model.load_state_dict(load_file(path))
            model.eval()
            originals = [a.forward for a in model.attn]
            for layer, a in enumerate(model.attn):
                a.forward = make_forward(a, layer)
            for task in TASKS:
                x, mask = E.make_batch(np.random.default_rng(TASK_SEED[task]), N, T, task, E.PERIODS_HELD)
                with torch.no_grad():  # wiring check first: wrapped forward == engine.Attn.forward, no ablation
                    state["mode"] = "clean"
                    wrapped = model(x)
                    saved = [a.forward for a in model.attn]
                    for a, f in zip(model.attn, originals):
                        a.forward = f
                    orig = model(x)
                    for a, f in zip(model.attn, saved):
                        a.forward = f
                    if not torch.equal(wrapped, orig):
                        raise SystemExit("wiring check failed: wrapped forward differs from engine.Attn.forward")
                    state["mode"] = "capture"
                    model(x)
                    state["mode"] = "ablate"
                    for keep in SUBSETS:
                        state["keep"] = set(keep)
                        pred = model(x).argmax(-1)[:, :-1]
                        ok = (pred == x[:, 1:])[mask[:, :-1]]
                        grid["%d/%s/%s" % (seed, task, "".join(map(str, keep)))] = round(float(ok.float().mean()), 6)
        runs.append(grid)
        print("  grid run %d: %d cells" % (rep + 1, len(grid)), flush=True)
    os.makedirs(OUT, exist_ok=True)
    obs = {"env": env, "grid": runs[0], "rerun_identical": runs[0] == runs[1]}
    with open(GRID, "w") as f:
        json.dump(obs, f, sort_keys=True, indent=0)
    return obs


# ------------------------------------------------------------------ judging (pure)
def acc(grid, seed, task, keep):
    return grid["%d/%s/%s" % (seed, task, "".join(map(str, keep)))]


def judge(obs, sabotage):
    grid = dict(obs["grid"])
    if sabotage:  # ablation as a no-op: every subset scores like the full model
        for k in list(grid):
            s, t, _ = k.split("/")
            grid[k] = obs["grid"]["%s/%s/0123" % (s, t)]
    full = lambda s, t: acc(grid, s, t, (0, 1, 2, 3))
    held, facts = {}, {"grid_sha256": hashlib.sha256(json.dumps(grid, sort_keys=True).encode()).hexdigest()}

    print("cells: %d (6 models x 3 tasks x 16 subsets)" % len(grid))
    print("full-model accuracy:")
    for s in SEEDS:
        print("  seed %d  %s" % (s, "  ".join("%s %.4f" % (t, full(s, t)) for t in TASKS)))
    held["P1"] = all(full(s, t) >= 0.99 for s in SEEDS for t in TASKS)

    only0 = [acc(grid, s, t, (0, 1)) for s in SEEDS for t in TASKS]
    only1 = [acc(grid, s, t, (2, 3)) for s in SEEDS for t in TASKS]
    print("  only layer 0 kept: max %.4f | only layer 1 kept: max %.4f" % (max(only0), max(only1)))
    held["P2"] = all(a < 0.10 for a in only0 + only1)

    minima, greedy_hits, both_layers = {}, 0, 0
    print("exact minimum (sufficient = >= 0.95 x full) and greedy layer-wise result:")
    for s in SEEDS:
        for t in TASKS:
            f = full(s, t)
            suff = [k for k in SUBSETS if acc(grid, s, t, k) >= 0.95 * f]
            m = min(len(k) for k in suff)
            mins = [k for k in suff if len(k) == m]
            minima[(s, t)] = mins
            both_layers += all(any(i < 2 for i in k) and any(i >= 2 for i in k) for k in mins)

            def pick(cands):
                ok = [c for c in cands if c[1] >= 0.95 * f]
                if not ok:
                    return None
                small = min(len(c[0]) for c in ok)
                return sorted([c for c in ok if len(c[0]) == small], key=lambda c: (-c[1], c[0]))[0][0]
            l1_opts = [k for k in SUBSETS if all(i >= 2 for i in k)]
            l1 = pick([(k, acc(grid, s, t, tuple(sorted((0, 1) + k)))) for k in l1_opts])
            l1 = (2, 3) if l1 is None else l1          # () is a valid answer, so test None, not truthiness
            l0_opts = [k for k in SUBSETS if all(i < 2 for i in k)]
            l0 = pick([(k, acc(grid, s, t, tuple(sorted(k + l1)))) for k in l0_opts])
            l0 = (0, 1) if l0 is None else l0
            g = tuple(sorted(l0 + l1))
            hit = g in mins
            greedy_hits += hit
            print("  seed %d %-8s min size %d: %s | greedy %s %s" % (
                s, t, m, " ".join(name(k) for k in mins), name(g), "HIT" if hit else "MISS"))
    held["P3"] = both_layers == 18
    held["P4"] = greedy_hits >= 16
    shared = sum(1 for s in SEEDS if set(minima[(s, "periodic")]) & set(minima[(s, "recall")]) & set(minima[(s, "copy")]))
    print("  exact minima contain both layers: %d of 18 | greedy hits: %d of 18 | models with one minimum shared by all tasks: %d of 6"
          % (both_layers, greedy_hits, shared))
    held["P5"] = shared >= 4

    comp = []
    for s in SEEDS:
        for t in TASKS:
            f = full(s, t)
            for a, b in ((0, 1), (2, 3)):
                drop = lambda removed: f - acc(grid, s, t, tuple(i for i in range(4) if i not in removed))
                if drop((a,)) < 0.05 * f and drop((b,)) < 0.05 * f and drop((a, b)) > 0.50 * f:
                    comp.append("seed %d %s layer %d" % (s, t, a // 2))
    print("  compensation cases: %d %s" % (len(comp), comp))
    held["P6"] = len(comp) >= 1

    none = [acc(grid, s, t, ()) for s in SEEDS for t in TASKS]
    print("  all heads ablated: max %.4f | rerun identical: %s" % (max(none), obs["rerun_identical"]))
    held["P7"] = all(a <= 0.05 for a in none) and obs["rerun_identical"]

    facts.update(held={k: held[k] for k in sorted(held)}, greedy_hits=greedy_hits, both_layers=both_layers,
                 shared=shared, comp=comp)
    return held, facts


def selftest():
    """Judging logic on hand-made grids, no model: a known two-head circuit, and a backup pair in layer 0."""
    import contextlib
    import io

    def grid(rule):
        return {"%d/%s/%s" % (s, t, "".join(map(str, k))): (1.0 if rule(set(k)) else 0.01)
                for s in SEEDS for t in TASKS for k in SUBSETS}
    with contextlib.redirect_stdout(io.StringIO()):
        a, _ = judge({"grid": grid(lambda k: {0, 3} <= k), "rerun_identical": True}, False)
        b, fb = judge({"grid": grid(lambda k: bool(k & {0, 1}) and 3 in k), "rerun_identical": True}, False)
        c, _ = judge({"grid": grid(lambda k: {0, 3} <= k), "rerun_identical": True}, True)
    checks = [("circuit found, both layers, greedy hits", a["P3"] and a["P4"] and a["P2"] and not a["P6"]),
              ("backup pair detected as compensation", b["P6"] and len(fb["comp"]) == 18),
              ("sabotage breaks P2, P3, P7", not (c["P2"] or c["P3"] or c["P7"]))]
    for label, ok in checks:
        print("  %s  %s" % ("PASS" if ok else "FAIL", label))
    return 0 if all(ok for _, ok in checks) else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    sabotage = "--sabotage" in argv
    print("note084 | tiny-engine-165k v2, exhaustive head subsets%s" % (" | SABOTAGE" if sabotage else ""))
    if "--live" in argv:
        obs = live()
    else:
        with open(GRID) as f:
            obs = json.load(f)
    print("environment:", json.dumps(obs["env"], sort_keys=True))
    held, facts = judge(obs, sabotage)
    for k in sorted(held):
        print("  %s  %s" % (k, "HELD" if held[k] else "REFUTED"))
    print("VERDICT %d of %d as registered" % (sum(held.values()), len(held)))
    digest = hashlib.sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()
    print("DIGEST", digest)
    outcome = (tuple(held[k] for k in sorted(held)), digest)
    if RECORDED is None:
        print("RECORDED not pinned yet")
        return 1 if sabotage else 0
    ok = outcome == RECORDED
    print("RECORDED", "match" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
