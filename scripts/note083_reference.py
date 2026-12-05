"""note083: do Causal Path Tracing's published paths beat same-size, residual-keeping random paths?

Outside material (C-EXT): Jo et al., NeurIPS 2026, code at github.com/Jo-won/CausalPathTracing @ PIN.
That code has no licence file, so none of it is copied here. --live clones it to WORK, applies the two
registered patches to the clone only, writes path files for every arm and runs the authors' evaluate.py.

Modes
  python scripts/note083_reference.py              replay results/note083/observations.json (no torch needed)
  python scripts/note083_reference.py --sabotage   replay with the CPT arms replaced by the R0 seed-0 arms (must exit 1)
  python scripts/note083_reference.py --live       run everything (needs torch, transformers 4.51.3, fvcore, nltk)
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "note083")
OBS = os.path.join(OUT, "observations.json")
PIN = "6bd459e0b981f6f37f00d55e50572a3f67128222"
URL = "https://github.com/Jo-won/CausalPathTracing"
WORK = os.path.join(os.path.expanduser("~"), "note083_work")
PUBLISHED = "CPT/paper_results/traced_causal_paths/language/rome_factual_1000_pythia-14m"
NODES = 6          # Pythia-14m: residual, MLP, 4 heads (parallel residual)
BLOCKS = 6
SEEDS = (0, 1, 2, 3, 4)
RECORDED = ((True, True, True, False, True, True, True), "c02af693c14ab886e5df6b69ac2ad69064e1d28c13b57957fb204beda9821a53")  # results/note083/run.txt

PATCHES = [  # (file, old, new[, count]): patch 1 = CPU, patch 2 = save the per-sample decisions evaluate.py computes
    ("CPT/language/lib/models.py", "model.eval().cuda()", "model.eval()"),
    # deviation, added after the first live start: the authors' attention override only works with eager
    # attention. Under their pinned torch 2.1.0, transformers 4.51.3 never selects SDPA (it needs torch >= 2.1.1
    # on CUDA), so eager is what their environment ran. Newer torch selects SDPA unless told otherwise.
    ("CPT/language/lib/models.py", "model_name, low_cpu_mem_usage=low_cpu_mem_usage, torch_dtype=torch_dtype",
     "model_name, low_cpu_mem_usage=low_cpu_mem_usage, torch_dtype=torch_dtype, attn_implementation=\"eager\""),
    ("CPT/language/lib/utils.py", 'def make_inputs(tokenizer, prompts, device="cuda", pass_encoding=False):',
     'def make_inputs(tokenizer, prompts, device="cpu", pass_encoding=False):'),
    ("CPT/language/evaluate.py", 'inputs["input_ids"].cuda()', 'inputs["input_ids"]', 2),
    ("CPT/language/evaluate.py", "    with open(os.path.join(args.path_fwd_rst_path, SAVE_JSON_NAME), \"w\") as f:",
     "    json.dump({\"li\": [li for li in range(len(line_data)) if li in causal_path_result_zip],"
     " \"org\": sample_wise_result[\"org_decision\"], \"path\": sample_wise_result[\"path_decision\"]},"
     " open(os.path.join(args.path_fwd_rst_path, \"NOTE083_SAMPLES.json\"), \"w\"))\n"
     "    with open(os.path.join(args.path_fwd_rst_path, SAVE_JSON_NAME), \"w\") as f:"),
]


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw).stdout


# ------------------------------------------------------------------ path files

def load_published(src):
    paths = {}
    for d in sorted(os.listdir(os.path.join(src, "results"))):
        li = int(d[1:])
        with open(os.path.join(src, "results", d, "C%06d.json" % li)) as f:
            p = json.load(f)
        paths[li] = {int(b): sorted(set().union(*map(set, v))) for b, v in p.items()}
    return paths


def rival(paths, seed, keep_residual=True):
    import numpy as np
    rng = np.random.default_rng(seed)
    out = {}
    for li in sorted(paths):
        out[li] = {}
        for b in sorted(paths[li]):
            k = len(paths[li][b])
            if keep_residual:
                rest = rng.choice(np.arange(1, NODES), size=k - 1, replace=False).tolist() if k > 1 else []
                out[li][b] = sorted([0] + [int(x) for x in rest])
            else:
                out[li][b] = sorted(int(x) for x in rng.choice(np.arange(NODES), size=k, replace=False))
    return out


def constant(paths, nodes):
    return {li: {b: list(nodes) for b in paths[li]} for li in paths}


def write_paths(paths, folder):
    for li, blocks in paths.items():
        d = os.path.join(folder, "results", "R%04d" % li)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "C%06d.json" % li), "w") as f:
            json.dump({str(b): [blocks[b]] for b in sorted(blocks)}, f)


def describe(paths):
    """C-SYNTH: sizes per block and node-0 inclusion, printed before any rate."""
    sizes = {}
    r0 = 0
    for li in paths:
        for b, s in paths[li].items():
            sizes[len(s)] = sizes.get(len(s), 0) + 1
            r0 += 0 in s
    return "sizes %s; node 0 in %d of %d blocks" % (sorted(sizes.items()), r0, sum(sizes.values()))


# ------------------------------------------------------------------ live run

def live(sabotage):
    import numpy  # noqa: F401  (fail early if the environment is incomplete)
    import torch
    import transformers
    src = os.path.join(WORK, "cpt")
    if not os.path.isdir(os.path.join(src, ".git")):
        os.makedirs(WORK, exist_ok=True)
        sh(["git", "clone", "-q", URL, src])
    sh(["git", "-C", src, "checkout", "-q", PIN])
    assert sh(["git", "-C", src, "rev-parse", "HEAD"]).strip() == PIN
    sh(["git", "-C", src, "checkout", "-q", "--", "."])  # undo earlier patches before re-applying
    patched = {}
    for rel, old, new, *count in PATCHES:
        p = os.path.join(src, rel)
        s = open(p, encoding="utf-8").read()
        assert s.count(old) == (count[0] if count else 1), ("patch anchor count", rel, old[:60])
        open(p, "w", encoding="utf-8").write(s.replace(old, new))
    for rel in sorted({patch[0] for patch in PATCHES}):
        patched[rel] = hashlib.sha256(open(os.path.join(src, rel), "rb").read()).hexdigest()

    cpt = load_published(os.path.join(src, PUBLISHED))
    arms_paths = {"CPT": cpt, "EMPTY": constant(cpt, []), "FULL": constant(cpt, range(NODES)),
                  "RU0": rival(cpt, 0, keep_residual=False)}
    for s in SEEDS:
        arms_paths["R0s%d" % s] = rival(cpt, s)
    if sabotage:
        arms_paths["CPT"] = arms_paths["R0s0"]
    print("C-SYNTH path files (before any rate):")
    for name in sorted(arms_paths):
        print("  %-6s %s" % (name, describe(arms_paths[name])))

    runs = [("CPT", "keep"), ("CPT", "break"), ("CPT", "keep-again"), ("EMPTY", "keep"), ("FULL", "keep"),
            ("RU0", "keep")] + [("R0s%d" % s, m) for s in SEEDS for m in ("keep", "break")]
    obs = {"env": {"python": sys.version.split()[0], "torch": torch.__version__,
                   "transformers": transformers.__version__, "pin": PIN, "patched_sha256": patched},
           "arms": {}}
    lang = os.path.join(src, "CPT", "language")
    t0 = time.time()
    for name, mode in runs:
        folder = os.path.join(WORK, "arms", "%s_%s" % (name, mode))
        shutil.rmtree(folder, ignore_errors=True)
        write_paths(arms_paths[name], folder)
        agg, target = ("min_block_wise", "on_path") if mode == "break" else ("union", "off_path")
        t = time.time()
        p = subprocess.run([sys.executable, "evaluate.py", "--gpu", "", "--model", "pythia-14m",
                            "--dataset_type", "rome_factual_1000", "--num_noise_sample", "100",
                            "--except_stopword", "--result_folder", folder, "--path_agg_type", agg,
                            "--interv_target", target, "--path_fwd_rst_path",
                            os.path.join(folder, "path_forward_results")],
                           cwd=lang, capture_output=True, text=True)
        if p.returncode != 0:
            print(p.stderr[-3000:], file=sys.stderr)
            raise SystemExit("evaluate.py failed on %s %s" % (name, mode))
        with open(os.path.join(folder, "path_forward_results", "NOTE083_SAMPLES.json")) as f:
            obs["arms"]["%s/%s" % (name, mode)] = json.load(f)
        print("  ran %-6s %-10s %5.0f s (total %5.0f s)" % (name, mode, time.time() - t, time.time() - t0),
              flush=True)
    os.makedirs(OUT, exist_ok=True)
    if not sabotage:
        with open(OBS, "w") as f:
            json.dump(obs, f, sort_keys=True)
    return obs


# ------------------------------------------------------------------ judging (pure)

def successes(arm, mode):
    eq = [int(o == p) for o, p in zip(arm["org"], arm["path"])]
    return eq if mode == "keep" else [1 - e for e in eq]


def mcnemar_one_sided(a, b):
    """P(X >= n_ab | n_ab + n_ba, 1/2): a succeeds where b fails, vs the reverse."""
    n_ab = sum(1 for x, y in zip(a, b) if x and not y)
    n_ba = sum(1 for x, y in zip(a, b) if y and not x)
    n = n_ab + n_ba
    p = sum(math.comb(n, k) for k in range(n_ab, n + 1)) / 2 ** n if n else 1.0
    return n_ab, n_ba, p


def judge(obs, sabotage):
    arms = obs["arms"]
    if sabotage:  # the CPT arms become the R0 seed-0 arms
        arms = dict(arms, **{"CPT/keep": arms["R0s0/keep"], "CPT/break": arms["R0s0/break"]})
    li = arms["CPT/keep"]["li"]
    assert all(a["li"] == li for a in arms.values()), "arms evaluated different samples"
    n = len(li)
    rate = lambda s: sum(s) / n
    cpt_k, cpt_b = successes(arms["CPT/keep"], "keep"), successes(arms["CPT/break"], "break")
    r0_k = [successes(arms["R0s%d/keep" % s], "keep") for s in SEEDS]
    r0_b = [successes(arms["R0s%d/break" % s], "break") for s in SEEDS]
    facts, held = {"n": n}, {}
    print("samples evaluated: %d" % n)

    p1 = rate(cpt_k)
    print("  CPT-keep preserved: %d/%d = %.4f" % (sum(cpt_k), n, p1))
    held["P1"] = p1 >= 0.90

    r0k = [rate(s) for s in r0_k]
    mk = sum(r0k) / len(r0k)
    ab, ba, pk = mcnemar_one_sided(cpt_k, r0_k[0])
    print("  R0-keep preserved by seed: %s; mean %.4f; gap %.4f" % (["%.4f" % r for r in r0k], mk, p1 - mk))
    print("  McNemar CPT-keep vs R0-keep seed 0: CPT only %d, rival only %d, p = %.6f" % (ab, ba, pk))
    held["P2"] = mk <= p1 - 0.10 and pk < 0.025

    p3 = rate(cpt_b)
    print("  CPT-break changed: %d/%d = %.4f" % (sum(cpt_b), n, p3))
    held["P3"] = p3 >= 0.50

    r0b = [rate(s) for s in r0_b]
    mb = sum(r0b) / len(r0b)
    ab2, ba2, pb = mcnemar_one_sided(cpt_b, r0_b[0])
    print("  R0-break changed by seed: %s; mean %.4f; gap %.4f" % (["%.4f" % r for r in r0b], mb, p3 - mb))
    print("  McNemar CPT-break vs R0-break seed 0: CPT only %d, rival only %d, p = %.6f" % (ab2, ba2, pb))
    held["P4"] = mb <= p3 - 0.10 and pb < 0.025

    ru = rate(successes(arms["RU0/keep"], "keep"))
    print("  RU-keep preserved: %.4f; gap %.4f" % (ru, p1 - ru))
    held["P5"] = ru <= p1 - 0.30

    e, fu = sum(successes(arms["EMPTY/keep"], "keep")), sum(successes(arms["FULL/keep"], "keep"))
    print("  EMPTY-keep preserved %d of %d; FULL-keep preserved %d of %d" % (e, n, fu, n))
    held["P6"] = e == 0 and fu == n

    same = sum(1 for x, y in zip(arms["CPT/keep"]["path"], arms["CPT/keep-again"]["path"]) if x == y)
    print("  CPT-keep-again identical decisions: %d of %d" % (same, n))
    held["P7"] = same == n

    facts.update(p1=round(p1, 6), r0k=[round(r, 6) for r in r0k], mcn_k=[ab, ba, round(pk, 9)],
                 p3=round(p3, 6), r0b=[round(r, 6) for r in r0b], mcn_b=[ab2, ba2, round(pb, 9)],
                 ru=round(ru, 6), empty=e, full=fu, same=same)
    return held, facts


def main(argv):
    sabotage = "--sabotage" in argv
    print("note083 | CPT replication on Pythia-14m / Knowns-1000 | pin %s%s" % (PIN[:7], " | SABOTAGE" if sabotage else ""))
    if "--live" in argv:
        obs = live(sabotage)
    else:
        with open(OBS) as f:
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
