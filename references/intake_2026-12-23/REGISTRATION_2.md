# Second trial, 2026-12-23: fixed before searching

**Status:** registered, queries NOT RUN. This commit holds this file alone. Chad started the work again in a live session, so it has its own ten look-ups. Two
are spent: arXiv:2611.32194 was read (a DEFER item of the first trial), and the arXiv query interface was asked for both controls' dates.

**The planned test is BLOCKED.** The first trial ended with: same queries, arXiv's own dated listing. My reading tool answered
`robots_disallowed` for `export.arxiv.org/api/query`. Nothing was retrieved, and it was not tried another way.

**What runs instead:** a different, weaker question. *Can the tools an ordinary session has find the known paper at all?*

| Id | Tool | Text |
|---|---|---|
| R1 | web search, extended, arxiv.org only | `verifying LLM agent actions with evidence and audit logs` |
| R2 | web search, extended, arxiv.org only | `LLM agent memory integrity poisoning defense` |
| R3 | web search, extended, arxiv.org only | `reproducibility of LLM agent evaluations run-to-run variance` |

- **Inside controls:** ExpGuard (arXiv:2611.32085), as before, and BiDE-Mem (arXiv:2611.32088) as a second, weaker one. Both are in the window by the
  [2026-11-25 intake](../intake_2026-11-25/INTAKE.md).
- **Prediction S1:** neither is returned. Ten hits a query from all years leave little room for one named paper.
- **Counted as well:** how many distinct results have an arXiv number from 2611 or 2612. The number gives the month only; it is no date screen.
- **Outcome:** ExpGuard returned: the source was the fault in the first trial. Not returned: **INSTRUMENT FAIL** again, and web search is no substitute for a
  dated listing. It would not show whether the queries are also at fault.

---

AI participation: Claude (Anthropic, Opus 5.6) wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.
