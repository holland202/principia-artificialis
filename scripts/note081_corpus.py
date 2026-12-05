"""note081 registered corpus: inputs only, no logic.

Committed in the note081 REGISTRATION commit, before the receipt engine
(scripts/receipt.py) or the reference harness existed. Nothing in this file
may change after registration (METHOD.md M2, M12); errors are recorded in
the note's results as deviations.

STAND-INS (M4): every function and every test suite below was WRITTEN BY
CLAUDE (Anthropic, Opus 5.5) to imitate three common styles of test suite.
They are not tests written by any real agent, team or project. They show
whether the instrument behaves as designed on suites whose strength is
known by construction. They say nothing about how often real suites are
vacuous; that question is note081's unrun door.

Suite styles:
  V  "smoke": calls the function and checks almost nothing
     (prints, isinstance, is-not-None, try/except-pass, >= 0)
  E  "example": one or two happy-path equality checks
  B  "boundary": boundaries, both branches, empty and edge inputs

CONTROLS are deliberately broken inputs for the null and refusal paths.
"""

CORPUS = {}

CORPUS["clamp"] = {
    "code": '''
def clamp(x, lo, hi):
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x
''',
    "V": '''
def test_clamp_runs():
    result = clamp(5, 0, 10)
    print("clamp ok", result)
''',
    "E": '''
def test_clamp_middle():
    assert clamp(5, 0, 10) == 5

def test_clamp_low():
    assert clamp(-3, 0, 10) == 0
''',
    "B": '''
def test_clamp_inside():
    assert clamp(5, 0, 10) == 5

def test_clamp_edges():
    assert clamp(0, 0, 10) == 0
    assert clamp(10, 0, 10) == 10

def test_clamp_outside():
    assert clamp(-1, 0, 10) == 0
    assert clamp(11, 0, 10) == 10
''',
}

CORPUS["is_leap"] = {
    "code": '''
def is_leap(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
''',
    "V": '''
def test_is_leap_returns_bool():
    assert isinstance(is_leap(2024), bool)
''',
    "E": '''
def test_is_leap_examples():
    assert is_leap(2024) is True
    assert is_leap(2023) is False
''',
    "B": '''
def test_ordinary_years():
    assert is_leap(2024) is True
    assert is_leap(2023) is False

def test_century_rules():
    assert is_leap(1900) is False
    assert is_leap(2100) is False
    assert is_leap(2000) is True
    assert is_leap(1600) is True
''',
}

CORPUS["bsearch"] = {
    "code": '''
def bsearch(xs, target):
    lo, hi = 0, len(xs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
''',
    "V": '''
def test_bsearch_returns_something():
    result = bsearch([1, 2, 3], 2)
    assert result is not None
''',
    "E": '''
def test_bsearch_finds():
    assert bsearch([1, 3, 5, 7], 5) == 2
''',
    "B": '''
def test_finds_every_position():
    xs = [1, 3, 5, 7, 9]
    for i, x in enumerate(xs):
        assert bsearch(xs, x) == i

def test_missing_values():
    xs = [1, 3, 5, 7, 9]
    for t in (0, 2, 4, 6, 8, 10):
        assert bsearch(xs, t) == -1

def test_small_inputs():
    assert bsearch([], 1) == -1
    assert bsearch([4], 4) == 0
    assert bsearch([4], 5) == -1
''',
}

CORPUS["median"] = {
    "code": '''
def median(xs):
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return (s[mid - 1] + s[mid]) / 2
''',
    "V": '''
def test_median_does_not_crash():
    try:
        median([3, 1, 2])
    except Exception:
        pass
    assert True
''',
    "E": '''
def test_median_odd():
    assert median([3, 1, 2]) == 2
''',
    "B": '''
def test_odd_and_even():
    assert median([3, 1, 2]) == 2
    assert median([4, 1, 3, 2]) == 2.5

def test_edges():
    assert median([7]) == 7
    assert median([5, 5, 1]) == 5
    assert median([-3, -1, -2, -4]) == -2.5
''',
}

CORPUS["letter_grade"] = {
    "code": '''
def letter_grade(score):
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"
''',
    "V": '''
def test_grade_is_a_letter():
    assert letter_grade(95) in "ABCDF"
''',
    "E": '''
def test_grade_examples():
    assert letter_grade(95) == "A"
    assert letter_grade(50) == "F"
''',
    "B": '''
def test_every_boundary():
    cases = {100: "A", 90: "A", 89: "B", 80: "B", 79: "C",
             70: "C", 69: "D", 60: "D", 59: "F", 0: "F"}
    for score, want in cases.items():
        assert letter_grade(score) == want, score
''',
}

CORPUS["count_vowels"] = {
    "code": '''
def count_vowels(s):
    count = 0
    for ch in s.lower():
        if ch in "aeiou":
            count += 1
    return count
''',
    "V": '''
def test_count_is_non_negative():
    assert count_vowels("hello") >= 0
''',
    "E": '''
def test_count_hello():
    assert count_vowels("hello") == 2
''',
    "B": '''
def test_counts():
    assert count_vowels("") == 0
    assert count_vowels("rhythm") == 0
    assert count_vowels("banana") == 3
    assert count_vowels("AEIOU") == 5
    assert count_vowels("Queue") == 4
''',
}

FUNCTIONS = ["clamp", "is_leap", "bsearch", "median", "letter_grade", "count_vowels"]
STYLES = ["V", "E", "B"]

# Controls for the refusal paths (P6). Each must NOT produce a kill rate.
CONTROLS = {
    # no test_ functions at all: nothing ran
    "no_tests": {"code": CORPUS["clamp"]["code"],
                 "tests": "def helper():\n    assert clamp(1, 0, 2) == 1\n"},
    # the suite fails on the unmutated code: no receipt can be issued
    "baseline_fails": {"code": CORPUS["clamp"]["code"],
                       "tests": "def test_wrong():\n    assert clamp(5, 0, 10) == 6\n"},
    # code with no mutable site: no mutants, nothing to measure
    "no_mutants": {"code": "def nothing(x):\n    pass\n",
                   "tests": "def test_nothing():\n    nothing(1)\n"},
}
