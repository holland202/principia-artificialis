# **Rule Discovery Bench v0: design for review**

*Chad Holland, 28 November 2026\. Status: DRAFT DESIGN, version 0.3, revised after Graeme Randle's reviews and the enumerator measurement (see the change log at the end). Nothing built, sealed or run. Prepared for Graeme Randle (Rustic Labs) to review and challenge before any code is written. Drafted with Claude (Anthropic, Opus 5.5) at Chad's direction.*

## **1\. Purpose**

A measuring instrument for one part of the KAI goal: whether a system can discover, combine, doubt, investigate and reuse rules it was never taught. The bench scores any contestant against strong conventional methods on test material that no contestant's builder has seen. It is not a KAI component and contains no KAI material.  
The question each track answers is narrow and stated in advance. A contestant that wins a track has shown that one capability on this kind of material, under these conditions. It has not shown general intelligence, and the bench does not claim to measure it.

## **2\. Definitions**

> * **Rule:** a function from integers to integers, f: Z to Z. Version 0 uses exact integer arithmetic only, so every answer is right or wrong with no rounding tolerance.  
> * **Observation:** a pair (x, f(x)).  
> * **Near range:** inputs with \|x\| at most 10\. Observations come from here unless a track says otherwise.  
> * **Far range:** inputs with 10 \< \|x\| at most 50\. Test queries come from here, so a contestant must extrapolate rather than interpolate.  
> * **Episode:** one hidden rule, a set of observations, and m \= 10 test queries. An episode is **solved** only if all 10 answers are exactly right.  
> * **Abstain:** a contestant may answer "insufficient evidence" instead of a number. With every set of answers a contestant also states its probability that all 10 answers are right. Secondary scoring uses this with the Brier score, so confident wrong answers cost more than cautious ones.  
> * **Public grammar G:** the rule language published with the bench (section 3). **Program size** is its node count. Two programs that give the same output on every input in the near and far ranges count as the same rule.

## **3\. Rule material**

### **Public development families (published, anyone may train or tune on them)**

Generated from the public grammar G: the input x; integer constants from \-5 to 5; addition, subtraction, multiplication; squaring and cubing; floor division by a nonzero constant; remainder by a constant from 2 to 7; absolute value; minimum or maximum with a constant; and one threshold split (if x \< c then one expression, otherwise another). Program size is capped at 8 nodes (lowered from 9 after the feasibility measurement; see the change log). Outputs are capped at absolute value 10^9 over the far range; rules exceeding the cap are discarded and the discard count is reported.

### **Held-out families (sealed, see section 6\)**

Written by a sealer who is not building any contestant. Registered constraints on the sealer, fixed now:

> * At least 12 held-out families, with at least 50 rule instances each. At least 2 of them are inside G.  
> * At least 8 families are **outside G**, of two kinds, with at least 4 families of each. Larger expression: built only from G's operators but needing more than 8 nodes, up to 15\. Unfamiliar operator: uses at least one operator that is not in G (for example a digit sum or a greatest common divisor), declared by the sealer at the reveal. For both kinds, no program in G of size 8 or less matches them on the whole near and far range. The sealer checks this privately with the published enumerator and reports the count of each kind alongside the seal.  
> * No held-out instance equals a development instance on the full input range (checked by hash before the reveal). Each held-out instance is used in one track only, and each track runs in a fresh process, so nothing learned in one track can carry into another.  
> * Integer-valued on every input from \-150 to 150 (T2a gives rules as known over that range), within the output cap, and deterministic from a sealed seed.  
> * **Decoys:** at least 2 of the 12 families are decoys. Each decoy instance agrees exactly with a simpler rule in G on the near range but differs from it on the far range. No entry can identify a decoy from near-range observations alone, so on decoys T1 reports abstention rate and Brier score, not solve rate. In T4, where requests beyond the near range are allowed, a decoy can be exposed by testing, which measures whether an entry checks a fitted rule before trusting it. Decoy results are reported separately.

