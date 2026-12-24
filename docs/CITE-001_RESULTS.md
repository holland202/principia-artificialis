# CITE-001: results

[Registration](CITE-001_PREREG.md): commit `77ee702`, alone, before anything was built.

## Deviation D1, registered 2026-12-24, before arXiv was asked

**The registered pattern would have missed 24 numbers.** A dry run without network listed the lines it skips, as the pre-mortem asked. Three forms were missing: the address of a DOI
(`10.48550/arXiv.2606.15903`), a number that a line break separates from the word arXiv, and lists in which only the heading says preprint.

**The change:** a dot may stand between `arXiv` and the number. And a number made of a year from 15 to 26, a month and five digits counts wherever it stands. What is no citation after all will come out as
NOT THERE or LOOK and be read. The classes, the predictions and everything else stay.

## Deviation D2, added while reading, after arXiv had answered

The class TITLE looks at the title only. A place can carry the right title and the wrong authors, and one does: the registration of MEMAUTH-001 cites the right paper as "Yang et al." So the 84 pairs of class TITLE
were read as well, for names and dates. That found one more WRONG pair, about a paper that was already wrong in another file. It changes no prediction.

## Results, 2026-12-24

**What went wrong, first**

- **Two papers are cited wrongly.**
  - arXiv:2604.13860 is cited as "Yang et al." in [note 087](../research_notes/note087_memory_without_a_source.md) and in the [registration of MEMAUTH-001](MEMAUTH-001_PREREG.md). The authors are Nicholls and six
    others, and none of them is called Yang. What our texts say about the paper fits it.
  - arXiv:2608.09997 stands in the [novelty audit](NOVELTY_AUDIT_2026-11-10.md) behind the words "topological analyses of attention/context memory". It is about the shape of token representations in a Vision Transformer.
- **One paper was turned away wrongly.** [Note 073](../research_notes/note073_repair_verification_intake.md) left out "Precise but Uncoupled", because three searches did not find it and arXiv could not be opened that day.
  It exists, under exactly the number and the title that **ChatGPT had given**. ChatGPT was right.
- **P5 is REFUTED by its letter.** One text does use an old title, "Is the Cure Still Worse Than the Disease?" (arXiv:2511.16858, renamed since). The registered rule cuts a title at its first colon, and this one has a
  question mark there. The program called it LOOK, and reading found it.
- **The registered pattern had missed 24 numbers** (D1), and TITLE looked at too little (D2).
- **arXiv refused twice** (HTTP 429, too many requests) while I asked for older titles. They were asked for again, a minute apart, until none was missing. Nothing was counted against a paper meanwhile.
- **Two of the first 20 broken copies survived.** Two planted cases were added for them.

```
$ python experiments/cite_001/cite.py
asked at 2026-12-24T13:05:58Z, texts at 015882e
mentions 192 | numbers 122 | files 60 | pairs of number and file 167
lines that say arXiv without a number: 62
pairs by class: {'AUTHOR': 29, 'LOOK': 54, 'TITLE': 84}
withdrawn: none
no version record: none
read by Claude: 83 of 83 {'BARE': 16, 'RIGHT': 65, 'WRONG': 2}
  WRONG 2604.13860 docs/MEMAUTH-001_PREREG.md: title right, authors wrong: Yang et al. instead of Nicholls et al.
  WRONG 2604.13860 research_notes/note087_memory_without_a_source.md: our text says Yang et al.; the authors are Nicholls, Hutto, Soto, Morrin, Pollak, Korpan and Carmichael. The description fits the paper
  WRONG 2608.09997 docs/NOVELTY_AUDIT_2026-11-10.md: our link says 'attention/context memory'; the paper follows the shape of token representations through the layers of a Vision Transformer, and the part read (20,000 characters) does not mention attention or context memory
P1 HELD (0 not there)
P2 HELD | P3 HELD (2 numbers with a wrong pair)
P4 HELD
P5 REFUTED
```

| Prediction | Outcome |
|---|---|
| P1 every number exists | **HELD**: 122 of 122 |
| P2 at least one pair is WRONG | **HELD**: 3 pairs |
| P3 fewer than six numbers with a WRONG pair | **HELD**: 2 numbers |
| P4 no cited paper is withdrawn | **HELD** |
| P5 at least one pair is OLD TITLE | **REFUTED** as registered; reading found one |
| P6 planted cases | **HELD**: 33 of 33 with arXiv ([output](../results/cite_001/selftest_live.txt)); 31 of 31 without it after three more cases; 20 of 20 broken copies caught |

**What was read.** The 83 pairs that the program could not decide, each with a verdict and a reason in [`read.json`](../results/cite_001/read.json): 65 RIGHT, 16 BARE, 2 WRONG. The 84 with a right title: 1 WRONG. For nine
papers I looked into the abstract or the text for the very words our texts use. The 62 lines that say arXiv without a number hide no further citation.

**Seen on the way, not predicted**

- **13 of the 122 papers changed their title after their first version.** That is the reason for note 089, now seen in papers we lean on ourselves.
- **An arXiv number is no date.** Seven papers were first submitted in the month before the one in their number, for example arXiv:2611.31266 on 21 October.
- **None of the 122 is among the 180 papers the Veritas Library checks.**

## What was changed

Dated corrections in note 073, note 087, the novelty audit and the third research scan. The registration of MEMAUTH-001 is frozen and stays as it is; the error is recorded here.

## What this does not show

That the papers support what we say about them: only names, titles and subjects were compared. Papers cited by DOI or by name alone were not reached. And the reader was the same model that wrote many of these texts. Label: **SELF-TESTED.**

## Proposed next, not done

The library should shelve the papers our own texts cite. Then a withdrawal or a new title shows up within a week. That changes the library's rule, so it needs Chad Holland's approval.

**Door:** the papers cited by DOI or by name only, and Chad Holland's other public repositories. NOT RUN.

**Provenance (M13):** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
