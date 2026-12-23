"""One hour and one day of PU7's flow, live and recorded, next to the secret nudges. Looked at before any result is believed."""
import argparse

import liveness as lv
import matplotlib
import numpy as np
import plant
import run
from plant import DAY, PUMPS, SENSORS

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--out", default="one_day.png")
    a = ap.parse_args()
    files, days = plant.fetch(a.cache), 24
    nudges = lv.secret(b"picture", len(PUMPS), days * DAY, "fast")
    made = plant.run(files, days, 401, nudges, 0.01)
    readings, on = plant.measure(made["true"], 401), made["on"]
    p, s = PUMPS.index("PU7"), SENSORS.index("F_PU7")
    hours = [h for h in range(18 * DAY, 23 * DAY, 12) if on[h:h + 24, p].all() and on[h - 7 * DAY:h - 7 * DAY + 24, p].all()]
    at = hours[0]
    x = np.arange(24) * 5
    ink, blue, red, grey = "#222222", "#2a6fbb", "#c8452e", "#9a9a9a"
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for ax, start, name, colour in ((axes[0], at, "Live reading", blue), (axes[1], at - 7 * DAY, "Recording from last week", red)):
        y = readings[start:start + 24, s]
        w = nudges[at:at + 24, p]
        ax.step(x, y.mean() + w * 1.2, where="mid", color=grey, lw=1.4, label="today's secret nudges")
        ax.plot(x, y, "o-", color=colour, ms=4, lw=1.6, label=name.lower())
        quick = y - y.mean()
        agree = np.corrcoef(quick, w)[0, 1]
        ax.set_title(f"{name}: agreement {agree:.2f}", color=ink, fontsize=11, loc="left")
        ax.set_xlabel("minutes")
        ax.legend(frameon=False, fontsize=8, loc="upper right")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("flow of pump PU7, L/s")
    lo, hi = axes[0].get_ylim()
    axes[0].set_ylim(lo, hi + 0.35 * (hi - lo))
    fig.tight_layout()
    fig.savefig(a.out, dpi=150)
    print("steps shown:", at, "to", at + 24, "| switched on in both:", bool(run.LAST))


if __name__ == "__main__":
    main()