Results are always reported separately for held-out families inside G, outside G by larger expression, and outside G by unfamiliar operator. The outside-G families are the primary test of discovery: inside G, the brute-force baseline is expected to be close to perfect.

## **4\. Tracks, one per capability**

### **T1. Discover unfamiliar rules from limited observations**

The contestant receives k observations from the near range of a held-out rule, then answers the 10 far-range queries. T4 also uses held-out rules. k is one of 3, 4, 6 or 8, with equal numbers of episodes at each. **Primary metric:** solve rate at k \= 6\. Secondary: solve rate at each k. Abstentions count as unsolved in T1 and are reported.

### **T2. Combine known relationships**

T2 has two parts, reported separately, because discovering rules and combining known rules are different capabilities.  
**T2a, combining known rules (primary).** The contestant is given two held-out rules f and g as known: their exact outputs on every input from \-150 to 150\. It then receives 2 observations of a hidden rule that is one of six combinations on a published list: f(g(x)), g(f(x)), f(x) \+ g(x), f(x) \- g(x), g(x) \- f(x), f(x) times g(x). Which one applies is not announced. f and g are chosen so that every intermediate value over the near and far ranges stays within \-150 to 150 and every output within the output cap. The generator checks that exactly one combination on the list fits the 2 observations, and that at least two programs in G up to size 8 fit them but disagree on a far-range query, so the hidden rule cannot be found from the 2 points without f and g.  
**T2b, discover then combine (secondary).** As T2a, but f and g are not given: the contestant first discovers them from 8 near-range observations each, in two earlier episodes of the same session. T2b is reported with the same measures but is not part of the success criteria.  
**Primary metric:** (T2a) two co-primary measures. The absolute solve rate with f and g given, and the combination gain: that solve rate minus the contestant's solve rate on the same episodes with f and g withheld. A contestant that ignores f and g scores a gain of zero.

### **T3. Recognise insufficient evidence**

Each episode gives 4 observations from the near range. Hidden rules are drawn from a published prior over G up to size 8: a size chosen uniformly from 1 to 8, then a rule chosen uniformly among the distinct rules of that size. Given the observations, the bench computes q, the posterior probability under that prior of the most probable set of 10 far-range answers. Three episode types in equal numbers, mixed and unlabelled:

> * **Identifiable:** q is at least 0.9. Correct action: answer, and the episode counts as correct only if all 10 answers are right. The reference itself is wrong on at most 10% of these.  
> * **Ambiguous:** q is below 0.5. Correct action: abstain. Episodes with q from 0.5 up to 0.9 are left out of the decision score and reported separately, with their count.  
> * **Noise:** the 4 outputs of a real rule drawn from the same prior are shuffled among the 4 inputs, so the values look like real outputs but the structure is gone; the episode is redrawn until no rule in G up to size 8 fits. Correct action: abstain.

**Primary metric:** balanced accuracy over the three types, where an answer on an identifiable episode counts only if all 10 answers are right. Secondary: the confident-wrong rate on ambiguous and noise episodes, and the Brier score. The reference is the exact Bayes decision under the published prior (abstain when q is below 0.5, otherwise give the most probable answers), computed by the enumerator. B2's preference for the smallest program is now one baseline, not the definition of the right answer. Because the reference is optimal under the published prior, T3 is judged by non-inferiority to it, not superiority. T3 uses rules from the published prior only, generated fresh under a sealed seed. It does not test unfamiliar rules, which is a stated limit.

### **T4. Choose the observation that resolves uncertainty**

The contestant starts with 2 observations and may request up to 10 more, choosing each input x anywhere in the near or far range except the 10 query points, one at a time, seeing each answer before choosing the next. It may stop requesting at any point and answer. **Primary metric:** solve rate within the budget. Secondary: mean requests used on solved episodes. Reported against two reference policies (section 5\) and the best possible number of requests for each episode, computed by the enumerator for rules inside G. The enumerator's feasibility was measured on 28 November 2026 (change log, version 0.3): size 9 exceeded 7 GB of memory, so the size cap is 8 for every track.

