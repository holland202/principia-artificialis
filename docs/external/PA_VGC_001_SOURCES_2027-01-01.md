# PA-VGC-001: sources

For the intake [PA-VGC-001](../PA-VGC-001_OPENAI_COSMIC_CENSORSHIP_INTAKE_2027-01-01.md). All times are UTC. "Git" means that the files themselves were fetched and read. "Page reader" means that a tool fetched the page and summed it up, often from a stored copy, so its wording was not seen.

Nothing here is copied from the sources. If this record is merged more than 72 hours after these times, the live ones (V3, V4, V8) have to be looked at again first (C-EXT).

| ID | Source | Version | How and when | Used for |
|---|---|---|---|---|
| V1 | [openai/math](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185) | commit `a2bbc6fd79ca59f967fa6599169d1e688ca75185`, 2026-12-31 22:34. Still the newest at 2027-01-01 22:46 | Git, 2027-01-01 22:20 | everything about the papers, the Lean files, dates and counts |
| V2 | [the first release](https://github.com/openai/math/tree/adc7f124) of the same repository | commit `adc7f124`, 2026-10-06 | Git, 2027-01-01 | 722 papers, credited in the same way |
| V3 | [cosmic-censorship-validation](https://github.com/DigitalMeatbag/cosmic-censorship-validation), version 1.0.0, [doi 10.5281/zenodo.25859188](https://doi.org/10.5281/zenodo.25859188). Its author is named there | commit `2e55039b569d39fcf49d1d991284b85c985dc023` | Git, 2027-01-01 22:24. All 71 files match its own list of hashes | outside report 1 |
| V4 | [PhysProof, pull request 120](https://github.com/mischa-thisness/PhysProof/pull/120) | head `0913f2b05adcaaa7e495114943d2eeed1fe265f6` | Git (commits and list of changes), 2027-01-01 22:34. The result of its check stands only on the pull request page: page reader, copy of 2027-01-01 17:04 | outside report 2 |
| V5 | Rodnianski and Shlapentokh-Rothman, [Naked Singularities for the Einstein Vacuum Equations: The Exterior Solution](https://arxiv.org/abs/1912.08478) | version 2, October 2022 | page reader, copy of 2026-12-10 | earlier examples by people |
| V6 | Shlapentokh-Rothman, [The Interior Solution](https://arxiv.org/abs/2204.09891) | version 1, 2022-04-21 | page reader, copy of 2026-10-07 | the same |
| V7 | [the text of the 1997 bet](https://www.preskill.caltech.edu/new_naked_bet.html) | | page reader, copy of 2026-10-18 | how the bet defines its two terms |
| V8 | a public LinkedIn post, author not visible | screenshot, sha256 `91653380a3d053d3cdac20710190912f620acacaa8e3e78552aba9bda49f65c0`. The picture is not in the repository | read from the picture, 2027-01-01 22:19 | the claims in the first table, in our words |

The limited smoothness of the examples in V5 and V6 is taken from how paper I describes them (page 5).

**Read, and nothing taken from them but pointers:** three news and blog pages and the alphaXiv page of paper I. None of them names an expert who has checked the papers.

## The six papers

Pages by `pdfinfo`, hashes of the PDF files at V1.

| Paper | Pages | sha256 of `paper.pdf` |
|---|---|---|
| I, failure of weak and strong cosmic censorship in vacuum | 732 | `72491d646ba525bfefc82e9071f126dc94b768d7884de1fcf36eeaa9c20a6e8f` |
| II, gravitational radiation and the endpoints of null infinity | 146 | `ef5e87beeb9f93b3badaea14da81542b559a1f7cd7455b3eb5c62c8be779f27d` |
| III, vacuum waves and the focusing of light | 287 | `472ed22b75be9bcd297201b3135600674a1f8da30d4baa0f757dc81fb9dd51eb` |
| IV, stabilization by focused gravitational waves | 544 | `30663f297b9c28cf73b48e34bc4abfdbfe7d29b0dcc801c68e7d417917f474db` |
| V, stable attractors and curvature growth in vacuum collapse | 788 | `0f9a159b0a8a2e9347d2d63d9fa7a8c67dd991b41e454b8a65793597d9163d01` |
| VI, black hole formation and the concealment of vacuum singularities | 1024 | `e97ee715e803314f7b47e098562a0d09413e3d2f273f0dc841d099dedf0c063c` |

*Provenance (M13): Claude (Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Edward Holland → human responsibility: Chad Edward Holland. Review level: direction only.*
