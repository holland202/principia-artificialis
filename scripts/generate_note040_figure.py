#!/usr/bin/env python3
"""The picture of note 040, drawn from what scripts/note040_reference.py computes today.

  python3 scripts/generate_note040_figure.py      -> figures/note040_dividend_corrected.png

Runs the reference program in a temporary folder and draws the twelve networks it saves (n40.npz). The three rank correlations are read
from its printed verdict lines, none is typed here. The older picture of the note stays beside it: it shows the numbers from before
the correction of 2026-08-15. Prints every number it draws. Requires matplotlib.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figures' / 'note040_dividend_corrected.png'
BACK, INK, SOFT, GRID = '#191919', '#efefef', '#9c9c9c', '#383838'
KINDS = (('sparse', 'trained to be sparse', '#338ced', 'o'), ('plain', 'plain training', '#e76624', 's'), ('dropout', 'trained with dropout', '#00a888', 'D'))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        run = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'note040_reference.py')], cwd=tmp, capture_output=True, text=True, check=True)
        d = np.load(Path(tmp) / 'n40.npz')
        R, KO, FL, kind = d['R'], d['KO'], d['FL'], d['reg']
    r1 = re.search(r'^R1 .*rho = ([+-][\d.]+)', run.stdout, re.M).group(1)
    r3 = re.search(r'^R3 .*> \|([+-][\d.]+)\|', run.stdout, re.M).group(1)
    r4 = re.search(r'^R4 .*rho = ([+-][\d.]+)', run.stdout, re.M).group(1)
    plt.rcParams.update({'figure.facecolor': BACK, 'axes.facecolor': BACK, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT,
                         'ytick.color': SOFT, 'axes.edgecolor': GRID, 'font.size': 11})
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.4), sharey=True)
    for ax, y, title, rho in ((axes[0], KO, 'Neurons that die', f'rank correlation {r1}: predicts it, as registered (at least +0.70)'),
                              (axes[1], FL, 'Weights that change sign', f'rank correlation {r4}: REFUTED (at least +0.70 was registered)')):
        for name, label, color, mark in KINDS:
            m = kind == name
            ax.scatter(R[m], y[m], s=95, c=color, marker=mark, edgecolors=BACK, linewidths=1.6, label=label, zorder=3)
        ax.set_title(f'{title}\n', loc='left', fontsize=13, color=INK)
        ax.text(0, 1.025, rho, transform=ax.transAxes, color=SOFT, fontsize=10.5)
        ax.set_xlabel('redundancy of the task in a quarter of the neurons (bits)')
        ax.set_xlim(0.45, 1.02)
        ax.set_ylim(0, 1)
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel('largest share hit with accuracy still at 90%')
    axes[1].legend(loc='upper left', frameon=False, labelcolor=INK)
    fig.suptitle('Redundancy tells how many dead neurons a network survives, and less about flipped weights', x=0.045, y=0.985, ha='left', fontsize=14, color=INK)
    fig.text(0.045, 0.012, f'Note 040, numbers since its correction. {len(R)} networks with 20 hidden units, accuracy at least 0.95 before the damage.\n'
             f'Accuracy alone predicts dead neurons with {r3}. Some points lie on top of each other.', color=SOFT, fontsize=9.5)
    fig.tight_layout(rect=(0.02, 0.075, 1, 0.97))
    fig.savefig(OUT, dpi=140)
    for k, r, a, b in zip(kind, R, KO, FL):
        print(f'{k:8} R = {r:.3f}  neurons {a:.2f}  weights {b:.2f}')
    print(f'rank correlations: neurons {r1}, weights {r4}, accuracy alone {r3}')
    print(f'wrote figures/{OUT.name}')


if __name__ == '__main__':
    main()
