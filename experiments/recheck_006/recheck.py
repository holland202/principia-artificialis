#!/usr/bin/env python3
"""RECHECK-006: what the pictures in figures/ and the programs in simulations/ show. Exploratory, 2026-12-30.

The formulas are read out of the scripts that draw the pictures; two stored pictures are measured pixel by pixel.
Needs numpy, scipy, matplotlib and pillow. About 15 seconds. --sabotage plants one fault per block, and every block must then fail.
"""
import ast
import contextlib
import io
import re
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parents[2]
BAD = '--sabotage' in sys.argv
passed = total = 0


def block(name, ok, *lines):
    global passed, total
    total += 1
    passed += bool(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    for line in lines:
        print('       ' + line)


def text(path):
    return (ROOT / path).read_text(encoding='utf-8')


def lines_of(source, first, last):
    """The part of a script from the line that starts with `first` to the one that starts with `last`."""
    rows = source.split('\n')
    a = next(i for i, r in enumerate(rows) if r.strip().startswith(first))
    b = next(i for i in range(a, len(rows)) if rows[i].strip().startswith(last))
    return '\n'.join(rows[a:b + 1])


def run(source, **given):
    """Run a script or a part of one without writing a file, and hand back its names."""
    env = {'np': np, 'plt': plt, '__name__': 'not_main', **given}
    save, show = plt.savefig, plt.show
    plt.savefig = plt.show = lambda *a, **k: None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(source, 'part', 'exec'), env)
    finally:
        plt.savefig, plt.show = save, show
    return env


def fisher(point, density):
    """Fisher metric of a family of densities on a line, by integration of the squared scores."""
    x = np.linspace(-40, 40, 400001)
    p, h = density(x, *point), 1e-4
    score = []
    for i in range(2):
        up, down = list(point), list(point)
        up[i] += h
        down[i] -= h
        score.append((np.log(density(x, *up) + 1e-300) - np.log(density(x, *down) + 1e-300)) / (2 * h))
    return np.array([[np.trapezoid(p * a * b, x) for b in score] for a in score])


def normal(x, m, s):
    return np.exp(-((x - m) / s) ** 2 / 2) / (s * np.sqrt(2 * np.pi))


def distance(a, b):
    """Fisher-Rao distance of two Gaussians given as (mean, sigma)."""
    return np.sqrt(2) * np.arccosh(1 + ((a[0] - b[0]) ** 2 / 2 + (a[1] - b[1]) ** 2) / (2 * a[1] * b[1]))


DRAW = text('scripts/generate_visualizations.py')

# ---- which scripts look at any data at all
READS = r"\bopen\(|read_text|np\.load|loadtxt|genfromtxt|csv\.|json\.load|import note|from novelty|subprocess"
drawn = ['generate_visualizations', 'generate_reasoning_curvature_graph', 'generate_extractability_budget_graph', 'generate_manifold_schematic',
         'generate_entanglement_breathing', 'generate_quantum_geodesic_gif', 'generate_thought_tensor_4d_gif', 'generate_holographic_bulk_gif',
         'generate_black_hole_reasoning_gif', 'generate_note027_figure', 'note048_grok_contribution_manifesto']
OWN = r"Image\.open\(buf\)|open\(csv_path, \"w\"\)"          # a frame just drawn, and a file being written
hits = {s: len(re.findall(READS, re.sub(OWN, '', text(f'scripts/{s}.py')) + ('\nopen("measured.csv")' if BAD else ''))) for s in drawn}
control = len(re.findall(READS, text('scripts/plot_thermal_metrics.py')))
block('eleven scripts read no data: their pictures are typed formulas, typed lists or random numbers', not any(hits.values()) and control > 0,
      f'reading commands found: {sum(hits.values())} in {len(hits)} scripts; the same search finds {control} in plot_thermal_metrics.py')

# ---- reasoning_curvature_graph.png
curve = []
for seed in (1, 2):
    np.random.seed(seed if not BAD else 1)
    run(text('scripts/generate_reasoning_curvature_graph.py'))
    curve.append(plt.gca().lines[0].get_ydata().copy())
    plt.close('all')
rise = [np.corrcoef(c, np.linspace(0, 50, 100) ** 1.5)[0, 1] for c in curve]
block('reasoning_curvature_graph.png: a typed curve plus random noise, a new one on every run', np.abs(curve[0] - curve[1]).max() > 1 and min(rise) > .95,
      f'two runs differ by up to {np.abs(curve[0] - curve[1]).max():.2f}; both follow the typed curve 0.1 x^1.5 (correlation {rise[0]:.3f} and {rise[1]:.3f})')

