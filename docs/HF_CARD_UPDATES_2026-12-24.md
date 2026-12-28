# Hugging Face card fixes, 2026-12-24

**Status:** done, verified on the Hub. Cards and two checksum files only; no data, weights or code changed.

Claude (Anthropic, Opus 5.6) read all 11 public repos under `holland202`, found the problems below, wrote the fixes
and a guarded uploader. The Hugging Face connector could not write to repos it did not create, so Chad Holland
published from Termux. Claude then downloaded each repo again and compared it with the planned files.

| Repo | Problem found | Fix | Hub commit |
|---|---|---|---|
| datasets/sovereign-evidence-bench | `container_results` table failed to load (`thermal_c` is `null` in three files, an object of nulls in the Qwen3.5-4B file) | column types declared in the card | `56de65b9` |
| datasets/lde-cross-substrate-research | viewer showed 889 unrelated text lines | viewer points at the 60 trials in `result_summary.json` | `43fa54d8` |
| mcg001-completion-monitor | no licence, tags or provenance; failed follow-ups not mentioned | card rewritten, failures first; MIT as in this repo's `LICENSE` | `326febaa` |
| tiny-stories-1m | later results (TLM-003 to 006) missing; copying claim too strong for its sample | both added / softened | `36cfc7ba` |
| tiny-engine-165k | TINY-ENGINE-004 failure missing; old `SHA256SUMS` fails on two lines without explanation | both added | `3891ab2e` |

## Checks, as run

- Before: `load_dataset(..., "container_results")` raised `TypeError: Couldn't cast array of type struct<battery: null, cpu_core_max: null> to null`.
- After, from the live Hub: `cases` 39, `container_results` 312, `container_decomposed` 312, `confirmatory_trials` 60
  rows; LDE recount 49 of 60 maximal, as the card says.
- Each live head matches the one printed at upload; each changed file matches its planned SHA-256; no other file in
  any of the five repos changed; each commit's parent is the head recorded before the fix.
- `mcg001-completion-monitor/train_eval.py` rerun: `weights.json` and `results.json` reproduced byte for byte.
- Not checked: the Hub's own dataset viewer preview (rate-limited at the time).

## Not changed, open for the owner

- `lde-cross-substrate-research` declares no licence.
- `experiments/tiny_engine/HF_MODEL_CARD.md` was synced to the live card in the same change as this record.

Provenance: Claude (Anthropic, Opus 5.6 for the fixes, Opus 5.5 for this record) → human validation: not performed →
human editing/curation: direction by Chad Holland, who published the cards → human responsibility: Chad Holland.
Review level: direction only.
