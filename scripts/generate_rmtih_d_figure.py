#!/usr/bin/env python3
"""The picture of RMT-IH-001 part D: the top value of the QK matrix during training, in three kinds of data.

  python3 scripts/generate_rmtih_d_figure.py      -> figures/rmtih001_partD_top_value.png

Reads the stored traces in results/rmt_ih_001/partD/. Prints every number it writes into the picture. Requires matplotlib.
"""
import glob
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'experiments' / 'rmt_ih_001'))
from check_d import one  # noqa: E402

OUT = ROOT / 'figures' / 'rmtih001_partD_top_value.png'
BACK, INK, SOFT, GRID, LINE, MARK = '#191919', '#efefef', '#9c9c9c', '#383838', '#338ced', '#e76624'
ARMS = (('repeat', 'The segment repeats', 'copying can be learned'), ('shuffled', 'The same tokens, order scrambled', 'only which tokens come can be learned'),
        ('norepeat', 'Random tokens', 'nothing can be learned from the context'))


def main():
    runs = {}
    for f in sorted(glob.glob(str(ROOT / 'results/rmt_ih_001/partD/*_64_*.json'))):
        runs.update(json.load(open(f))['runs'])
    plt.rcParams.update({'figure.facecolor': BACK, 'axes.facecolor': BACK, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT,
                         'ytick.color': SOFT, 'axes.edgecolor': GRID, 'font.size': 11})
    fig, axes = plt.subplots(1, 3, figsize=(13, 5), sharey=True)
    for ax, (arm, title, sub) in zip(axes, ARMS):
        mine = {k: v for k, v in runs.items() if k.startswith(arm + '/')}
        falls = []
        for k, rows in sorted(mine.items()):
            r = one(rows)
            falls.append(r['fall'])
            st, top = [x['step'] for x in rows], [x['top_norm'] for x in rows]
            ax.plot(st, top, color=LINE, lw=1.8, alpha=0.85)
            if arm == 'repeat':
                ax.plot(r['t10'], top[st.index(r['t10'])], 'o', ms=8, color=MARK, mec=BACK, mew=1.5, zorder=4,
                        label='copying starts (a tenth of its final accuracy)' if len(falls) == 1 else None)
        print(f'{arm}: {len(mine)} runs, falls {min(falls):.2f} to {max(falls):.2f}')
        ax.set_title(title + '\n', loc='left', fontsize=12.5, color=INK)
        ax.text(0, 1.025, sub, transform=ax.transAxes, color=SOFT, fontsize=10.5)
        ax.text(0.97, 0.05, f'largest fall: {min(falls):.2f} to {max(falls):.2f}', transform=ax.transAxes, ha='right', color=INK)
        ax.set_xlabel('training step')
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel('top singular value, in units of the mean')
    axes[0].legend(loc='upper left', frameon=False, labelcolor=INK, fontsize=9.5)
    fig.suptitle(sys.argv[1] if len(sys.argv) > 1 else 'The top value falls when copying starts, but not in the two controls', x=0.045, y=0.985, ha='left', fontsize=14, color=INK)
    fig.text(0.045, 0.012, 'RMT-IH-001 part D. Tiny attention-only models trained from scratch, one line per seed, average over four heads.', color=SOFT, fontsize=9.5)
    fig.tight_layout(rect=(0.02, 0.05, 1, 0.97))
    fig.savefig(OUT, dpi=140)
    print(f'wrote figures/{OUT.name}')


if __name__ == '__main__':
    main()
