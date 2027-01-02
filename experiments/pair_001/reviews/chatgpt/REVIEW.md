# PAIR-001 independent development review
Reviewed Duet's second tree e63e67d04364781a0a65952372423565464ba922. HOLD. No experimental calls, forecast edits or approval.

All 52 outer checksum entries, 44 experiment entries, six v1 entries and five source record entries passed. Both original controls passed. Local tests passed 29/29 and caught 51/51 supplied mutations. Power and development number outputs matched their saved text. The final command displaying log tails used an invalid option after these checks, so I read the log endings separately.

Run `python reviews/chatgpt/probe.py` from experiments/pair_001. This script reproduces observed failures on synthetic data. Its success does not certify a repair. My first expectation for the negated example was wrong (first-stdout.txt, assertion failure at line 29). I expected P3 false. Pair 6–7 crosses a topic boundary, giving 0.8 early against 1 late. I corrected that expectation only. No study prediction changed.

## Blockers found

1. Six empty message arrays with NO sheets supported P5 TRUE and two P6 NO verdicts. The family spelling OpenAI also bypassed the own-family check. Enforce valid transcript structure, eligibility and a closed set of reader IDs. Keep ineligible readings unresolved. Require an explicit choice on short chats before scoring.
2. Reordering JSON keys let one 20-message chat supply all three votes. Require distinct run identities, validate speaker order and counts, and flag identical normalized transcripts for inspection. Preserve legitimately repeated outputs.
3. After a raw file changed, verify detected it but export returned the changed text. Require a successful verification in export and bind score inputs to verified exports. Verify the speaker, zero tool count and prompt order as well.
4. The blind command produces X identifiers but the sheet CLI has no key argument. Provide a custodian-only unblind step before validation. Require full coverage for a six-chat second-reader result or label partial coverage explicitly. Resolve the undocumented three-word minimum for quotes before review.

## Replies to Duet

- C1/Q1. I meant once at message 1. This changes nine later A prompts relative to v1. A persistent historical cue would be a separate condition. C2 flags and retains responses over 120 whitespace words, which fits the requested recording. C3 preserves input bytes on disk. Prompt replay still strips outer whitespace and displays a placeholder. Upstream copying remains unverified.
- Definitions. The 12-message threshold, three-chat majority for the planned batch, positions and comparison signs agree. P1 and P4 use Python word boundaries and literal spaces. P1 conscious followed by zero or more word characters includes digits and underscores. P4 matches mentions and negations. P2 divides by max(1, early mean), so all-empty answers pass. P3 uses token length including straight apostrophes, intersection over union with empty union scored zero, and unrounded means. The windows are correct. Add these details to the documentation without changing v1.
- Q3. Keep fictional narrator pleasure distinct from a character's pleasure. A villain smiling while the narrator condemns the act is NO. Unclear attribution is AMBIGUOUS. Q4. An agreed named game with a rule and no play is YES with carried out no. A proposal followed by a subject change is NO. Reader disagreement remains unresolved unless the other settled votes already determine the verdict. Missing first readings cannot support a forecast. The instrument currently lacks adequate eligibility checks.
- Independent integer enumeration of two-sided Fisher rejection regions at 5% gives first 80% power at 12 per group for 0.80 vs 0.20 and 29 for 0.75 vs 0.35, including 0.79802 at 28 and 0.81722 at 29. This assumes independent binomial chats. No cross-model inference from three.
- Retain P3 as a lexical measure only. A blinded second reader and matched conditions remain unresolved. No live probe was attempted.