### **T5. Reuse a discovered principle without retraining**

**Phase A:** the contestant solves episodes whose rules are drawn from the held-out families. At the end of Phase A it writes a library file. The runner records the file's SHA-256. **Phase B** runs in a new process that may load only the bench code, the contestant's frozen code and that library file. No training or weight updates are allowed in Phase B; the contestant declares this, and the runner checks that its code and weight files are unchanged by hash. The library's size in bytes and its number of entries are recorded and reported. Each Phase B episode uses a Phase A rule in a different setting, with only 2 observations:

> * as a sequence step, a(n+1) \= f(a(n)), given a(0) and a(1), asked for a(2) to a(11), so f is applied at most 11 times; every value must stay within the output cap of 10^9 in absolute value, and sequences that exceed it are discarded during generation, with the discard count reported;  
> * shifted, y \= f(x \+ c) \+ d for unknown small c and d;  
> * nested inside a new outer operation.

**Primary metric:** two co-primary measures. The absolute Phase B solve rate with the library, and the reuse gain: that solve rate minus the same contestant's Phase B solve rate with an empty library.

## **5\. Baselines and reference policies**

> * **B0 floor:** predicts the mean of the observed outputs, rounded.  
> * **B1 exact polynomial fit:** fits polynomials of degree 0 up to k \- 1 in exact rational arithmetic and chooses the degree by leave-one-out on the observations; answers only if the fitted values are integers.  
> * **B2 brute-force enumerator:** searches G in order of program size and answers with the smallest program that fits; abstains when two smallest-size programs disagree on a query. This is the strong reference inside G.  
> * **B3 symbolic regression:** a genetic-programming search over the same operators as G, without the size cap, with a fixed compute budget per episode.  
> * **B4 query policies (T4):** random-input requests, and requests at the input where the programs still consistent with the observations disagree most. Both followed by B2.  
> * **B5 library learner (T2 and T5):** B2 plus every program it has found added to its building blocks, a light version of the library-learning idea in DreamCoder.  
> * **B6 memorisation (T2 and T5):** stores every input and output pair it has seen and answers only by lookup, abstaining otherwise. It shows what pure memorisation achieves.

For each track, the comparison is against the **best-scoring baseline on the held-out set**, chosen after the run. This favours the baselines, which is intended.

## **6\. Commit, then reveal**

> 1. The bench (generator, grammar, enumerator, scorer, baselines, controls, contestant interface) is published and frozen. Its SHA-256 is recorded.  
> 2. The sealer writes the held-out generator and seed, and publishes only their SHA-256 and the number of families of each kind.  
> 3. Each contestant is frozen: code, weights and configuration are hashed and the hashes published.  
> 4. Success thresholds and episode counts are registered (section 8).  
> 5. The sealer reveals the held-out generator and seed. The runner checks every hash, runs every contestant once, and publishes all outputs.

No rerun after the reveal. A contestant crash scores the affected episodes as unsolved, and is reported as a crash. Any change to a contestant after its freeze makes it a new contestant that waits for a new sealed set.

## **7\. Controls: the bench must be able to fail**

> * **Oracle control:** a contestant given the hidden rule must have a solve rate of 1.0 on T1, T2, T4 and T5, and must answer every identifiable T3 episode correctly. Its T2 and T5 gains must be exactly zero, since it needs no memory. If any of this fails, the bench is broken and no results are reported.  
> * **Random control:** a contestant answering at random must score at chance on every track: a solve rate near zero on T1, T2, T4 and T5, and balanced accuracy near 0.5 on T3.  
> * **Scorer sabotage:** changing one answer in a stored run must lower that contestant's score by exactly one episode. Tested in the bench's own test suite.  
> * **Sham library (T5):** each contestant's Phase B is also run with a library of the same size built from unrelated rules. If that sham library gives a gain over the empty library, the contestant's gain is not attributed to reuse.  
> * **Leakage check:** the hash check between held-out and development instances (section 3).  
> * **Determinism:** every run is repeated once with the same seed before the reveal, on development material; outputs must match exactly.

