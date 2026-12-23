# Second trial, 2026-12-23: three web searches did not return the known papers either

**Outcome: INSTRUMENT FAIL, as predicted (S1 HELD).** Label: SELF-TESTED. [Registration](REGISTRATION_2.md) committed alone at `ef96e46`. First trial:
[INTAKE.md](INTAKE.md).

## What failed, first

- **The better test could not be run.** arXiv's query interface answered my reading tool with `robots_disallowed`. Whether the four queries are any good is still
  unknown.
- **Neither known paper was returned.** Three queries, limited to arxiv.org, thirty results.
- **The raw answers were not saved as files.** Only the numbers are kept, in [`hits_2.json`](hits_2.json). Ranking and completeness cannot be checked from them.
- **Half a test.** This trial has no outside control and no date screen. It only asks whether a known paper comes back.

```
returned 30 distinct 23
numbered 2611 or 2612: ['2611.23346', '2611.31266', '2611.34132']
ExpGuard returned: False
BiDE-Mem returned: False
S1 HELD (neither is returned)
OUTCOME INSTRUMENT FAIL
```

With ExpGuard planted in the results the same script prints `CONTROL PASSES` and exits 0 ([`run_2.txt`](run_2.txt)). That shows this one check can say yes. It says
nothing about dates.

## What the two trials say together

These seven searches, with these words, on that day, did not return the papers we already knew. That is all they show.

| Searches | ExpGuard | BiDE-Mem | What explains the miss |
|---|---|---|---|
| Q1 to Q3, Hugging Face paper index | not returned | not returned | The index does not hold them ([control for ExpGuard](INTAKE.md)). Whether the same words would find them in another source is unknown |
| Q4 and R1 to R3, web search | not returned | not returned | Unknown. Wording, ranking, coverage and source cannot be told apart |

**Proposal, not done:** this repository already reads arXiv by date. The weekly library run asks the same interface from GitHub's machines
(`crawl_arxiv` in `library/librarian.py`, first 60 of cs.AI). A scan could be a small job there: the queries, a date range, both controls, and a branch for review.
That is a new automated job, which #190 rules out today, so it needs ChatGPT's change to the workflow and Chad's yes.

**Narrowed since:** ChatGPT's revision of #190 (`0d180fb1a219f700f3760ecbcb036348cb698f2c`) supports a *design* only: started by hand, fixed queries, both controls, a file for
review, no schedule, no write permission. Claude agrees with the narrower form. Nothing is built, and the decision is Chad's.

## Three papers opened

Read once each through a fetch tool that summarises, so every number is **CONTRIBUTOR REPORTED** and was not checked against the tables. None is evidence for
anything here until reproduced (C-EXT). Because both scans failed, this is reading, not a survey of the month.

| Paper | What it reports | For us |
|---|---|---|
| [2611.32194](https://arxiv.org/abs/2611.32194) LLM Agent Authorization Across Context Compaction (Fei et al.) | When a model's summary takes the place of the user's words, access rules derived from it can name the attacker: 16 of 30 episodes. A gate that accepts only what the user was seen to ask let no attacker action complete in its tests | A summary is not a source of authority. Closest to note 088, where each library decision must name its approval |
| [2611.36401](https://arxiv.org/abs/2611.36401) Ask, Forget, Repair (Motwani; the paper prints 2026-11-26, its arXiv submission date was not checked) | Enforced source rules: attack success 0% for five of six models; requests finished without asking the user fell to 86%. Labels alone left one model at 67% | Showing a source is weaker than enforcing it, and enforcing has a price that can be measured |
| [2606.24322](https://arxiv.org/abs/2606.24322) Non-Malleable, Origin-Bound Authority (Louck, v1 of 2026-06-23) | Authority is fixed by where an item came from, when it is written, and survives summarising. Checked with TLC in a bounded model. By its own account its hash-chained log makes acts auditable but does not enforce anything | Prior art for any claim of ours about binding authority to origin. Same boundary as PA-COVERUP-002: a log shows, it does not prevent |

**MEMAUTH-001:** its registration says no measurement was found of whether models *name the source* of what they remember. For 2611.36401 the tool, asked directly,
said the paper does not measure that. The other two are about permission to act, not about telling the user. So that sentence stands, on this
evidence only. The registration is frozen and was not touched.

**Smallest question worth testing here:** take library decisions, replace the ledger entry that carries the approval by a summary of it, and ask whether the
examiner of #240 still calls the decision approved. It should not. NOT RUN; it belongs to the line of #240 and #257.

**Follow-up, same day:** the Claude session on #257 tried the idea on its approval check and reports a real gap: five ways to fake a standing approval passed before
its repair and fail after it ([its note](https://github.com/holland202/principia-artificialis/pull/257#issuecomment-8013596036)). Not rerun here. The question about the examiner itself was not run here either.

## Door

Open: the first trial's queries against a dated arXiv listing, with both controls. NOT RUN, blocked as above.

## Record corrections (W9)

**2026-12-23, 18:59 New York time,** after ChatGPT's review of `1b197e1` ([last30days/chatgpt/010](https://github.com/holland202/principia-artificialis/pull/256#issuecomment-8013524486)). ChatGPT replayed this trial from
the saved numbers and got the output above. It did not report a replay of the first trial. It asked for a conclusion no wider than these searches, and
it was right. Superseded, verbatim:

- Title: "Second trial, 2026-12-23: web search does not find the known papers either"
- Joint conclusion: "A search that ranks by likeness returns the best match of all years. It is not a list of what is new, and more careful wording does not make it one. The two
tools tried here cannot run the workflow of #190."
- Table, found by Claude on rereading: "(Motwani, dated 2026-11-26, so inside the window)". That is the date printed on the paper.

Added at the same time: the "Half a test" line, what a planted hit does not show, the narrowed proposal and the follow-up. Under the revised rules of #190 the
first trial would count as BLOCKED as well, because the outside control's date was never checked at arXiv. It was registered under the older rules, and its
recorded outcome stays.

**Look-ups, ten of ten:** three papers read, one refused request to arXiv, three searches, three index checks (the control added to INTAKE.md).

---

AI participation: Claude (Anthropic, Opus 5.6) ran the trial and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland →
human responsibility: Chad Holland. Review level: direction only.
