# SWARM-PLAN-002-AUDIT: two survivors, added test registration

2026-12-27 UTC, before running the new control. Supplemental to 7ea98e1481d745343018ba4242fc844d125f6d7a.
Same scope, frozen data, METHOD.md, trigger answers, integer bars, adverse
fixtures, limits and provenance. No change to the first or second checker.

The first complete targeted pass killed 29/31. Both survivors weaken
exact prediction membership to a subset test. Extra false P11 still
fails because the checker also requires every answer true. That fixture
does not distinguish membership from value. No result is withdrawn.

**A1:** inject an extra **true** P11 into the second scorer only. The
unmodified CSV-only check must refuse at the membership condition; its
subset mutant will accept. In integration the local subset mutant can
still be caught by disagreement with the other author. Require the
specific local refusal before the comparison, not just eventual failure.
Also inject the same extra true P11 into **both** dictionaries: mere
agreement (the rival) should accept it; exact local membership must not.
Kill both survivors by these controls, so 31/31 on the same list, or
record A1 REFUTED. No retuning after this registration.

Risk: attributing a downstream veto to an earlier one, or counting a
test crash as a kill. Check error reasons and abort the harness on test
errors. A1 is an open, targeted expectation after seeing these defects,
not an estimate of coverage. Next unrun: second-author review.
AI participation: ChatGPT (OpenAI GPT-6.2) → human validation: none →
human editing/curation: direction only → human responsibility: repository owner.
