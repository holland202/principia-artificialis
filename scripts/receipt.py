#!/usr/bin/env python3
"""receipt.py — a receipt for "all tests pass".

Principia Artificialis note081. Standard library only. The same file runs
from a shell (Termux included) and inside the browser page receipt.html
(via Pyodide), so there is one engine, not two.

A passing test suite is evidence only to the degree that it was shown it
could fail. Given a piece of Python code and a test suite for it, this
engine:

  1. runs the suite on the unmodified code (the baseline must pass);
  2. builds single-fault copies of the code (mutants) by small AST edits;
  3. runs the suite against every copy and records which ones it rejects;
  4. reports the rejection rate with an exact 95% Clopper-Pearson interval,
     the residual it implies, line coverage (the rival), and every survivor.

Statuses and exit codes (command line):
  0  CAN FAIL                 baseline passed, >= 1 mutant, >= 1 killed
  1  CANNOT BE SHOWN TO FAIL  baseline passed, >= 1 mutant, none killed
  2  NOTHING RAN              no test_ function, or no mutant could be made
  3  BASELINE FAILS           a test fails on the unmodified code
  4  ENGINE ERROR             the engine itself failed (never a receipt)

Not new: mutation analysis is DeMillo, Lipton & Sayward (1978); see mutmut,
MutPy, Cosmic Ray. Mutants are not real faults (Just et al., FSE 2014): the
residual is about this engine's mutant population, not bugs in general.

Usage:
  python receipt.py CODE.py TESTS.py [--json]
  python receipt.py --demo

Provenance: Claude (Anthropic, Opus 5.5) wrote this at Chad Edward Holland's
direction, 2026-12-04 -> human validation: not performed -> human
responsibility: Chad Edward Holland. Self-tested only.
"""

import ast
import io
import json
import math
import sys

ENGINE = "receipt.py 1.0"
BUDGET = 200_000          # line events per suite run (registered in note081)
ALPHA = 0.05              # two-sided Clopper-Pearson

EXIT = {"CAN FAIL": 0, "CANNOT BE SHOWN TO FAIL": 1, "NOTHING RAN": 2,
        "BASELINE FAILS": 3, "ENGINE ERROR": 4}


class BudgetExceeded(BaseException):
    """Raised by the tracer. BaseException, so `except Exception` cannot hide it."""


# --------------------------------------------------------------------------
# Mutation operators (registered in note081; do not extend without a new
# registration)
# --------------------------------------------------------------------------

_CMP = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
        ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn,
        ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
_BIN = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div,
        ast.Div: ast.Mult, ast.FloorDiv: ast.Div, ast.Mod: ast.FloorDiv,
        ast.Pow: ast.Mult}
_AUG = {ast.Add: ast.Sub, ast.Sub: ast.Add}
_BOOL = {ast.And: ast.Or, ast.Or: ast.And}


