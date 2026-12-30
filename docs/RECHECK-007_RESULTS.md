# RECHECK-007: the papers that CITE-001 left out

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-30. [What was looked up](../results/recheck_007/lookups.json), [script](../experiments/recheck_007/refs.py), [output](../results/recheck_007/run.txt), [output with planted faults](../results/recheck_007/sabotage.txt).

[CITE-001](CITE-001_RESULTS.md) checked every arXiv number in the repository on December 24. It left out four kinds of references: papers cited since then, papers with a DOI, papers linked at a conference, publisher or university page, and entries without any address. This is a look at those. Several had been opened when they were first cited; here they were opened again.

**In short: no invented paper was found, but five references are wrong.** All five are entries without an address.

| Where | It says | Right is |
|---|---|---|
| [note 042](../research_notes/note042_ricci_curvature_collapse.md) | the Fisher-Rao metric "becomes the Wasserstein distance" under a transform (Chizat et al., 2018) | [the paper](https://arxiv.org/abs/1506.06430) builds a metric between the two. Neither becomes the other: two certain outcomes are 3.1416 apart in Fisher-Rao, however far apart they lie, and 1.0000 or 10.0000 in Wasserstein |
| archived volume V, 5 | Ollivier, *A Survey of Ricci Curvature*, 2019 | 2010 |
| archived volume XI, 4 | Kumaran, Hassabis and McClelland, *What Learning Systems are Intelligent?*, 20(8), 615–626 | *What Learning Systems do Intelligent Agents Need? Complementary Learning Systems Theory Updated*, 20(7), 512–534 |
| archived volume XIII, 3 | Skadron and others, ISCA 2004 | ISCA 2003 |
| archived volume XIII, 4 | Hanhirova, Kämäräinen, Seppänen and others, 204–213 | the third author is Seppälä, the pages are 204–215 |

Note 042 has a dated correction. The archived files are unchanged, and the page that introduces them names the four entries.

**With an address:** 79 papers were opened, 27 on arXiv, 23 by DOI and 29 at other pages. All exist, and 77 say what our texts claim about them, as far as their abstract or record shows. Two are described loosely, and both files now say so:

- The network in S5 of the [discovery shortlist](DISCOVERY_SHORTLIST_2026-11-15.md) is not "compartmentalized". It is one network whose units are split into two groups by the training penalty.
- The [novelty audit](NOVELTY_AUDIT_2026-11-10.md) links "Qi et al.-era analyses". The report behind that link is by Smith, Barr, Le Goues and Brun (2015). The audit also names Petke and others without their main result, which is that overfitting may be a smaller problem than thought.

## What this does not say

- **Mostly abstracts.** Numbers that our texts take from the inside of a paper were not compared, unless the abstract gives them.
- **80 entries without an address were read.** Five looked odd to me, and those five were looked up. The other 75 look right from what I know, which is no proof. That is weaker than a look at the source.
- **Opened at another place than our link:** the Oxford chapter in the audit of PA-QM-OBS-001 (its preprint), Amjad and others (a copy of the preprint, the PubMed page was out of reach), Katsuno and Mendelzon (another bibliography, dblp turned the reader away), and the two papers of *Nature* in the proposals (Crossref).
- **NOT OPENED:** arXiv:2612.32716. Only its number and title were seen, in the index of alphaXiv, and the intake page says itself that it had not opened the paper. Three numbers in note 089 (2612.22140, 2612.07456 and 2612.07921) were not opened again either: that note is about their titles and checked them itself.
- **LEFT OUT on purpose:** the lists of search results in `references/` and `library/`, which cite nothing; web pages that are no papers; and the DOIs that `docs/external/` copies from a screenshot, because that page makes no claim about them.
- The pages were read by a tool that sums them up, and some copies were several weeks old.
- CITE-001 is right as it stands. It asked about arXiv numbers only.

With `--sabotage` every paper gets the data of its neighbour in the list. The script then finds a problem in every row and exits 1.

## Addition, 2026-12-30: 20 more looked up

Of the entries that had only been read, 20 were now looked up: 17 in Crossref by title, 2 at arXiv, 1 in alphaXiv. **All 20 papers exist, and their names, titles and years are right.** 18 of them stand in our files without an address; the other two carry an arXiv number that [CITE-001](CITE-001_RESULTS.md) had already checked. Three small gaps:

- *Randomized Gossip Algorithms*: the record found is the edition in another journal, with the same pages. The journal that our file names was not opened.
- *Deep Reinforcement Learning that Matters* and *Attention Is All You Need*: the page numbers were not compared.

That leaves 57 entries that I only read. The list, the script and both outputs now hold 105 papers, 97 of them right. The text above is unchanged.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