# ---- thermodynamic_engine.png
v = run(lines_of(DRAW, 'S_AB =', 'S_DA ='))
if BAD:
    v.update(S_BC=np.full(50, 4.0), T_BC=np.linspace(4, 1.5, 50), S_CD=np.linspace(4, 1, 50), T_CD=np.full(50, 1.5), S_DA=np.full(50, 1.0), T_DA=np.linspace(1.5, 4, 50))
heat = [np.trapezoid(v['T_' + k], v['S_' + k]) for k in ('AB', 'BC', 'CD', 'DA')]
eta = sum(heat) / sum(h for h in heat if h > 0)
drift = max(np.ptp(v['S_BC']), np.ptp(v['S_DA']))
block('thermodynamic_engine.png: not a Carnot cycle', drift > .1 and abs(eta - .625) > .01,
      f'its "adiabatic" strokes change the entropy by up to {drift:.2f} (a Carnot cycle: 0); the efficiency of the drawn cycle is {eta:.4f}, printed is {1 - 1.5 / 4:.2f}',
      f"the stroke from B ends at temperature {v['T_BC'][-1]:.2f}, and C lies at 1.50")

# ---- manifold_topology_6panel.png
theta = np.linspace(0.1, np.pi - 0.1, 100)
x, y = np.cos(theta) / np.sin(theta), 1 / np.sin(theta)
assert 'x_geo = y0 * np.cos(theta) / np.sin(theta)' in DRAW and 'y_geo = y0 / np.sin(theta)' in DRAW
if BAD:
    x, y = np.cos(theta), np.sin(theta)
long = np.sum(np.hypot(np.diff(x), np.diff(y)) / ((y[1:] + y[:-1]) / 2))
short = np.arccosh(1 + ((x[0] - x[-1]) ** 2 + (y[0] - y[-1]) ** 2) / (2 * y[0] * y[-1]))
block('6 panels, "Geodesic Reasoning Paths": the curves are not geodesics', long > 1.05 * short,
      f'between its own ends the drawn curve is {long:.4f} long, the geodesic {short:.4f}')

point = (0.3, -0.7)
g = fisher(point, lambda t, m, ls: normal(t, m, np.exp(ls)))
used = 2 / np.exp(point[1]) ** 2 if not BAD else 2.0
assert 'g_22 = 2/sigma**2' in DRAW and "'log σ (std)'" in DRAW
block('6 panels, "Fisher-Rao Metric Field": the wrong entry for the axis it is drawn on', abs(used - g[1, 1]) > .1,
      f'at log sigma = {point[1]} the figure uses {used:.4f} along that axis; the metric there is {g[1, 1]:.4f} everywhere')

v = run(lines_of(DRAW, 'layers = np.arange', 'S_ghz ='))
top = {k: v['S_' + k].max() * (.5 if BAD else 1) for k in ('bell', 'ghz')}
block('6 panels, "Entanglement Entropy Across Layers": above its own maximum', min(top.values()) > np.log(2) + .01,
      f"the curves reach {top['bell']:.4f} and {top['ghz']:.4f}, the line called Max lies at {np.log(2):.4f}")

v = run(lines_of(DRAW, 't = np.linspace(0, 10, 500)', 'theta2 ='))
path = np.stack([v['theta1'], v['theta2']])
if BAD:
    path = np.stack([2 * np.exp(-.5 * v['t']), 2 * np.exp(-v['t'])])
A = np.gradient(path, v['t'], axis=1)[:, 2:-2] @ np.linalg.pinv(path[:, 2:-2])
turn = np.abs(np.linalg.eigvals(A).imag).max()
rng, worst = np.random.default_rng(6), 0
for _ in range(2000):
    M, H = rng.normal(size=(2, 2, 2))
    worst = max(worst, np.abs(np.linalg.eigvals(np.linalg.solve(M @ M.T + .01 * np.eye(2), H + H.T)).imag).max())
block('6 panels, "Memory Gradient Flow": no gradient flow turns like that', turn > .5 and worst < 1e-9,
      f'the spiral turns at rate {turn:.2f}; among 2000 random gradient flows with random metrics the largest rate at a rest point is {worst:.0e}')

beta = lambda q: -q * (q - 1) * (q - 2) * (-1 if BAD else 1)
slope = {q: (beta(q + 1e-6) - beta(q - 1e-6)) / 2e-6 for q in (0, 1, 2)}
assert "(1, '#3fb950', 'Critical'), (2, '#f85149', 'Unstable')" in DRAW and 'beta = -g * (g - 1) * (g - 2)' in DRAW
block('6 panels, "RG Flow": the point called unstable attracts', slope[2] < 0 < slope[1],
      f'slope of beta at g = 0, 1, 2: {slope[0]:+.2f}, {slope[1]:+.2f}, {slope[2]:+.2f}; negative attracts')