def _short(node, limit=72):
    try:
        s = ast.unparse(node)
    except Exception:  # pragma: no cover - unparse covers all stdlib nodes
        s = type(node).__name__
    s = " ".join(s.split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _parents(tree):
    par = {}
    for node in ast.walk(tree):
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for i, child in enumerate(value):
                    if isinstance(child, ast.AST):
                        par[id(child)] = (node, field, i)
            elif isinstance(value, ast.AST):
                par[id(value)] = (node, field, None)
    return par


def _replace(par, old, new):
    parent, field, idx = par[id(old)]
    if idx is None:
        setattr(parent, field, new)
    else:
        getattr(parent, field)[idx] = new


def _sites(tree):
    """Every (walk_index, operator, detail) mutation site, in registered order."""
    nodes = list(ast.walk(tree))
    out = []
    for i, n in enumerate(nodes):
        line = getattr(n, "lineno", 0)
        col = getattr(n, "col_offset", 0)
        if isinstance(n, ast.Compare):
            for j, op in enumerate(n.ops):
                if type(op) in _CMP:
                    out.append((line, col, "COMPARE", i, j))
        elif isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            out.append((line, col, "ARITH", i, None))
        elif isinstance(n, ast.AugAssign) and type(n.op) in _AUG:
            out.append((line, col, "AUGASSIGN", i, None))
        elif isinstance(n, ast.BoolOp) and type(n.op) in _BOOL:
            out.append((line, col, "BOOL", i, None))
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            out.append((line, col, "NOT", i, None))
        elif isinstance(n, ast.Constant) and type(n.value) in (int, bool):
            out.append((line, col, "CONST", i, None))
        elif isinstance(n, ast.If):
            out.append((line, col, "IFNEG", i, None))
        elif isinstance(n, ast.Return) and n.value is not None and not (
                isinstance(n.value, ast.Constant) and n.value.value is None):
            out.append((line, col, "RETURN", i, None))
    order = ["COMPARE", "ARITH", "AUGASSIGN", "BOOL", "NOT", "CONST", "IFNEG", "RETURN"]
    out.sort(key=lambda s: (s[0], s[1], order.index(s[2]), s[3], -1 if s[4] is None else s[4]))
    return out


def _apply(code, site):
    """Return (mutated tree, before, after) for one site. Re-parses `code`."""
    tree = ast.parse(code)
    nodes = list(ast.walk(tree))
    par = _parents(tree)
    _, _, kind, i, j = site
    n = nodes[i]
    if kind == "IFNEG":
        before = "if " + _short(n.test) + ":"
        n.test = ast.UnaryOp(op=ast.Not(), operand=n.test)
        after = "if " + _short(n.test) + ":"
    elif kind == "RETURN":
        before = _short(n)
        n.value = ast.Constant(value=None)
        after = _short(n)
    elif kind == "NOT":
        before = _short(n)
        operand = n.operand
        _replace(par, n, operand)
        after = _short(operand)
    else:
        before = _short(n)
        if kind == "COMPARE":
            n.ops[j] = _CMP[type(n.ops[j])]()
        elif kind == "ARITH":
            n.op = _BIN[type(n.op)]()
        elif kind == "AUGASSIGN":
            n.op = _AUG[type(n.op)]()
        elif kind == "BOOL":
            n.op = _BOOL[type(n.op)]()
        elif kind == "CONST":
            n.value = (not n.value) if isinstance(n.value, bool) else n.value + 1
        after = _short(n)
    ast.fix_missing_locations(tree)
    return tree, before, after


# --------------------------------------------------------------------------
# Running a suite under a deterministic step budget
# --------------------------------------------------------------------------

def _test_names(tests_src):
    tree = ast.parse(tests_src)
    return [n.name for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and n.name.startswith("test_") and not isinstance(n, ast.AsyncFunctionDef)]


def _statement_lines(code_tree):
    lines = set()
    for fn in ast.walk(code_tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                if isinstance(n, ast.stmt) and n is not fn and not isinstance(
                        n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    lines.add(n.lineno)
    return lines


def _run_suite(code_tree, tests_code, names, budget, hits=None):
    """Run every test once. Return (outcome, first_failing_test, detail).

    outcome: 'pass' | 'assert' | 'error' | 'budget'
    """
    steps = [0]

    def local(frame, event, arg):
        if event == "line":
            steps[0] += 1
            if hits is not None and frame.f_code.co_filename == "<code>":
                hits.add(frame.f_lineno)
            if steps[0] > budget:
                raise BudgetExceeded()
        return local

    def tracer(frame, event, arg):
        return local

    ns = {"__name__": "receipt_target"}
    saved_out, saved_err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
    old_trace = sys.gettrace()
    sys.settrace(tracer)
    try:
        try:
            exec(compile(code_tree, "<code>", "exec"), ns)
            exec(tests_code, ns)
        except BudgetExceeded:
            return "budget", "(module load)", "step budget exceeded while loading"
        except Exception as e:  # the mutant or the tests could not load
            return "error", "(module load)", type(e).__name__ + ": " + str(e)[:120]
        for name in names:
            fn = ns.get(name)
            try:
                fn()
            except BudgetExceeded:
                return "budget", name, "step budget of %d line events exceeded" % budget
            except AssertionError as e:
                return "assert", name, ("AssertionError: " + str(e)[:120]).rstrip(": ")
            except Exception as e:
                return "error", name, type(e).__name__ + ": " + str(e)[:120]
        return "pass", None, None
    finally:
        sys.settrace(old_trace)
        sys.stdout, sys.stderr = saved_out, saved_err


# --------------------------------------------------------------------------
# Exact interval (standard library only)
# --------------------------------------------------------------------------

def _binom_cdf(k, n, p):
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0
    lp, lq = math.log(p), math.log1p(-p)
    total = 0.0
    for i in range(k + 1):
        total += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
                          + i * lp + (n - i) * lq)
    return min(1.0, total)


def clopper_pearson(k, n, alpha=ALPHA):
    """Two-sided exact interval for k successes in n trials."""
    if n <= 0:
        raise ValueError("n must be positive")

    def solve(f, target, increasing):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            v = f(mid)
            if (v < target) == increasing:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    lower = 0.0 if k == 0 else solve(lambda p: 1 - _binom_cdf(k - 1, n, p), alpha / 2, True)
    upper = 1.0 if k == n else solve(lambda p: _binom_cdf(k, n, p), alpha / 2, False)
    return round(lower, 4), round(upper, 4)


# --------------------------------------------------------------------------
# The receipt
# --------------------------------------------------------------------------

def _pct(x):
    return "%.1f%%" % (100 * x)


def issue_receipt(code, tests, budget=BUDGET, _sabotage=False):
    """Issue a receipt as a JSON-serialisable dict. Never raises on user input."""
    r = {"engine": ENGINE, "budget": budget, "alpha": ALPHA}
    try:
        code_tree = ast.parse(code)
    except SyntaxError as e:
        r.update(status="NOTHING RAN", reason="the code does not parse: %s (line %s)" % (e.msg, e.lineno))
        return _finish(r)
    try:
        names = _test_names(tests)
        tests_code = compile(tests, "<tests>", "exec")
    except SyntaxError as e:
        r.update(status="NOTHING RAN", reason="the tests do not parse: %s (line %s)" % (e.msg, e.lineno))
        return _finish(r)
    r["tests"] = names
    r["n_tests"] = len(names)
    if not names:
        r.update(status="NOTHING RAN", reason="no function named test_* was found in the tests")
        return _finish(r)

    hits = set()
    outcome, who, detail = _run_suite(code_tree, tests_code, names, budget, hits)
    stmt = _statement_lines(code_tree)
    hit = len(stmt & hits)
    r["coverage"] = {"hit": hit, "total": len(stmt),
                     "rate": round(hit / len(stmt), 4) if stmt else None}
    if outcome != "pass":
        r.update(status="BASELINE FAILS", baseline={"test": who, "detail": detail},
                 reason="a test fails on the unmodified code, so there is nothing to stand on")
        return _finish(r)

    sites = _sites(code_tree)
    r["mutants"] = len(sites)
    if not sites:
        r.update(status="NOTHING RAN", reason="no mutation site was found in the code")
        return _finish(r)

    log, by, ops = [], {"assert": 0, "error": 0, "budget": 0}, {}
    for idx, site in enumerate(sites):
        tree, before, after = _apply(code, site)
        if _sabotage:
            tree = ast.parse(code)
        out, who, detail = _run_suite(tree, tests_code, names, budget)
        killed = out != "pass"
        if killed:
            by[out] += 1
        op = site[2]
        ops.setdefault(op, [0, 0])
        ops[op][0] += 1
        ops[op][1] += int(killed)
        log.append({"id": idx + 1, "line": site[0], "op": op, "before": before,
                    "after": after, "outcome": "killed" if killed else "survived",
                    "by": out if killed else None, "test": who, "detail": detail})
    k = sum(by.values())
    n = len(sites)
    lo, hi = clopper_pearson(k, n)
    r.update(killed=k, survived=n - k, kills_by=by, kill_rate=round(k / n, 4),
             ci95=[lo, hi], residual=round(1 - lo, 4),
             operators={op: {"mutants": v[0], "killed": v[1]} for op, v in ops.items()},
             mutant_log=log,
             status="CAN FAIL" if k > 0 else "CANNOT BE SHOWN TO FAIL")
    return _finish(r)


def _finish(r):
    r["exit_code"] = EXIT[r["status"]]
    r["statement"] = _statement(r)
    return r


def _statement(r):
    s = r["status"]
    if s in ("NOTHING RAN", "BASELINE FAILS", "ENGINE ERROR"):
        return "No receipt: " + r.get("reason", s.lower()) + ". No rate is reported."
    n_t, n, k = r["n_tests"], r["mutants"], r["killed"]
    cov = r["coverage"]["rate"]
    cov_s = (" Line coverage was %s; coverage counts lines that ran, not checks that could fail." % _pct(cov)) if cov is not None else ""
    t = "test" if n_t == 1 else "tests"
    if s == "CANNOT BE SHOWN TO FAIL":
        return ("%d %s passed, and they also passed on every one of %d deliberately broken copies "
                "of the code. On this evidence the passing result does not show these tests can "
                "fail (kill rate 0 of %d, 95%% interval 0 to %s).%s"
                % (n_t, t, n, n, _pct(r["ci95"][1]), cov_s))
    left = ("Every change was noticed." if n == k else
            "%d change%s went unnoticed; %s listed below." % (n - k, "" if n - k == 1 else "s",
                                                             "it is" if n - k == 1 else "they are"))
    return ("%d %s passed. They also rejected %d of %d deliberately broken copies of the code "
            "(%s; 95%% interval %s to %s). If one fault like these were in the code, these tests "
            "could let it through up to %s of the time. %s%s"
            % (n_t, t, k, n, _pct(r["kill_rate"]), _pct(r["ci95"][0]), _pct(r["ci95"][1]),
               _pct(r["residual"]), left, cov_s))


def issue_receipt_json(code, tests, budget=BUDGET):
    """Entry point for the web page: always returns JSON, never raises."""
    try:
        return json.dumps(issue_receipt(code, tests, budget))
    except Exception as e:  # fail closed: an engine fault is never a receipt
        return json.dumps({"engine": ENGINE, "status": "ENGINE ERROR", "exit_code": 4,
                           "statement": "No receipt: the engine failed (%s: %s)." % (type(e).__name__, e)})


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------

DEMO_CODE = '''
def shipping_cost(weight_kg, express=False):
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    cost = 5 + 2 * weight_kg
    if weight_kg > 20:
        cost += 15
    if express:
        cost = cost * 2
    return cost
'''

DEMO_TESTS = '''
def test_shipping_cost_returns_a_number():
    cost = shipping_cost(3)
    assert cost > 0

def test_express_costs_more():
    assert shipping_cost(3, express=True) > shipping_cost(3)
'''


def render(r):
    w = 64
    lines = ["=" * w, "RECEIPT".center(w), ENGINE.center(w), "=" * w,
             "STATUS     " + r["status"]]
    if "n_tests" in r:
        lines.append("TESTS RUN  %d  (%s)" % (r["n_tests"], ", ".join(r["tests"])[:48]))
    if "coverage" in r and r["coverage"]["rate"] is not None:
        c = r["coverage"]
        lines.append("COVERAGE   %d of %d statement lines  (%s)" % (c["hit"], c["total"], _pct(c["rate"])))
    if "killed" in r:
        b = r["kills_by"]
        lines += ["MUTANTS    %d" % r["mutants"],
                  "KILLED     %d  (assert %d, error %d, budget %d)" % (r["killed"], b["assert"], b["error"], b["budget"]),
                  "SURVIVED   %d" % r["survived"],
                  "KILL RATE  %s   95%% CI [%s, %s]" % (_pct(r["kill_rate"]), _pct(r["ci95"][0]), _pct(r["ci95"][1])),
                  "RESIDUAL   up to %s of faults like these pass" % _pct(r["residual"])]
    lines += ["-" * w]
    words, cur = r["statement"].split(), ""
    for word in words:
        if len(cur) + len(word) + 1 > w:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    lines.append(cur)
    surv = [m for m in r.get("mutant_log", []) if m["outcome"] == "survived"]
    if surv:
        lines += ["-" * w, "UNNOTICED CHANGES"]
        for m in surv:
            lines.append("  line %-3d %-9s %s  ->  %s" % (m["line"], m["op"], m["before"], m["after"]))
    lines.append("=" * w)
    return "\n".join(lines)


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if "--demo" in argv:
        code, tests = DEMO_CODE, DEMO_TESTS
    elif len(args) == 2:
        with open(args[0], encoding="utf-8") as f:
            code = f.read()
        with open(args[1], encoding="utf-8") as f:
            tests = f.read()
    else:
        print(__doc__.split("Usage:")[1].split("Provenance:")[0].strip(), file=sys.stderr)
        return 2
    try:
        r = issue_receipt(code, tests)
    except Exception as e:  # fail closed
        print("ENGINE ERROR: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 4
    print(json.dumps(r, indent=2) if as_json else render(r))
    return r["exit_code"]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
