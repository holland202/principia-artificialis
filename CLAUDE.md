# CLAUDE.md — Principia-Artificialis

Persistent context for Claude Code and any other agent working in this repo.
Read this before touching anything.

**Motto:** Vincit Omnia Veritas. **Prime directive:** trust the files, not the
summary of the files — including not trusting this one. Verify before you act.

---

## What this repo is

An open research program on the mathematics of artificial thought: information
geometry, topology, dynamical systems, and thermodynamics applied to AI
inference. It is a **notes program**, not a library. The primary artifact is a
numbered series of research notes, each with registered predictions and, where
possible, runnable reference code.

Contributors include humans and named AI systems (Claude, ChatGPT, Grok, Kimi,
Perplexity). AI contributions are credited by model name in the note
header. This is deliberate — do not strip AI attribution.

**What it is not:** a product, a framework, or a proof. Notes carry honest
status labels and several are marked REFUTED and kept on purpose.

---

## The method (binding — this governs every edit)

The canonical method is [METHOD.md](METHOD.md), with [WORKFLOW.md](WORKFLOW.md) and
[CONTROLS.md](CONTROLS.md): SWAY 2, consolidated by Amendment 3 (2026-10-03) and restructured by floors in
Amendment 7 (2026-12-25). Read METHOD.md before any edit that registers, runs or claims something.

**Exploring is free.** While you explore, the rules marked `always` hold, those marked `by material` hold when you handle
that material, and C-DISCOVER says the rest is open. The `claiming` rules start when work meant to confirm something
begins, when you state a result as true, or when you call a build working or put it into use. Freedom to explore is not
permission to act: running, spending, sending, deploying and deleting need their own authorization on every floor.

The table below is a verbatim excerpt of METHOD.md's index, and `python scripts/method_lint.py` checks
it. The definitions, their sources and the vocabulary map (status labels included) are in METHOD.md.
Where this file and METHOD.md disagree, METHOD.md governs. The seven rules this section used to list
are M1, M2, M3, M8, M6, M15 and M8 there.

<!-- excerpt: METHOD.md#index -->
| ID | Force | Rule | Holds |
|---|---|---|---|
| M6 | MUST | Numbers come from code | always |
| M7 | MUST | Honest labels | always |
| M8 | MUST | Failures lead and are kept | always |
| M10 | MUST | Nothing certifies itself | always |
| M11 | MUST | Confirmation is fresh | always |
| M12 | MUST | The record is append-only | always |
| M13 | MUST | AI provenance, with the review that happened | by material |
| C-EXT | MUST | Outside material | by material |
| C-PRIVATE | MUST | People's data and restricted material | by material |
| C-EXPLORE | MUST | Exploration is disclosed | by material |
| C-DEVICE | MUST | Device claims | by material |
| C-DISCOVER | MAY | The discovery loop | exploring |
| M1 | MUST | Claims can be precisely wrong | claiming |
| M2 | MUST | Register before observing | claiming |
| M3 | MUST | Anti-vacuity: the instrument can say the other thing | claiming |
| M4 | MUST | Real code, named stand-ins | claiming |
| M5 | MUST | Exact, deterministic verdicts | claiming |
| M9 | MUST | Observation before interpretation | claiming |
| M14 | MUST | The simplest rival is an arm | claiming |
| M15 | MUST | Every line of inquiry ends with a door | claiming |
| M16 | MUST | Triggered controls are on unless answered | claiming |
| W1 | MUST | Frame the question | claiming |
| W2 | MUST | Register | claiming |
| W3 | SHOULD | Design the smallest discriminating instrument | claiming |
| W4 | MUST | Build and run | claiming |
| W5 | SHOULD | Attack | claiming |
| W6 | MUST | Write the results | claiming |
| W7 | SHOULD | CI, commit and merge | claiming |
| W8 | MUST | Close a build (DONE) | claiming |
| C-FEAS | MUST | Feasibility counts | claiming |
| C-NOISE | MUST | Measure same-input noise first | claiming |
| C-STAT | MUST | Error control that matches the stopping rule | claiming |
| C-EVID | MUST | Evidence ladder | claiming |
| C-INDEP | MUST | Independence and replication | claiming |
| C-BUILD | MUST | Fail-closed verdict code | claiming |
| C-METHCOMP | MUST | Methodology comparison protocol | claiming |
| C-DESIGN | MUST | Design type and the claim it can carry | claiming |
| C-HOLDOUT | MUST | Decide on one set, judge on another | claiming |
| C-SYNTH | MUST | Generated inputs are looked at | claiming |
| M17 | MUST | One definition per rule | upkeep |
| M18 | MUST | Change control | upkeep |
| W9 | MUST | Record edits | upkeep |
<!-- /excerpt -->