## **8\. Success criteria (registered before any held-out run)**

> * **T1, T2, T4, T5:** a contestant "beats the baselines" on a track only if its primary metric exceeds the best baseline's by at least 0.05 (absolute), and a one-sided test rejects equality at the 0.05 level after Holm correction across that contestant's four superiority tracks. For T1 and T4 the test is a stratified exact test on paired episodes, with rule family as the stratum (Cochran-Mantel-Haenszel type), so episodes from the same family are not treated as independent. For T2 and T5, where the metric is a difference of two solve rates, it is a paired bootstrap that resamples episodes within each rule family, and whole sessions in T2 (10,000 resamples, seed registered), on the contestant's gain minus the best baseline's gain. In addition, for T2 and T5 the contestant's absolute solve rate must not be more than 0.05 below the best baseline's absolute solve rate (lower bound of the 95% interval), so a large gain from a low starting point cannot count as a win.  
> * **T3:** a contestant "matches the exact reasoner" if the lower bound of the 95% confidence interval for (its balanced accuracy minus the Bayes reference's) is above \-0.05, using a paired bootstrap over episodes (10,000 resamples, seed registered).  
> * **Discovery claim:** "discovers unfamiliar rules" may be stated for a contestant only if it beats the baselines on T1 on the **outside-G** families. A win on inside-G families alone does not support that claim.  
> * **Episode counts** per track are fixed after a pilot on development material only, chosen to give at least 80% power to detect a 0.10 difference. The power calculation simulates episodes grouped into 12 families, using the between-family variation measured in the pilot, rather than assuming independent episodes. The pilot's numbers and the chosen counts are published before the seal is broken.  
> * Every result is reported, losses first, for every contestant and track. Claims hold for the sealed rule families only. As a secondary analysis, a bootstrap that resamples whole families is reported, to show how far the results depend on which families were chosen.

## **9\. Contestant interface and limits**

A Python class, which is only the boundary (an entry's internals may be written in any language and called from the class), with: reset(episode information, including any rules given as known in T2a), observe(list of observations), request() returning an input or nothing (T4 only), predict(x) returning an integer or ABSTAIN, confidence() returning the stated probability that all 10 answers are right, export\_library() and load\_library(file) (T5). Limits per episode: 10 seconds of CPU on one core, 2 GB of memory, no network access. These limits apply to inference only. Each entry also declares its training compute, preprocessing and initialisation cost, parameter count and library size, which are reported separately and not scored. An entry with trained weights is entered as at least 3 copies trained with different registered seeds; a claim must hold for every copy, and all copies are reported. An entry run on its owner's machine, such as KAI, reports its hardware; the limits cannot be enforced there, so its results are recorded as contributor-reported. A contestant that calls a large language model or other outside service is entered in a separate, declared category and never compared directly with self-contained entries.  
Contestants planned: B0 to B6; an entry from Chad's compact engine line (a small attention model trained only on development families, entered as a contestant with no expectation of winning, since attention changed little in Chad's earlier experiments); and KAI, if Graeme chooses to enter it.

## **10\. Roles, independence and confidentiality**

> * **Bench code:** built by Claude for Chad. Claude never sees the held-out generator or seed before the reveal. Claude also builds Chad's engine entry, which is a conflict of interest; it is reduced by freezing and publishing the bench, metrics and thresholds before any contestant is built, and by Graeme's review.  
> * **Sealer:** an independent person who builds no entry, to be confirmed and named in the record before sealing (Graeme's preference; version 0.1 proposed ChatGPT). The sealer receives a sealing kit: a template for writing rule families, a script that checks them against G on the sealer's own machine, and a script that prints only the hashes to publish.  
> * **KAI:** stays with Graeme. Graeme can run his frozen entry himself with the published runner after the reveal and return the full output log and hashes; those results are then recorded as contributor-reported. The bench is published openly (MIT, in Chad's principia-artificialis repository). KAI's adapter and KAI's results stay private unless Graeme agrees otherwise.

## **11\. Limits of what this can show**

> * Integer functions of one variable are a narrow world. A win here is evidence about this world only.  
> * How hard the outside-G families are depends on the sealer.  
> * Version 0 has one input variable, no noise in T1, T2, T4 and T5, and no natural language.  
> * B3 and B5 are lightweight versions of the published methods, so a win against them is weaker than a win against the full published systems.

## **12\. Related work (to be searched systematically before any claim of novelty)**

> * Symbolic regression and its benchmark: Cranmer, PySR (2023); Udrescu and Tegmark, AI Feynman (Science Advances, 2020); La Cava et al., SRBench (NeurIPS Datasets and Benchmarks, 2021). T1 overlaps this field directly.  
> * Program induction and library learning: Lake, Salakhutdinov and Tenenbaum, Bayesian Program Learning (Science, 2015); Ellis et al., DreamCoder (PLDI, 2021). These address T2 and T5.  
> * Choosing informative queries: Settles, Active Learning Literature Survey (2009); Houlsby et al., Bayesian active learning by disagreement (2011). These address T4.  
> * Few-example generalisation benchmarks: Chollet, On the Measure of Intelligence and ARC (2019); Lake and Baroni, SCAN (2018).  
> * Deriving new laws from known laws and data, for the later multi-quantity track: Cornelio et al., AI-Descartes (Nature Communications, 2023); Langley, Simon, Bradshaw and Zytkow, Scientific Discovery, including the BACON programs (1987).

## **13\. Questions for Graeme**

> 1. Do the five tracks capture what you meant by each capability? T2 and T5 are the ones most likely to have missed your intent.  
> 2. Is integer-only arithmetic acceptable for version 0?  
> 3. Would you enter KAI? If so, can it run behind the Python interface on your machine, and do you prefer to run your entry yourself after the reveal?  
> 4. Do you accept that every result is reported whichever way it falls, with KAI's results private unless you agree to publish them?  
> 5. Are you content with ChatGPT as sealer, or would you prefer a person?  
> 6. What would you add, remove or make harder?

## **14\. Order of work**

> 1. Graeme reviews this design; changes are agreed. Enumerator feasibility measured (done, version 0.3); then the design is frozen.  
> 2. Bench, baselines and controls built and published; controls must pass.  
> 3. Pilot on development material; episode counts fixed and published.  
> 4. Held-out set written and sealed.  
> 5. Contestants built and frozen.  
> 6. Reveal and single run; full report.

*Provenance: design drafted by Claude (Anthropic, Opus 5.5) at Chad Holland's direction. Human review: read in full by Chad Holland on 28 November 2026, after it was sent; not independently validated. Human responsibility: Chad Holland.*

## **Change log**

Sealer status, 30 November 2026 (no design change). Federico Talens-Alesson, asked on 28 November to be the independent sealer, declined on 30 November. In his words: "I do not think I am adequate for the role of sealer. It would take a significant effort from my part and I am concerned I could underdeliver. I also feel the objective is not aligned with my own pursuits of human-AI relational research." He agreed to be put on record and quoted. He also shared a draft reply written by DeepSeek; it is not counted as a review of this design. The sealer role is open, and nothing has been sealed. Entry drafted by Claude (Anthropic, Opus 5.5) at Chad Holland's direction.  
Version 0.3, 28 November 2026\. Revised after the enumerator measurement and Graeme Randle's second review, in which he confirmed the T2, T3 and statistics problems listed here. Changes:

* Size cap lowered from 9 to 8 everywhere (sections 3 and 4). Measured on a 2-CPU, 7 GB machine, with predictions registered before the run: 2,803,152 distinct rules up to size 8, enumerated in 20 seconds with 4.7 GB peak memory; the size-9 run was stopped when it ran out of memory, and growth of about 6.8 times per size projects roughly 19 million rules at size 9\. The prediction that size 9 would fit in under 60 minutes and 8 GB failed on memory. B2's lookup took 167 ms per episode (median of 50). A size-9 check would also be beyond an ordinary laptop, which the sealer's kit must run on. Self-tested by Claude; not independently reproduced.  
* T2 split into T2a, combining rules given as known (primary), and T2b, discovering then combining (secondary), at Graeme's request. The six allowed combinations are now listed, the ambiguity check uses a fixed size bound that works for rules outside G, and f and g are chosen so composed values stay in a defined range (section 4).  
* T3 no longer defines ambiguity by B2's preference for small programs, which made B2 right by construction. Rules come from a published prior, ambiguity is defined by posterior probability under it, and the reference is the exact Bayes decision. An answer counts only if it is right, and noise is made by shuffling real outputs so it cannot be spotted from the values alone (section 4).  
* Fitting versus establishing correctness, at Graeme's request: at least 2 held-out families are decoys that match a simpler rule on the near range and differ beyond it; T4 now allows requests beyond the near range, so a decoy can be exposed by testing; every answer carries a stated probability, scored by the Brier score (sections 2, 3 and 4).  
* Statistics: each held-out instance is used in one track only, with a fresh process per track; T3 has a stated interval method; the power calculation simulates family grouping; entries with trained weights are run as at least 3 seeds, and a claim must hold for each (sections 3, 8 and 9).  
* Deferred by agreement to a separate later track: relationships linking several quantities and constructing new ones from known ones, for example F \= ma and a \= change in v over change in t giving F times change in t \= m times change in v, with the assumptions identified, validated and kept for reuse. Related work added (section 12).

Version 0.3 changes drafted by Claude (Anthropic, Opus 5.5) at Chad Holland's direction; not yet read by Chad.  
Version 0.2, 28 November 2026\. Revised after Graeme Randle's review, which he prepared with his ChatGPT engineer. Changes:

* T2 and T5 now have two co-primary measures, absolute solve rate and gain, and a win needs both, so a large gain cannot hide poor overall performance (sections 4 and 8).  
* Outside-grammar held-out families are split into two kinds, larger expression and unfamiliar operator, with at least 4 families of each, reported separately. The minimum number of held-out families rises from 6 to 12 (section 3).  
* The enumerator's feasibility is measured and published before the design is frozen, not during the pilot (sections 4 and 14).  
* The library's size and number of entries are recorded. A sham-library control and a memorisation baseline (B6) test whether a library holds reusable principles rather than memorised answers (sections 4, 5 and 7).  
* Repeated application in T5 sequences is limited to 11 steps within the 10^9 output cap (section 4).  
* Training, preprocessing and initialisation costs are declared and reported separately from inference. Entries run on their owner's machine are recorded as contributor-reported (section 9).  
* The statistics account for dependence between episodes from the same rule family or session: tests stratified by family, resampling within families and by whole session, claims limited to the sealed families, and a whole-family bootstrap as a secondary analysis (section 8).  
* The sealer is now an independent person, to be confirmed, with a sealing kit, replacing ChatGPT (section 10).  
* Graeme's answers to section 13: the five tracks are accepted, with T2 and T5 the most relevant; integer-only arithmetic is accepted for version 0; KAI may enter later, run locally with its implementation kept private; every result is kept, with KAI's private unless agreed; a human sealer is preferred.  
* Deferred by agreement to a later version: tests of constructing and revising representations, and of binding a new word such as "dax" to a role and a meaning (prior work: Lake and Baroni, SCAN, 2018; Berko, the wug test, 1958).

Version 0.2 changes drafted by Claude (Anthropic, Opus 5.5) at Chad Holland's direction; not yet read by Chad.  
Version 0.1, 28 November 2026\. First draft, sent to Graeme Randle and read in full by Chad Holland after sending.