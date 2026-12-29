# ═══════════════════════════════════════════════════════════════
# verified_model_example — test_utils.py
# Tests encoding invariants from model M1 (see DRIFT_LEDGER.md)
# ═══════════════════════════════════════════════════════════════

import numpy as np
from utils import normalize, safe_div


def test_normalize_unit_norm():
    """Invariant: normalize(x) has unit norm (for non‑zero x)."""
    rng = np.random.default_rng(42)
    for _ in range(50):
        x = rng.normal(size=10)
        y = normalize(x)
        assert np.isclose(np.linalg.norm(y), 1.0), "normalize should return unit norm"


def test_normalize_very_small_and_very_large():
    """The same invariant at the ends of the float range, where squaring alone gives 0 or infinity."""
    for x in ([1e-200, 0.0, 0.0], [1e200, 1.0], [5e-324, 0.0], [1.7e308, -1.7e308]):
        assert np.isclose(np.linalg.norm(normalize(x)), 1.0), x
    rng = np.random.default_rng(42)
    for size in rng.uniform(-320, 307, 1000):
        x = rng.normal(size=10) * 10.0 ** size
        if np.any(x) and np.all(np.isfinite(x)):
            assert np.isclose(np.linalg.norm(normalize(x)), 1.0), size


def test_normalize_keeps_the_direction():
    """A constant unit vector would pass the length tests alone."""
    x = np.array([3.0, -4.0])
    assert np.allclose(normalize(x), [0.6, -0.8])


def test_normalize_zero_vector():
    """Edge case: normalize(0) returns zero vector."""
    x = np.zeros(5)
    y = normalize(x)
    assert np.allclose(y, 0.0), "normalize(0) should return zero vector"


def test_safe_div_zero_denominator():
    """Invariant: safe_div(a, 0) == 0.0."""
    for a in [-1.0, 0.0, 3.14]:
        assert safe_div(a, 0.0) == 0.0, "safe_div should return 0.0 when b == 0"


def test_safe_div_normal_case():
    """Invariant: safe_div(a, b) == a / b for b != 0."""
    pairs = [(1.0, 2.0), (-3.0, 4.0), (10.0, 0.5), (3.0, -2.0), (1.0, 0.05), (1.0, -1e-9)]
    for a, b in pairs:
        assert np.isclose(safe_div(a, b), a / b), "safe_div should behave like normal division when b != 0"