# ---- quantum_frontiers.png
gates = ast.literal_eval(lines_of(DRAW, 'gates = [', ']').split('=', 1)[1].strip())
if BAD:
    gates = [q for q in gates if q[0] != 3]
H1, I2 = np.array([[1, 1], [1, -1]]) / np.sqrt(2), np.eye(2)
CNOT = np.eye(4)[[0, 1, 3, 2]]                      # control q0 (first factor), target q1


def entropy(state):
    p = np.linalg.svd(state.reshape(2, 2), compute_uv=False) ** 2
    return float(-(p[p > 1e-15] * np.log2(p[p > 1e-15])).sum())


def circuit(angle, stop=99):
    state = np.array([1, 0, 0, 0], complex)
    for step in range(5):
        for col, q, name, _ in gates:
            if col != step or name in '⊕M' or step > stop:
                continue
            one = {'H': H1, 'Rz': np.diag(np.exp([-.5j * angle, .5j * angle]))}.get(name)
            state = (CNOT if name == '●' else np.kron(one, I2) if q == 0 else np.kron(I2, one)) @ state
    return entropy(state)


end = max(circuit(a) for a in np.linspace(0, 2 * np.pi, 101))
block('quantum_frontiers.png, "Bell State Preparation": the circuit undoes the Bell state again', end < 1e-9 and circuit(1, 1) > .999,
      f'entanglement after the first two gates {circuit(1, 1):.4f} bits, at the end at most {end:.4f} bits, for every angle')

n = np.arange(2, 21)
factor = 100 if not BAD else 1
assert 'quantum_cost = n_qubits**3 * 100' in DRAW and "label='Quantum (n³)'" in DRAW
cross = [int(next(k for k in n if c * k ** 3 < 2 ** int(k))) for c in (factor, 1)]
S = run(lines_of(DRAW, 'x = np.linspace(0, 1, 100); y =', 'S = -(X'))['S']
block('quantum_frontiers.png: the crossover comes from a factor that the legend leaves out', cross[0] != cross[1] and np.ptp(S, axis=0).max() == 0,
      f'"Quantum (n^3)" is drawn as 100 n^3: crossover at {cross[0]} qubits, without the factor at {cross[1]}; and the axis "Subsystem B Purity" changes nothing')

# ---- note020: the red line, measured in the stored picture
im = np.asarray(Image.open(ROOT / 'figures/note020_wasserstein_vs_fisherrao.png').convert('RGB')).astype(int)
red = (im[..., 0] > 200) & (im[..., 1] < 110) & (im[..., 2] < 110)
red[:190, 330:900] = False                           # the legend
col = np.array([(c, np.where(red[:, c])[0].mean()) for c in range(160, 1120) if red[:, c].any()])
left, right = (np.polyfit(*col[(col[:, 0] > a) & (col[:, 0] < b)].T, 1) for a, b in ((160, 560), (720, 1110)))
zero = (left[1] - right[1]) / (right[0] - left[0])
base = np.polyval(left, zero)
mid, far = zero + (1132 - zero) * .485, zero + (1132 - zero) * .97
height = [base - col[np.abs(col[:, 0] - c).argmin(), 1] for c in (mid, far)]
true = [distance((0, 1), (m, 1)) for m in (1.5, 3)]
ratio, should = height[0] / height[1], true[0] / true[1]
if BAD:
    ratio = should
block('note020_wasserstein_vs_fisherrao.png: its "Fisher-Rao geodesic length" is not the geodesic', abs(ratio - .5) < .01 and should > .54,
      f'half way out the drawn line has {ratio:.3f} of its end height (a straight line: 0.5), the geodesic {should:.3f}; at mean 3 it is {true[1]:.4f}, not 3')

# ---- note007: the points, measured in the stored picture (unit circle: centre 570.5, 518.5, radius 277 pixels)
from scipy import ndimage
im = np.asarray(Image.open(ROOT / 'figures/note007_dmd_eigenvalues.png').convert('RGB')).astype(int)
size = {}
for name, m in (('divergent', (im[..., 0] > 180) & (im[..., 1] < 110) & (im[..., 2] < 110)), ('convergent', (im[..., 1] > 130) & (im[..., 0] < 100) & (im[..., 2] < 110))):
    m[:200] = False                                  # the legend
    lab, k = ndimage.label(ndimage.binary_closing(m, iterations=4))
    c = np.array([q for i, q in enumerate(ndimage.center_of_mass(m, lab, range(1, k + 1))) if (lab == i + 1).sum() > 100])
    size[name] = np.hypot(c[:, 1] - 570.5, c[:, 0] - 518.5) / (277 if not BAD else 200)
grow = np.zeros((2, 30))
grow[:, 0] = 1, .5
for k in range(29):
    grow[:, k + 1] = np.array([[1.1, .2], [0, .9]]) @ grow[:, k]