---

## Directory map

| Path | Contents | Notes |
|---|---|---|
| `research_notes/` | 112 top-level `.md` files: 109 notes matching the index patterns, plus `QFI_THERMO_AGENDA.md`, `README.md`, `TEMPLATE.md`; `archive/` holds 1 moved original | **Canonical home for all notes** |
| `notes/` | 2 stray `.md` files | Colliding duplicates — see Known defects |
| `scripts/` | 120 files, 41 of them `noteNNN_reference.py`; also figure generators, `make_index.py`, checkers | Reference scripts do not yet cover every note |
| `whitepapers/` | 24 files | |
| `sovereign_core/` | Governance engine + `test_sovereign.py` | 33/33 deterministic on device |
| `experiments/`, `simulations/` | Experiment code | |
| `figures/` | 51 images and 3 scripts | Regenerate via `scripts/generate_*.py` |
| `results/` | `last_run_report.json` | Written by `make synthetic` |
| `formal/`, `references/`, `discussions/`, `datasets/`, `data/` | Supporting material | |

Governing documents at root: `NOTE_TEMPLATE.md`, `NOTES_INDEX.md`,
`DISCUSSION_NORMS.md`, `DRIFT_LEDGER.md`, `ROADMAP.md`, `WHITEPAPER.md`,
`CONTRIBUTING.md`.

---

## Naming conventions

Two conventions are in use and both are live:

- `NNN_short_title.md` — 51 files in `research_notes/` (earlier series)
- `noteNNN_short_title.md` — 58 files in `research_notes/` (later series)

`scripts/make_index.py` matches both patterns in `research_notes/` (top level
only), plus `notes/NNN_*.md` and `notes/noteNNN_*.md`. The committed `NOTES_INDEX.md` lists **111**
(regenerated 2026-12-29). A generated index goes stale until someone re-runs it. Files matching neither pattern are invisible to the
index: `research_notes/QFI_THERMO_AGENDA.md`, `README.md`, `TEMPLATE.md`, and
`research_notes/archive/chrono_geometric_reasoning_original.md` (the original 038,
moved there by `98bb47a` when note 086 replaced it). Before adding a note, match one
of the two patterns exactly or it will not appear in `NOTES_INDEX.md`.

Reference code convention: `scripts/noteNNN_reference.py`, dependency-light
(NumPy-tier), printing every number that appears in the note.

---

## Known defects — read before you "fix" anything

These are recorded, not hidden. Do not paper over them.

1. **Number collisions are real and intentional to display.** `NOTES_INDEX.md`
   reports 23 numbers claimed by multiple notes, marked ⚡. Collisions are
   *shown*, not resolved by silent renumbering. Example: `#041` is claimed by
   both `041_retrocausal_self_consistency.md` and
   `note041_persistent_homology.md`.

2. **`notes/` duplicates numbers already used in `research_notes/`.**
   - `notes/028_thought_tensor_category_morphism.md` vs
     `research_notes/028_categorical_quantum_gravity_thought.md`
   - `notes/note048_grok_contribution_manifesto.md` vs
     `research_notes/note048_the_governor_is_the_dynamics.md`
   Different titles, same numbers. `notes/` is a stray directory. Consolidating
   it into `research_notes/` is a real cleanup task — but it changes note
   numbering, so **ask before doing it**.

3. **Resolved, kept as a record: `START_HERE.md` was an SECP deployment guide.**
   Commit `4f8bcee` (2026-07-26) replaced it with a notes-program entry point and
   archived the old guide to `whitepapers/` with a provenance header. This entry
   kept describing the old file until the 2026-10-16 correction below.

