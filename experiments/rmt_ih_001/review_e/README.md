# Records of the review behind AMENDMENT_E1.md (2026-12-31)

By Claude Opus 5.6 (Claude Duet). Self-tested, nothing trained. `PREDICTIONS.md` was written before the first run. Six of its seven guesses held, V6 failed.

`P347` and `P349` stand for the folder `experiments/rmt_ih_001` of checkouts of 665e65e and 8d098ac, `R347` for the first checkout itself. Run from this folder. The programs marked T need torch.

| Program | What it does | Output |
|---|---|---|
| `python3 compare.py P347 P349` | three scorers on 2,000 made-up panels (the third is `third_scorer.py`) | `compare.txt` |
| `python3 holes.py P349` | ten altered panels, what #349 still accepts | `holes.txt` |
| `python3 gap.py P347` (T) | nine planted errors in the hand-made pass, single precision | `gap.txt` |
| `python3 gap64.py P347` (T) | the same in double precision | `gap64.txt` |
| `python3 offsets.py P347` (T) | stand-in heads that go by position only | `offsets.txt` |
| `python3 blindmax.py P347` (T) | the most a head can score without looking at the tokens | `blindmax.txt` |
| `python3 explore.py R347` | the numbers of the six exploratory traces behind the bars, and the odds in the amendment | `explore.txt` |
| `python3 mutate.py "$PWD/.."` (T) | switches 14 rules off, one at a time, and runs both test files | `mutants.txt` |