real = np.abs(np.linalg.eigvals(grow[:, 1:] @ np.linalg.pinv(grow[:, :-1]))).max()
block('note007_dmd_eigenvalues.png: the "divergent" trajectory shrinks', size['divergent'].max() < 1,
      f"its largest eigenvalue has size {size['divergent'].max():.2f}, the convergent one {size['convergent'].max():.2f}; both lie inside the circle. A growing test path gives {real:.2f}")

# ---- note040: numbers typed into the picture against the program's output now
out = text('results/reference_outputs/note040.txt') if (ROOT / 'results/reference_outputs/note040.txt').exists() else ''
now = [float(q) for q in re.findall(r'rho = ([+-]\d\.\d\d) ', out)][:2]
old = [.71, .56] if not BAD else now
block('note040_dividend.png: it still shows the numbers from before the correction', len(now) == 2 and all(abs(a - b) > .05 for a, b in zip(old, now)),
      f'read from the picture by eye: {old[0]:+.2f} and {old[1]:+.2f}; the program prints {now[0]:+.2f} and {now[1]:+.2f}' if now else 'no stored output')

# ---- README, "Computed figures (evidence-grade)"
# 2026-12-31: that section moved to README_HISTORY.md with its words unchanged
part = text('README_HISTORY.md').split('## Computed figures (evidence-grade)')[1].split('\n## ')[0]
named = sorted(set(re.findall(r'figures/([\w.]+\.(?:png|webp))', part)) | {p.name for p in (ROOT / 'figures').glob('note0[02][0-9]_*.png') if 'note027' not in p.name})
code = '\n'.join(p.read_text(encoding='utf-8', errors='replace') for p in ROOT.rglob('*.py') if p != Path(__file__).resolve())
orphan = [q for q in named if q not in code] if not BAD else []
block('README: "every figure below is produced by checked-in code" does not hold', len(orphan) > 0,
      f'{len(orphan)} of {len(named)} have no script here that draws them: ' + ', '.join(orphan))

# ---- simulations/
src = text('simulations/geodesic_approximation.py')
g = fisher((0.2, 1.4), normal)
v = run(lines_of(src, 'def fisher_rao_metric', 'return'))
used = v['fisher_rao_metric'](np.array([0.2, 1.4])) if not BAD else g
np.random.seed(0)
w = run(src)
miss = max(np.abs(w['optimized_path'][0] - w['start']).max(), np.abs(w['optimized_path'][-1] - w['end']).max())
block('simulations/geodesic_approximation.py: a wrong metric', abs(used[1, 1] - g[1, 1]) > .1,
      f'at sigma = 1.4 it uses {used[1, 1]:.4f} for sigma, the metric is {g[1, 1]:.4f}: too small by a factor of {g[1, 1] / used[1, 1]:.1f}',
      f"its best path ends up to {miss:.4f} beside the points asked for; it calls the length {w['discrete_path_length'](w['optimized_path']):.4f}, the distance is {distance(w['start'], w['end']):.4f}")

w = run(text('simulations/information_manifold_topology.py').replace('plt.show()', ''))
save = {}
for noise in (0.0, 0.1, 0.3):
    np.random.seed(0)
    a, b = w['compute_geodesic'](np.array([0., 0.]), np.array([2., .5]), n_points=40, init_noise=noise if not BAD else 0.0)
    save[noise] = 100 * (1 - w['discrete_path_length'](b) / w['discrete_path_length'](a))
block('simulations/information_manifold_topology.py: the "effort saved" is the noise it added', save[0.3] > save[0.1] + 5 and save[0.1] > 2 * save[0.0],
      'saved without noise %.1f%%, with its own noise of 0.1 %.1f%%, with 0.3 %.1f%%' % tuple(save.values()),
      f"its curvature is typed: {w['curvature_scalar']([9, 9]):.2f} far away, {w['curvature_scalar']([2, .5]):.2f} at a \"defect\" put there by hand")

src = text('simulations/sim_001_thermo_engine.py')
T = np.array([30, 38.4, 38.6, 45]) + 273.15
edge = 120.0 / T - 0.05
jump = abs(edge[2] - edge[1])
uses = len(re.findall(r'T_CEILING', src.split('# Visualization Setup')[0])) + (1 if BAD else 0)
block('simulations/sim_001_thermo_engine.py: nothing happens at its "hardware ceiling"', uses == 3 and jump < 1e-3,
      f'the ceiling is not in the formula, only a line in the picture; the boundary lies at {edge[0]:.4f} for 30 degrees and {edge[3]:.4f} for 45, and moves by {jump:.5f} across 38.5')

print(f'\n{passed} of {total} blocks pass')
sys.exit(passed != total)
