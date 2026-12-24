# CITE-001: are the papers our own texts cite there, named rightly, and still standing? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. No program is written, and arXiv has not been asked about any of these papers for this study.
Follows METHOD.md as of `98fcbaa`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.

## Question

Most texts here were written by AI systems, and such systems are known to invent or mix up references. For every arXiv number in our own texts: does arXiv have it, does our text name the paper that
really stands there, and was it withdrawn since?

**Seen before this file** (so none of it is a prediction): 96 distinct numbers in 138 mentions, counted with a narrower choice of files than below; about twenty of the lines, read to see how papers are
named; and that none of the 96 is among the 180 papers the Veritas Library checks.

## What is read

Every `.md` and `.bib` file that git tracks at the commit named in the results, except those under `library/` (its entries are checked by the librarian). A number is `NNNN.NNNN` or `NNNN.NNNNN`
that follows `arXiv` or an arXiv address, and the old form such as `cond-mat/9808147`. Papers cited only by DOI, name or web address are **not** reached; they are counted and listed.

The **place** of a number is its line, joined with the lines before and after it up to an empty line, a table row's end or the next list item.

## The instrument (fixed here)

`experiments/cite_001/cite.py` asks arXiv's programming interface for title, authors, date and versions, and arXiv's harvesting interface for the state of the latest version, as the library's own programs
do. At most one request in ten seconds to the first and one in five to the second. All answers are stored, so that the count can be repeated without arXiv.

For each pair of number and file, one class:

| Class | When |
|---|---|
| NOT THERE | arXiv has no paper of that number |
| TITLE | the place holds arXiv's title of today, or its part before the first colon if that has at least two words or a name such as `BiDE-Mem`; compared without case, markup and punctuation |
| OLD TITLE | the same, for an earlier version's title and not for today's |
| AUTHOR | no title, but the surname of one of its authors |
| LOOK | none of these |

And for each number: **WITHDRAWN**, if the harvesting interface marks its latest version with source type `I` or gives it a size of 0kb.

**LOOK and AUTHOR are read by Claude, one by one,** next to arXiv's title, authors and abstract. Each gets one of three verdicts and a reason, written into a file: RIGHT (the text describes this paper), WRONG (it names or
describes another one), BARE (it says nothing that could be wrong). This is a judgement by the same model that wrote many of these texts. The file shows both sides, so that anyone can disagree.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| P1 | arXiv has every number we cite | one is NOT THERE |
| P2 | At least one pair is WRONG | none is |
| P3 | Fewer than six numbers have a WRONG pair | six or more |
| P4 | No cited paper is withdrawn | one is |
| P5 | At least one pair is OLD TITLE | none is |
| P6 | Planted cases: a number that does not exist is NOT THERE; a real number beside another paper's title and authors is LOOK; a paper known to be withdrawn (arXiv:2612.26409, seen in note 089) is WITHDRAWN and one with two ordinary versions (arXiv:2612.06285) is not; the honest twin of each is TITLE | any of these is wrong |

My guess: P1 likely, P2 likely, P3 likely, P4 likely, P5 about even.

**Simplest rival (M14):** a person who opens each link. It would find the same and more; the program only makes it repeatable.
**Anti-vacuity (M3):** P6, and broken copies of the program that must be caught by the planted cases.
**Pre-mortem.** The pattern could miss ways of writing a number: all lines that hold `arxiv` in any spelling and no recognised number are listed and read. A title could match by accident because it is short:
the rule asks for two words or a name. arXiv could refuse: then the paper is UNREACHABLE, counted apart, and never NOT THERE.

## What each outcome leads to

A WRONG or NOT THERE citation is corrected in place with a dated line, by the rules of W9, and the old text stays visible. A withdrawn paper is named in every text that leans on it.
Whatever comes out, a proposal follows: the library should shelve the papers our texts cite. That changes its rule, so it needs Chad Holland's approval and is not part of this study.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: about 100 numbers, two requests to one interface and about 100 to the other, some ten minutes |
| Noise | no: arXiv's answers are stored once and read from the file |
| Statistics | no: a full count, no sample and no rate for anything else |
| Evidence | yes: arXiv's own record is the evidence; what the papers say is not checked |
| Independence | yes: one model reads what models of the same maker wrote. SELF-TESTED, no independent validation |
| External | yes: metadata from arXiv, titles and names only |
| Device | no |
| Verdict code | yes: P6 and broken copies; UNREACHABLE is never a verdict against a paper |
| Exploration | yes: the counts named above were seen first |
| Method comparison | no |
| People's data | yes: names of authors as arXiv prints them; no name is added to a text |
| Design | yes: a full count of one repository. It says nothing about other repositories |
| Held-out | no: nothing is tuned |
| Generated inputs | yes: the planted cases, written out in full in the program |

**Next, unrun (M15):** the same for papers cited by DOI or by name only, and for Chad Holland's other public repositories.
