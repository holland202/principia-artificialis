#!/usr/bin/env python3
"""Replay the fixed-point audit of the archived chrono-geometric update."""

import argparse
import hashlib
import json

import numpy as np


DIMENSIONS = (4, 8, 16)
CURVATURE = 0.7
STEPS = 50
TOLERANCE = 1e-10
RECORDED = (
    ("HELD", "HELD", "HELD"),
    "1420beb434d3b613f8657601093708f14ed9147b3b2f3f5ddab8fb039054f118",
)


# Original function from research_notes/archive/chrono_geometric_reasoning_original.md.
def chrono_geodesic(state, curvature=0.7, steps=50):
    for _ in range(steps):
        state = np.exp(1j * curvature) * state + (1-curvature) * np.roll(state, 1)  # retrocausal roll
    return state


def relative_residual(initial, final):
    norm = np.linalg.norm(initial)
    if norm == 0:
        raise ValueError("closure requires a nonzero initial state")
    return float(np.linalg.norm(final - initial) / norm)


def find_shift_return(initial):
    """Return the first positive period of a cyclic shift."""
    state = initial
    for step in range(1, len(initial) + 1):
        state = np.roll(state, 1)
        if relative_residual(initial, state) <= TOLERANCE:
            return step
    raise RuntimeError("cyclic shift failed to return to its initial state")


def evaluate(length, update):
    positions = np.arange(length)
    modes = np.exp(2j * np.pi * np.outer(positions, positions) / length)
    minimum_residual = min(relative_residual(mode, update(mode, 1)) for mode in modes)

    constant = np.ones(length)
    alternating = (-1.0) ** positions
    constant_ratio = float(np.linalg.norm(update(constant, STEPS)) / np.linalg.norm(constant))
    alternating_ratio = float(np.linalg.norm(update(alternating, STEPS)) / np.linalg.norm(alternating))

    one_hot = np.zeros(length)
    one_hot[0] = 1
    fixed_residual = relative_residual(constant, np.roll(constant, 1))
    periodic_residual = relative_residual(one_hot, np.roll(one_hot, 1))
    period = find_shift_return(one_hot)

    return {
        "length": length,
        "minimum_residual": minimum_residual,
        "constant_ratio": constant_ratio,
        "alternating_ratio": alternating_ratio,
        "fixed_residual": fixed_residual,
        "periodic_residual": periodic_residual,
        "period": period,
    }


def original_update(state, steps):
    return chrono_geodesic(state, curvature=CURVATURE, steps=steps)


def identity_update(state, steps):
    return state


def run(update):
    lower_bound = float(abs(np.exp(1j * CURVATURE) - 1) - abs(1 - CURVATURE))
    rows = [evaluate(length, update) for length in DIMENSIONS]
    held = (
        lower_bound > TOLERANCE
        and all(
            row["minimum_residual"] > TOLERANCE
            and row["minimum_residual"] >= lower_bound - TOLERANCE
            for row in rows
        ),
        all(row["constant_ratio"] > 1 and row["alternating_ratio"] < 1 for row in rows),
        all(
            row["fixed_residual"] <= TOLERANCE
            and row["periodic_residual"] > TOLERANCE
            and row["period"] == row["length"]
            for row in rows
        ),
    )
    outcomes = tuple("HELD" if prediction else "REFUTED" for prediction in held)
    results = {
        "curvature": CURVATURE,
        "steps": STEPS,
        "tolerance": TOLERANCE,
        "residual_lower_bound": round(lower_bound, 6),
        "cases": [
            {key: round(value, 6) if isinstance(value, float) else value for key, value in row.items()}
            for row in rows
        ],
        "outcomes": outcomes,
    }
    encoded = json.dumps(results, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    digest = hashlib.sha256(encoded).hexdigest()

    print(f"original curvature={CURVATURE}, steps={STEPS}, closure tolerance={TOLERANCE:.0e}")
    print(f"dimension-independent relative residual lower bound={lower_bound:.6f}")
    print(f"N | minimum residual | constant ratio after {STEPS} | alternating ratio after {STEPS}"
          " | shift constant residual | shift impulse residual | shift impulse first return")
    for row in rows:
        print(
            f"{row['length']} | {row['minimum_residual']:.6f} | {row['constant_ratio']:.6f}"
            f" | {row['alternating_ratio']:.6f} | {row['fixed_residual']:.6f}"
            f" | {row['periodic_residual']:.6f} | {row['period']}"
        )
    for index, outcome in enumerate(outcomes, start=1):
        print(f"P{index} {outcome}")
    print(f"VERDICT {sum(held)} of {len(held)} as registered")
    print(f"DIGEST {digest}")
    return outcomes, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", action="store_true", help="replace the original map with identity")
    args = parser.parse_args()
    outcomes, digest = run(identity_update if args.sabotage else original_update)
    return 0 if (outcomes, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
