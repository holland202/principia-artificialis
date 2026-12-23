"""One hour and one day of PU7's flow, live and recorded, next to the secret nudges. Looked at before any result is believed."""
import argparse

import liveness as lv
import matplotlib
import numpy as np
import plant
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
    still = lambda a: on[a:a + 24, p].all() and not (made["orders"][a + 1:a + 24] != made["orders"][a:a + 23]).any()  # noqa: E731
    hours = [h for h in range(18 * DAY, 23 * DAY, 12) if still(h) and still(h - 7 * DAY)]  # the first two hours without a switch, now and a week ago
    at = hours[0]
    x = np.arange(24) * 5
    ink, blue, red, grey = "#222222", "#2a6fbb", "#c8452e", "#9a9a9a"
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.7), sharey=True)
    for ax, start, name, colour in ((axes[0], at, "Live reading", blue), (axes[1], at - 7 * DAY, "Recording from last week", red)):
        y, w = readings[start:start + 24, s], nudges[at:at + 24, p]
        ax.step(x, w * 0.8, where="mid", color=grey, lw=1.4, label="today's secret nudges")
        ax.plot(x, y - y.mean(), "o-", color=colour, ms=5, lw=2, label=name.lower())
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        ax.set_title(f"{name}: agreement {np.corrcoef(y, w)[0, 1]:.2f}", color=ink, fontsize=11, loc="left")
        ax.set_xlabel("minutes")
        ax.legend(frameon=False, fontsize=8, loc="upper right")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("flow of pump PU7, L/s from its mean")
    lo, hi = axes[0].get_ylim()
    axes[0].set_ylim(lo, hi + 0.35 * (hi - lo))
    fig.text(0.01, 0.015, "Simulated plant: EPANET on the public C-Town network. Pump speed moved by 1% up or down every 5 minutes.", color="#6b6b6b", fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(a.out, dpi=150)
    print("steps shown:", at, "to", at + 24)


if __name__ == "__main__":
    main()
