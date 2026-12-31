# Library intake of 2026-12-31: 1,037 candidates

**Status: NOT ON A SHELF YET. The next [library-grow](../../.github/workflows/library-grow.yml) run hands these candidates in and asks their sources.**

The library held 513 entries, and almost none of the papers that this repository cites. CITE-001 had already proposed to shelve them. This intake adds them, together with the project's own results, further public sources and [a guide for readers](../../library/README.md).

## What is in the lists

| What | Candidates | Where they come from |
|---|---|---|
| Papers | 422 | 122 cited in this repository, 48 cited in the project's working files, 176 behind an open model or dataset on these shelves, 71 widely used methods or results, 5 on looped models for a planned study |
| References | 176 | Books, articles and standards with a DOI, from accountability to thermodynamics |
| Models and datasets | 244 | License tags of 147, parameter counts of 97 |
| Records of other repositories | 23 | Claims and runs of [veritas-holo](https://github.com/holland202/veritas-holo), [veritas-companion](https://github.com/holland202/veritas-companion), [sovereign-evolution](https://github.com/holland202/sovereign-evolution), [sentinel-hai-validation](https://github.com/holland202/sentinel-hai-validation) and [veritas-science](https://github.com/holland202/veritas-science), refuted ones included |
| Lines that programs here print | 60 | 25 study programs of this repository |
| Result pages | 112 | Every results page of this repository except one, with its status |

## What was checked before, and what wasn't

- **Passed at the library's own door:** all 439 candidates whose source could be reached here. They are the models and datasets, the records, the program lines on Python 3.11 and the result pages.
- **Not asked here:** arXiv for the 422 papers. The titles of 115 come from arXiv's answers of 2026-12-24, stored for [CITE-001](../../results/cite_001/answers.json). The other 307 come from Hugging Face Papers and can differ from arXiv. A wrong one is refused at the door.
- **Not asked by the librarian yet:** Crossref for the 176 references. Their titles are copied from Crossref's own answers of 2026-12-31.
- **Rehearsed in a copy:** the hand-in, all decisions and the examiner, with 1,030 candidates and stand-ins for the answers from the web. All 7 candidates that were planted wrong were refused, the other 1,023 passed, and the examiner rebuilt every decision.
- **Never checked:** whether any of these works is right, or fits what someone cites it for.

## What stayed out

- 36 arXiv numbers that this repository cites, because no title could be confirmed today. They are listed in [arxiv_not_looked_up.json](sources/arxiv_not_looked_up.json). One of them, 2612.99999, is a made-up example.
- The licenses of 15 models and datasets, because they show no license tag.
- 3 programs of CCC-001, because they need Python 3.12 and the library runs on 3.11.
- The result page of NOTE076-X1, because its title contains code marks.
- Personal material and everything from private repositories.

## Do it again

```bash
python references/intake_2026-12-31/build_candidates.py
```

This writes `candidates.json` from the lists in [sources](sources/) and from the result pages of this repository. The weekly run does the same and hands the list in under the name in [CONTRIBUTOR](CONTRIBUTOR). What the ledger already holds is not added again. A result page that is new by then is added, so the number can grow.

## What to expect of the first run

It asks arXiv at most once every 3 seconds, so it takes about 20 to 45 minutes longer than before. Some titles will be refused, and those refusals stay in the ledger.

**Open:** how many of the 307 titles from Hugging Face Papers does arXiv confirm? 49 of 50 matched where both answers were known. Not run yet.

## Provenance

Collected and written by Claude (Anthropic, Opus 5.6) at Chad Edward Holland's direction on 2026-12-31. Human review: not performed yet.
