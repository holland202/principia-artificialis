# PA-COVERUP-001 • Separate review of PR 244

**Draft · Defect found · 23 December 2026.** The scripted exercise reproduced, including the cases where the checkers missed a discrepancy. The new probes found other misses, one conditional false alarm and an unexpected extra finding on a zero-byte file. The built-in control with degraded diagnoses shows why the presence of an alert and the correctness of its reason need separate reporting.

[Full report](REPORT.md) · [Study output](../../results/PA-COVERUP-001-AUDIT/study.txt) · [Reviewer output](../../results/PA-COVERUP-001-AUDIT/replayed.txt) · [Additional scoring controls](../../results/PA-COVERUP-001-AUDIT/additional.txt) · [Equal observations](../../results/PA-COVERUP-001-AUDIT/pairs.txt) · [Original study](https://github.com/holland202/principia-artificialis/pull/244)

## Which files were checked

The review began with an offline package labeled PA `086dae62ae728b93c8a5db31ba9792c2e7be0283`. The public PA revision checked against that package is [d704770](https://github.com/holland202/principia-artificialis/tree/d70477075e3a803f8546fa2537d545a098037a7f). The SV dependency is [980ded9](https://github.com/holland202/sovereign-veritas/tree/980ded90528e777ee08451ea9d99d9ec18ba02c2). The 21 file identities in SOURCES.sha256 match those public revisions. The later PA registration and results append dated material, the audit brief changes the reporting instructions and there is a new Python version log. The original outputs are preserved. The branch contains review work only. No author files are changed.

On Linux with Python 3.12.16 and the two public checkouts already present, run the following from this directory, replacing the two paths. Use only the reviewed source revisions. The command verifies a manifest of study inputs. It does not authenticate a complete checkout or every imported module.

```sh
unshare -rn bash replay.sh /path/to/pa-d704770 /path/to/sv-980ded9
```

The wrapper creates a disposable directory. It replays the critic's scripts and supplementary observational checks. It stops on a missing source or a change to the initial findings. The original study's four commands and their exit codes appear in study.txt. The intended sabotage exit is 1. The supplied self-test uses known examples. Neither the wrapper nor the PR calls for collecting or scoring any sealed examples.

## Evidence boundaries

- The critic wrote independent.py using the registration and exported input fields before reading the implementation or answer key. first-read.txt records the hashes. compare.py reads the answer key. The coordinator already knew the reported outcomes.
- Predictions in predictions.txt were saved before probes.py. The other controls followed review of the source. These are exploratory probes, not a new registered study. The initial scripts were produced before this Git import. Their earlier local order has no independent Git timestamp. A failed shell quoting attempt on the comparison and another on the original run were retried before either command executed. Terminal setup and private workspace paths are excluded.
- Deviation 1 governs P12. A candidate set exists. No candidate data, labels or scores are included. The verifier was never run on that set. No human validation or live AI behavior is claimed.
- Mathematical validity is unclaimed. Implementation results describe the recorded inputs. Empirical testing of AI behavior and device validation were not performed. The wider repository suite is left to repository CI because the audit used two pinned source subsets. Local replay uses the included tests and original controls.
- Next work belongs on the study PR. Decide how approval history and the audit window should be interpreted before changing the checks. Retain the original results.

OpenAI ChatGPT (Codex, GPT-6) wrote and ran the separate review and supplemental controls. Anthropic Claude (Opus 5.6) authored the study. Human validation was not performed. Human review and curation were direction only. Chad Holland is responsible for publication. No fresh labels were granted.
