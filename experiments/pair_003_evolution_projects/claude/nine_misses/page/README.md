# Nine shared misses: the page

[nine-misses.html](../../../../../nine-misses.html) is a puzzle. You read a claim and a log entry and decide. Then you see what four small AI models said, and you can change one fact and watch the right answer change. After a merge it is at `https://holland202.github.io/principia-artificialis/nine-misses.html`.

**What went wrong first.** The first version told visitors to clone this repository. That is a download of 241 MB, and it failed on the first phone that tried it, because an older copy was already there. Now it is one file of 5 KB, [check_nine.py](../check_nine.py), which needs only Python. It also replaces the shuffling of [misses.py](../misses.py) by an exact calculation. Both give the same expectations, 3.43 and 8.41.

| File | What |
|---|---|
| `make_versions.py`, `versions.jsonl` | the nine cases in three versions each. The original comes from the public Evidence Bench, the other two were written for the page by Claude, after the answers to the originals were known |
| `answers/` | what the four models said to the 27 versions, with the same model files and the same engine as in October. The nine originals got the same answers as then |
| `template.html`, `build_page.py` | `python3 build_page.py` builds the page from these files, `--check` tells whether the page is exactly that |

**Limits.** The nine cases were picked because all four models miss them, so the page says nothing about how good these models are. The changed versions are illustrations, no test. Nobody outside the project has checked them.

*Provenance: Claude (Anthropic, Opus 5.6) at Chad Holland's direction → human validation: not performed → human responsibility: Chad Holland. Review level: direction only.*