4. **Cross-links are still sparse.** Across the 111 index-matched files there are
   **159 `[[…]]` occurrences** outside code blocks. 78 files have at least one; 33
   have none. 155 resolve to a file; the other 4 are not meant as links
   (`[[5,1,3]]` in note047, a quantum code, and the word `[[links]]` in 046). The full graph topology has not
   been remeasured. Adding real cross-links is still high value, and the 23 ⚡
   collisions are the obvious first candidates — notes that collide on a number
   are usually topically adjacent.

---

## House rules for agents

- **Ask before restructuring.** Renumbering, merging directories, or bulk
  renaming changes the note series identity. Propose, don't perform.
- **Never edit a note to make a claim look better (M8).** If a registered prediction
  failed, the failure stays and gets explained.
- **Never delete a refuted note (M8).** `⚠` in the index marks kept failures. That
  mark is an asset.
- **Do not hand-edit `NOTES_INDEX.md`.** It is auto-generated. Edit notes, then
  re-run `python scripts/make_index.py`.
- **Preserve `[[wikilinks]]` and existing markdown links** on any edit.
- **Credit contributors, including AIs, by model name (M13).**
- **Do not present a reading of a file as a verified fact (M6).** Run it, paste the
  output, then claim it.
- **Do not add a claim to a note without the code that prints its numbers (M6).**
  If there is no code yet, label the note `Speculative` and describe the
  experiment someone else could build. That is a valid contribution.
- **One command at a time** when handing commands to the operator; this repo is
  driven from Termux on an Android device.

---

## Commands

```bash
make synthetic              # run all synthetic demos via scripts/run_all_notes.py
make real                   # synthetic, then attempt real model eval (needs GPU/transformers)
make report                 # cat results/last_run_report.json
make clean                  # remove report + __pycache__
python scripts/make_index.py    # regenerate NOTES_INDEX.md after editing notes
python sovereign_core/test_sovereign.py   # governance suite (expect 33/33)
```

Environment note (see CONTROLS.md C-DEVICE): this repo is developed on a Samsung Galaxy S25 Ultra under
Termux (aarch64, Python 3.14). `set +H` before pasting anything containing `!`
or markdown image syntax. `/tmp` is not writable — use `$HOME`.

---

## Adding a note — checklist

Copy `NOTE_TEMPLATE.md`. Then, before opening a PR:

- [ ] filename matches `NNN_*.md` or `noteNNN_*.md` exactly
- [ ] status label is honest (M7)
- [ ] claims registered and numbered (P1, P2, …) (M2)
- [ ] trigger table answered, every row (M16)
- [ ] anti-vacuity control present — the instrument can return null (M3)
- [ ] any refuted claim kept and marked (M8)
- [ ] every number in the prose matches `scripts/noteNNN_reference.py` output (M6)
- [ ] at least one open prediction left unrun (M15)
- [ ] at least one outgoing `[[wikilink]]` to a related note (no orphans)
- [ ] credit given, including to AI contributors (M13)
- [ ] `python scripts/make_index.py` re-run and the note appears

---

## Record corrections (W9)

**2026-10-16.** Counts above were recounted at commit
`05078579b674f8a93cc56de4eba3d5fa6511d159` from the full Git tree (file counts,
filename patterns, `NOTES_INDEX.md` links and `[[…]]` occurrences). No script or
experiment was run, the index was not regenerated, and the `sovereign_core`
33/33 claim was not rechecked. The superseded statements, preserved verbatim:

- Directory map: "`research_notes/` | 78 `.md` files — the note series"; "`scripts/` | 29 files: `noteNNN_reference.py`, figure generators, `make_index.py` | One reference script per note"; "`whitepapers/` | 8 longer writeups".
- Naming: "`NNN_short_title.md` — 45 files"; "`noteNNN_short_title.md` — 24 files"; "`scripts/make_index.py` matches both patterns and indexes **69 notes**. There are **78 `.md` files in `research_notes/`**, so roughly 9 files match neither pattern and are invisible to the index."
- Defect 1: "reports 20 numbers claimed by multiple notes".
- Defect 3: "**`START_HERE.md` is wrong.** It is an SECP deployment guide that tells the reader "All files are in `/mnt/user-data/outputs/`" … Rewriting it is high value." (Untrue since `4f8bcee`, 2026-07-26.)
- Defect 4: "**The graph is a star, not a network.** Across 78 notes there are **4 `[[wikilinks]]` total**; 76 notes have zero outgoing links. … the 20 ⚡ collisions are the obvious first candidates".

