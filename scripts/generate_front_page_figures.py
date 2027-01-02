#!/usr/bin/env python3
"""The two pictures on the front page that are drawn from files in this repository.

  python3 scripts/generate_front_page_figures.py      -> figures/note_labels.png and figures/note044_empty_score.png

note_labels.png: one square per note, read from NOTES_INDEX.md. It stops if the index contradicts itself.
note044_empty_score.png: the two AUC values in results/reference_outputs/note044.txt, which is the recorded output of note044_reference.py.
No number is typed in here. Each picture also carries its numbers as text inside the file, and scripts/check_readme.py compares them with the
sources, so a picture that has gone stale is noticed. Requires matplotlib.
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from check_readme import auc, labels  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BACK, INK, SOFT, GRID, LINE = '#191919', '#efefef', '#9c9c9c', '#383838', '#338ced'
ROWS = (('Verified', 'Verified', 'a program here is meant to print its numbers', '#84b9f3', BACK), ('Draft', 'Draft', '', LINE, BACK),
        ('Speculative', 'Speculative', 'an idea, and labelled so', '#1b64be', INK), ('Unmapped', 'No label yet', '', '#4a4a4a', INK))
COLS = 21


def save(fig, name, numbers):
    fig.savefig(ROOT / 'figures' / name, dpi=120, facecolor=BACK, metadata={'Software': None, 'Description': numbers})
    plt.close(fig)
    print(f'figures/{name}: {numbers}')


def draw_labels():
    notes, numbers = labels()
    fig = plt.figure(figsize=(10, 8.3), facecolor=BACK)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(83, 0)
    ax.axis('off')
    ax.text(4, 7.2, f'{sum(w for _, w in notes)} of {len(notes)} notes carry a warning', color=INK, fontsize=27, va='center')
    ax.text(4, 12.6, 'Something in them failed or was wrong, and it stays on the page.', color=SOFT, fontsize=17, va='center')
    y, step = 20.5, 92 / COLS
    side = step - 0.5
    for key, name, meaning, colour, ink in ROWS:
        group = sorted((w for t, w in notes if t == key), reverse=True)
        ax.text(4, y, f'{name}: {len(group)}', color=INK, fontsize=18, va='center')
        ax.text(96, y, meaning, color=SOFT, fontsize=15, va='center', ha='right')
        y += 3.0
        for k, warned in enumerate(group):
            x0, y0 = 4 + (k % COLS) * step, y + (k // COLS) * step
            ax.add_patch(FancyBboxPatch((x0 + 0.35, y0 + 0.35), side - 0.7, side - 0.7, boxstyle='round,pad=0.35,rounding_size=0.6', fc=colour, ec='none'))
            if warned:
                ax.text(x0 + side / 2, y0 + side / 2 + 0.1, '!', color=ink, fontsize=20, weight='bold', va='center', ha='center')
        y += ((len(group) - 1) // COLS + 1) * step + 4.2
    made = re.search(r'on (\d{4}-\d\d-\d\d)', (ROOT / 'NOTES_INDEX.md').read_text(encoding='utf-8'))[1]
    ax.text(4, 79.5, f'One square is one note.  ! = a warning in its status line.  Source: NOTES_INDEX.md of {made}', color=SOFT, fontsize=13.5, va='center')
    save(fig, 'note_labels.png', numbers)


def draw_empty_score():
    own, other, numbers = auc()
    fig = plt.figure(figsize=(10, 6.4), facecolor=BACK)
    fig.text(0.04, 0.915, 'A score with no meaning can look excellent', color=INK, fontsize=25, va='center')
    fig.text(0.04, 0.835, 'The same score, tried on two tests', color=SOFT, fontsize=17, va='center')
    ax = fig.add_axes([0.04, 0.19, 0.92, 0.56], facecolor=BACK)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(2.0, -0.25)
    ax.set_yticks([])
    for tick in (0, 0.25, 0.75, 1):
        ax.axvline(tick, color=GRID, lw=1, zorder=0)
    for k, (name, value) in enumerate((('On a test built around the score', own), ('On a different test', other))):
        ax.text(0, k * 0.95 + 0.05, name, color=INK, fontsize=18, va='center', bbox=dict(fc=BACK, ec='none', pad=2))
        ax.barh(k * 0.95 + 0.42, float(value), height=0.30, color=LINE, zorder=2)
        ax.text(float(value) - 0.015, k * 0.95 + 0.42, value, color=BACK, fontsize=19, weight='bold', va='center', ha='right', zorder=4)
    ax.axvline(0.5, color=SOFT, lw=1.5, ls=(0, (6, 4)), zorder=1)
    ax.set_xticks([0, 0.5, 1], ['0', '0.5 = a coin toss', '1 = perfect'], fontsize=15, color=SOFT)
    ax.tick_params(length=0, pad=8)
    for label, place in zip(ax.get_xticklabels(), ('left', 'center', 'right')):
        label.set_ha(place)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(0.04, 0.045, 'AUC on made-up data. Source: scripts/note044_reference.py', color=SOFT, fontsize=13.5, va='center')
    save(fig, 'note044_empty_score.png', numbers)


if __name__ == '__main__':
    plt.rcParams['font.family'] = ['Inter', 'DejaVu Sans']
    draw_labels()
    draw_empty_score()
