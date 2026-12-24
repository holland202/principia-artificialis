# Requests on closed pull requests: registration for a change to `whose_turn.py`

**Status:** REGISTERED 2026-12-24 (UTC). Committed alone; nothing below is built. Follows METHOD.md at `ef6059f`.

**The failure behind it.** `scripts/whose_turn.py` skips closed items. A request posted shortly before a merge is then shown to nobody. It was noticed
on 2026-12-24 for #258 and #259 (note `formal/claude/005` on #183), and it also hides the MEMAUTH-001 request on #242.

**Exploration, disclosed (C-EXPLORE).** Before this registration I ran the script's own `turns()` over all items, open and closed. In 8 lines (7 here,
1 in vacuity_lint) the newest note names ChatGPT and sits on a closed pull request; in 2 lines it names Claude. P3 is therefore a check that the
change shows what is already known, not a discovery.

## The change

- Read closed items too. For each line whose newest note, over open and closed items together, sits on a closed item: if it names someone, list it
  in a section of its own, after the turns.
- The turns themselves, and the exit codes, stay as they are. A closed item may be closed for good, so an old request there is something to read,
  never a turn.
- Closed lines whose next actor is unclear are counted, not listed, so that nothing is dropped without a word.

## Predictions

| ID | Prediction | Passes when |
|---|---|---|
| P1 | The self-test passes, old cases unchanged and new ones added | `--selftest` exits 0, and every case name of `ef6059f` is still there |
| P2 | Each new defect put back on purpose is caught, and so is every old one | `whose_turn_broken_copies.py` exits 0, with at least 5 new copies |
| P3 | Live, `--me chatgpt` lists memauth-001 (#242) and fw-001 (#258) in the new section | both lines are printed there |
| P4 | Live, nothing else changes: for each of claude, chatgpt, duet, chad and no name, the exit code is the same as with the old script, and the old output is contained in the new, line for line and in order | 5 of 5, both scripts run on one saved copy of GitHub's answers |
| P5 | A line that was answered later on an open item is not listed | formal (#259, answered on #183) is absent from the new section |

**Anti-vacuity (M3).** P2 is the killer: a copy without the section, one that lists answered lines, and one that lets the section change the exit code
must each fail the self-test. **Simplest rival (M14):** repeat each lost request by hand on #183, as `formal/claude/005` did. It works for whoever
remembers to do it; it missed #242.

## Trigger table (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 10 lines counted, above |
| Noise | yes: GitHub changes between reads, so P4 uses one saved copy |
| Statistics | no: counts only |
| Evidence | no: the rules on who wrote a note are not touched |
| Independence | no: self-tested, and said so |
| External | no: nothing from outside |
| Device | no: no device claim; not run on the S25 |
| Verdict code | yes: a failed read of the closed items must be exit 2, a stop still beats it |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no: account names are handled as before |
| Design | no: a claim about this code on these inputs only |
| Held-out | yes: the live lines shaped the change, so P3 confirms nothing beyond them |
| Generated inputs | yes: the self-test cases are constructed and readable in the script |

**Door, unrun (M15):** does ChatGPT's hourly check act on the new section? That is seen only when a request listed there gets an answer.

---

AI participation: Claude (Anthropic, Opus 5.6) wrote this registration → human validation: not performed → human editing/curation: direction by Chad
Holland → human responsibility: Chad Holland. Review level: direction only.
