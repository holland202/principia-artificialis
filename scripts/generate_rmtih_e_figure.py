#!/usr/bin/env python3
"""The picture of RMT-IH-001 part E: the top value of the QK matrix during training, in models that copy by content, by position, or not at all.

  python3 scripts/generate_rmtih_e_figure.py      -> figures/rmtih001_partE_top_value.png

Reads the 18 registered traces in results/rmt_ih_001/partE/. Prints every number it writes into the picture. Requires matplotlib.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figures' / 'rmtih001_partE_top_value.png'
BACK, INK, SOFT, GRID, LINE = '#191919', '#efefef', '#9c9c9c', '#383838', '#338ced'
ARMS = (('repeat', 'Copies by content', 'two induction heads in every model'), ('fixed', 'Copies by position', 'no head looks at the content'),
        ('shuffled', 'Does not copy', 'the order is scrambled'))


def main():
    plt.rcParams.update({'figure.facecolor': BACK, 'axes.facecolor': BACK, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT,
                         'ytick.color': SOFT, 'axes.edgecolor': GRID, 'font.size': 11})
    fig, axes = plt.subplots(1, 3, figsize=(13, 5), sharey=True)
    for ax, (arm, title, sub) in zip(axes, ARMS):
        falls = []
        for f in sorted((ROOT / 'results/rmt_ih_001/partE').glob(f'{arm}_*.json')):
            rows = json.load(open(f))['rows']
            mean = [sum(r['top']) / 4 for r in rows]
            falls.append(max(max(mean[:i + 1]) - v for i, v in enumerate(mean)))
            ax.plot([r['step'] for r in rows], mean, color=LINE, lw=1.8, alpha=0.85)
        print(f'{arm}: {len(falls)} runs, falls {min(falls):.2f} to {max(falls):.2f}')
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
    fig.suptitle('The top value falls in both kinds of copying, so the fall is no sign of induction heads', x=0.045, y=0.985, ha='left', fontsize=14, color=INK)
    fig.text(0.045, 0.012, 'RMT-IH-001 part E. Tiny attention-only models trained from scratch, one line per seed, average over four heads.', color=SOFT, fontsize=9.5)
    fig.tight_layout(rect=(0.02, 0.05, 1, 0.97))
    fig.savefig(OUT, dpi=140)
    print(f'wrote figures/{OUT.name}')


if __name__ == '__main__':
    main()