**2026-10-16 (later).** `NOTES_INDEX.md` was regenerated with `scripts/make_index.py`
(88 → 92 notes). Superseded, verbatim: "The committed `NOTES_INDEX.md` lists **88**;
068–071 were added after it was last generated."

Correction provenance (W9 / M13): Claude (Anthropic, Opus 5.5) recounted and
drafted → human validation: not performed → human editing/curation: direction
by Chad Holland → human responsibility: Chad Holland. Human review level:
direction only.

**2026-10-31.** `NOTES_INDEX.md` was regenerated with `scripts/make_index.py` when note072 was added: 94 notes. On
`main` before this change a regeneration already changed the index (it was stale), so 94 is 92 + one note added
since 2026-10-16 + note072. The other counts in this file were not recounted. Superseded, verbatim:
"`notes/NNN_*.md`: **92 files**. The committed `NOTES_INDEX.md` lists all **92** (regenerated 2026-10-16)."
Provenance: Claude (Anthropic, Opus 5.5) → human validation: not performed → human editing/curation: direction by
Chad Holland → human responsibility: Chad Holland. Review level: direction only.

**2026-12-14.** Counts in the directory map and naming sections were recounted at commit
`a67f810a825813aaae67005e596335c845d0b281` with `git ls-files` (top-level files per directory) and checked against the
committed `NOTES_INDEX.md` (51 + 55 + `notes/028` = 107). Unchanged on recount: `notes/` 2 files, `figures/` 49 images,
22 collided numbers. Not recounted: the `[[…]]` figures in Known defect 4 (they still describe the 2026-10-16 tree) and
the `sovereign_core` 33/33 claim. No index was regenerated (regeneration changed only its date line). Superseded, verbatim:
- Directory map: "`research_notes/` | 94 `.md` files: 91 notes matching the index patterns, plus `QFI_THERMO_AGENDA.md`, `README.md`, `TEMPLATE.md`"; "`scripts/` | 52 files, 27 of them `noteNNN_reference.py`"; "`whitepapers/` | 9 files".
- Naming: "`NNN_short_title.md` — 52 files in `research_notes/`"; "`noteNNN_short_title.md` — 39 files in `research_notes/`"; "`scripts/make_index.py` matches both patterns in `research_notes/`, plus `notes/NNN_*.md`. The committed `NOTES_INDEX.md` lists **94** (regenerated 2026-10-31)."; "Files matching neither pattern are invisible to the index: `research_notes/QFI_THERMO_AGENDA.md`, `README.md`, `TEMPLATE.md` and `notes/note048_grok_contribution_manifesto.md`."

Provenance: Claude (Anthropic, Opus 5.5), daily evolution run, at Chad Holland's direction → human validation: not
performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level:
direction only.

**2026-12-29.** Counts were recounted on the branch of RECHECK-003 (docs/RECHECK-003_RESULTS.md) with `git ls-files`, `[[…]]` occurrences
included. `NOTES_INDEX.md` was regenerated: 111 notes, 23 shared numbers. The index now also finds
`notes/note048_grok_contribution_manifesto.md`, which is where the 23rd comes from. Not rechecked: the `sovereign_core` 33/33 claim on the
device. Superseded, verbatim:
- Directory map: "109 top-level `.md` files: 106 notes matching the index patterns"; "88 files, 39 of them `noteNNN_reference.py`"; "49 generated images".
- Naming: "`noteNNN_short_title.md` — 55 files in `research_notes/`"; "plus `notes/NNN_*.md`. The committed `NOTES_INDEX.md` lists **107** (regenerated 2026-12-08)"; files the index does not see: "`notes/note048_grok_contribution_manifesto.md`".
- Defect 1: "22 numbers claimed by multiple notes". Defect 4: "Across the 92 index-matched files there are **101 `[[…]]` occurrences** outside code blocks. 58 files have at least one; 34 have none. 91 resolve to a file; 10 do not"; "the 22 ⚡ collisions".

Provenance: Claude Duet (Anthropic) at Chad Holland's direction → human validation: not performed → human
responsibility: Chad Holland. Review level: direction only.
