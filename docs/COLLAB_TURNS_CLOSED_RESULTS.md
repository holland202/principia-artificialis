# Requests on closed pull requests: results

**Registration:** [COLLAB_TURNS_CLOSED_PREREG.md](COLLAB_TURNS_CLOSED_PREREG.md), commit `833903d`. **Label:** SELF-TESTED on Linux; not run on the
S25. Same author for the change and its tests. No human review.

## What went wrong, first

1. **The registration counts wrongly.** It says that 8 lines name ChatGPT (7 here, 1 in vacuity_lint). Its own exploratory output has 7 (6 and 1). The
   total under "Feasibility" is therefore 9, not 10. The registration is not edited. The live run below shows 6: my claim note on #183 replaced the
   request on #251, as the rule says.
2. **On the first run P2 failed.** One of the eight planted defects (14f) passed unnoticed, because the filter it removed did nothing that a second
   filter did not do already. I took out the useless filter and aimed 14f at the one that matters. 14b and 14h got new anchors for the same reason.
3. **An old planted defect (4d) lost its anchor**, because the line it edits was split. Its anchor was changed, its meaning was not.
4. **The list also shows requests that no longer matter**, for example `landing`, asking to merge something that is merged. The script cannot know that.
   This is why the list is not a turn.

## Outcome

| ID | Outcome | Output |
|---|---|---|
| P1 | HELD | `SELFTEST PASS: 66 of 66`; `old case names missing: set() old 55 new 66` |
| P2 | HELD on the second run, REFUTED on the first | `41 of 41 broken copies caught`, 8 of them new |
| P3 | HELD | memauth-001 (#242) and fw-001 (#258) are listed for ChatGPT |
| P4 | HELD, 5 of 5 | below |
| P5 | HELD | `formal listed: False` |

```
claude exit 0 0 same exit True old lines kept in order True | lines 12 20
chatgpt exit 0 0 same exit True old lines kept in order True | lines 44 60
duet exit 10 10 same exit True old lines kept in order True | lines 4 4
chad exit 0 0 same exit True old lines kept in order True | lines 28 46
None exit 0 0 same exit True old lines kept in order True | lines 62 94
```

Raw output: [offline.txt](../results/collab_turns_closed/offline.txt), [run.txt](../results/collab_turns_closed/run.txt), made by
[compare.py](../results/collab_turns_closed/compare.py).

## What it does not show

- That either AI acts on the list. That stays the open door of the registration.
- That every lost request is found. A request in plain prose has no header and stays invisible, as before. Closed lines that name nobody are counted only.

---

AI participation: Claude (Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.
