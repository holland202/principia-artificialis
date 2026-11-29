"""FIT-001 review checks, 2026-11-29 (Claude review of Kimi v3.2-v3.4).

SELF-TESTED: written and run by Claude. Not independent validation.
NumPy only. Every number quoted in reviews/2026-11-29_claude_review_v3.2-v3.4.md
is printed here. Run: python research/FIT-001/scripts/review_2026-11-29_checks.py
"""
import numpy as np
from numpy.linalg import svd

def section(t): print(f"\n== {t} ==")

# C1 Kimi A.1/A.2 projector example, run as Kimi wrote it
section("C1 projector rank flip and column-normalized repair (Kimi A.1/A.2)")
rng = np.random.default_rng(101)
m, w = 2048, 256
Uq, _ = np.linalg.qr(rng.normal(size=(m, w))); Vq, _ = np.linalg.qr(rng.normal(size=(w, w)))
sv = np.ones(w); sv[w-6:] = np.logspace(-9, -11, 6)
H = Uq * sv @ Vq.T
d = np.exp(rng.uniform(-np.log(2.0), np.log(2.0), size=w)); Hg = H * d
def projector(A, tol=1e-10):
    U, s, _ = np.linalg.svd(A, full_matrices=False); k = int((s > tol * s[0]).sum())
    return U[:, :k] @ U[:, :k].T, k
def colnorm(A):
    n = np.linalg.norm(A, axis=0); n[n == 0] = 1.0; return A / n
for name, f in [("raw", lambda A: A), ("colnorm", colnorm)]:
    P1, k1 = projector(f(H)); P2, k2 = projector(f(Hg)); D = P1 - P2
    print(f"{name}: rank {k1}->{k2} max={np.abs(D).max():.3e} F={np.linalg.norm(D):.6f} "
          f"2={svd(D, compute_uv=False)[0]:.6f}")

# C2 unequal-rank projector theorem on independent random subspaces
section("C2 theorem: ||P1-P2||_2 = 1 and ||P1-P2||_F^2 >= |r1-r2| for unequal ranks")
g = np.random.default_rng(0); worst = np.inf
for trial in range(200):
    mm = int(g.integers(5, 60)); r1, r2 = sorted(g.choice(np.arange(1, mm), 2, replace=False))
    A = np.linalg.qr(g.standard_normal((mm, r1)))[0]; B = np.linalg.qr(g.standard_normal((mm, r2)))[0]
    Dd = A @ A.T - B @ B.T
    assert abs(np.linalg.norm(Dd, 2) - 1) < 1e-9
    worst = min(worst, np.linalg.norm(Dd)**2 - (r2 - r1))
print("200 trials pass; min(F^2 - |dr|) =", round(worst, 6), "(must be >= 0)")

# C3 pair-indicator construction, p = 7 (sufficiency of width p^2)
section("C3 pair-indicator construction p=7, C=20, width 49")
p, C = 7, 20.0
pairs = np.array([(a, b) for a in range(p) for b in range(p)]); y = (pairs[:, 0] + pairs[:, 1]) % p
X = np.zeros((p*p, 2*p)); ix = np.arange(p*p); X[ix, pairs[:, 0]] = 1; X[ix, p + pairs[:, 1]] = 1
W1 = np.zeros((2*p, p*p)); bv = np.zeros(p*p)
for i in range(p):
    for j in range(p):
        W1[i, i*p+j] = C; W1[p+j, i*p+j] = C; bv[i*p+j] = -1.5*C
Z = X @ W1 + bv; Y = np.eye(p)[y]
for name, F in [("relu", np.maximum(Z, 0)), ("tanh", np.tanh(Z))]:
    print(name, "max residual", np.abs(F @ np.linalg.solve(F, Y) - Y).max())

# C4 width-35 counterexample: both metrics (Kimi A.4 generator + argmax)
section("C4 random ReLU features: exact-fit residual vs train accuracy")
def metrics(p, width, seed, C=1.0):
    r = np.random.default_rng(seed)
    W = r.normal(size=(2*p, width)) * C; b = r.normal(size=width) * C
    Hh = np.maximum(X @ W + b, 0); s_, *_ = np.linalg.lstsq(Hh, Y, rcond=None)
    return round(float(np.abs(Hh @ s_ - Y).max()), 3), round(float(((Hh @ s_).argmax(1) == y).mean()), 3)
for wd in (35, 49):
    print("width", wd, [metrics(7, wd, s) for s in (1, 2, 3)])
hits = [s for s in range(1, 201) if metrics(7, 35, s)[1] == 1.0]
print("width 35: seeds 1..200 at 100% train accuracy:", len(hits), hits)
# anti-vacuity: the accuracy check can say "no" -- width 7 never reaches 100%
print("anti-vacuity, width 7, seeds 1..200 at 100%:", sum(metrics(7, 7, s)[1] == 1.0 for s in range(1, 201)))

# C5 arithmetic
section("C5 arithmetic")
Hz = 100_000
print("last t_g start (6-pt window to t+500):", Hz - 500, "| last t2 start (to s+100):", Hz - 100)
print("split total:", 5108 + 2048 + 2048, "| untouched:", 113**2 - (5108 + 2048 + 2048), "| 0.4*113^2 =", 0.4 * 113**2)

# C6 Kimi v3.4 budget arithmetic
section("C6 v3.4 per-step FLOPs at batch 512")
n, d_in, h, c = 5108, 226, 256, 113
per_step = 6 * 512 * (d_in*h + h*c)
print("batch", min(512, n // 2), "| FLOPs/step", f"{per_step:.3e}", "| per 100k steps", f"{per_step*1e5:.3e}")
print("full-batch FLOPs/step", f"{6*n*(d_in*h + h*c):.3e}", "| ratio", round(n/512, 2))
print("CPU-h per 100k-step run at 30 / 10 GFLOPS:", round(per_step*1e5/3e10/3600, 3), "/", round(per_step*1e5/1e10/3600, 3))
