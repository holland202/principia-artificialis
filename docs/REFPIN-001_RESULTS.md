# REFPIN-001: results

## Deviation D1, registered 2026-12-24 before the change it describes

**P4 is REFUTED.** On GitHub's runner 37 of 38 scripts matched (run 51561378310, commit `0276764`):

```
DIFFERS note055: line 11
    record: epoch  10  val MSE 9.944986e-04
    output: epoch  10  val MSE 9.944978e-04
37 of 38 match their records (34 byte for byte)
```

To see how far this goes, 35 scripts (not the three slow ones) were run here with numpy told to act as if on three other processors. Two of them (Haswell,
Zen) gave the same bytes. The oldest (Nehalem, no AVX) differed in three scripts:

- note022 and note046 print rounding noise, such as `7.286e-33` and `3.3e-16`. Its digits mean nothing.
- note055 trains a small network. Its losses move with the processor, by up to 0.6% (`-2.5233` and `-2.5095`). No verdict word moved.

**The change.** Two allowances are added, and nothing else changes:

1. Two numbers that are both smaller than 1e-12 in size count as equal.
2. note055 alone, by name: a number with a decimal point may differ by 2% of the larger one. Its words and integers must still be equal.

**Chosen after looking**, so these runs do not count for it. Judged on fresh ones:

- **P7:** the next run on GitHub's runner matches 38 of 38, and so does a processor setting not used so far (Sandybridge, with Python 3.11 and numpy 1.26.4) on
  the 35 faster scripts. Wrong if any script differs.
- **P8:** the planted faults, run again with the new rule, give at most 5 fewer GREEN-CHANGED than the first run. Wrong if more are lost.
- The self-test gets a passing and a failing case for each allowance, and the broken copies one for each. All caught, or it is said here.

**Found while building D1 (same day).** The registered rule had a hole. "One unit in the last printed place" was taken from the coarser of the two
numbers, and the last place of `0.0e+00` is 0.1. So an error that went from `0.0e+00` to `9.0e-02` would have passed. A new self-test case
("small, but not noise") failed and showed it. The finer of the two last places counts now. The first list of 19 broken copies was worthless for the same
reason: the honest script failed its own self-test, so every copy was "caught". That list now refuses to start unless the honest script passes.
