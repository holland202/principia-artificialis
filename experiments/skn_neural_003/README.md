# SKN-NEURAL-003 · Eight copies or one shared network?

**Related experiment only. Not an evaluation of the byte-level holland202/tiny-stories-1m checkpoint.**
Uses the separate TLM-004 December rebuild, seed 41, token vocabulary 1024.
[Advance plan](https://github.com/holland202/principia-artificialis/commit/00730d8170db7c245300f34f9d3b01d3eef63e5a).

320 runs, 64 matched worlds. Mean finds over four missions: copies 541.00, shared 541.00, hybrid 730.64, trained 742.05, empirical rule 739.98.
All 64 paired paths identical. Primary prediction reversed: hybrid minus trained −11.41 (approx. paired 95% interval −19.30 to −3.51). Trained beat shared by 201.05 ± 11.28. Exploratory trained minus rule +2.06 ± 8.27, unresolved.

The eight separately allocated GPT weight sets and one shared reference each generate their own table of all 128 possible six-token contexts. The frozen model sees four 0/1 flags, then the last personally inspected terrain and outcome (default A0). Its next-letter preferences are **not** calibrated reward probabilities. The hybrid linearly mixes them with predicted yields. A poor result may reflect that arbitrary interface. No fine-tuning, independent model diversity, live hardware, general reasoning or speed test. Same deterministic input/output mapping makes path equality an implementation check. Weight arrays alone: 3,958,080 bytes per copy; all tables precomputed before navigation.

Each fresh 100×100 wrapping map has 8% obstacle probability. Four terrain probabilities .55/.25/.10/.02 are permuted then reversed for missions 3–4. Each task clears counts and visits. Hub pools observations each tick. Eight walkers take 80 steps, prefer locally unvisited neighbors and explore randomly 15% of the time. First arrival consumes a find, index breaks simultaneous ties. Empirical rule uses (hits+.5)/(visits+2); trained arm uses the 002 network retrained on synthetic binomial histories with seed 41. Path digest covers tick-ordered positions as little-endian uint16. No control for random label permutations beyond randomized terrain yields.

Run in a clean directory with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0:
`OPENBLAS_NUM_THREADS=1 python run.py /path/to/model.safetensors`.
Use [this specific checkpoint](https://github.com/holland202/principia-artificialis/blob/254a5f111487034dbb43bd00fe9f40f980257b8e/hf/model.safetensors); SHA-256 checked before loading. Outputs raw.csv and prints results. No model files included.
