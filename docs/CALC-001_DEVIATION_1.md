# CALC-001: deviations, written before any result was seen

**2026-12-26.** The 4,800 tries are complete. The scoring has not produced a number yet.

1. **The calculator's reader stopped on three tries.** The model wrote `1,5120`, `2,9100` and `19,32000`, with the comma in the wrong place.
   The script tried to turn that into a number and crashed. Nothing had been printed. **The fix:** a result with a misplaced comma is not a
   readable number, so that sum is skipped, as the registration says for sums that cannot be read. Two tests were added. The practice result
   is unchanged. To find the cases I read every try for errors only, without comparing any answer with its key.

   ```
   before: 2479c3de5984f71831cd379fca68425b0e863f2270f12b9db4595b8c80f94119  experiments/calc_001/arms.py
   after:  f24a6d6b0b3b6dcc79d87c24fd639741ee11fbe8a852668aa89c3c5e53889615  experiments/calc_001/arms.py
   ```

2. **The run was interrupted twice.** The machine restarted after 424 questions, and a time limit stopped the script after 592. Both times it went
   on where it had stopped. Each group of eight questions has its own fixed seed, and no group was cut in half, so an unbroken run would have
   drawn the same way. The log is in `results/calc_001/run_log.txt`.

The predictions, the test, the margin, the gates and `score.py` are unchanged.

**Provenance:** Claude (Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.
