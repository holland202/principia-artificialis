# SWARM-001 · Eight searchers, one field

**Exploratory pilot.** Can local traces help eight walkers find more of 80 targets in 160 moves each? They cannot see the hidden map. One rule remembers only one's own visits, one also avoids recent visits by the group, one follows the scent of finds. [Original local plan](plan.txt) · [Recorded output](../../results/swarm_001/summary.txt) · [600 runs](../../results/swarm_001/raw.csv).

The surprise: on clustered maps, following scored 57.1375% against 47.825% for personal memory, but avoidance already scored 55.675%. The extra 1.4625 points over avoidance are inconclusive: the [post-hoc paired normal interval](../../results/swarm_001/comparison.txt) spans zero. On uniformly scattered maps following lost 14.475 points to avoidance. These are synthetic examples, not a finding about robots or animals. Traces cost nothing.

## Replay from the checkout root (CPython 3.12.16, standard library)

Run in a fresh directory because the pilot writes raw.csv in the working directory.

```sh
root="$PWD"
d=$(mktemp -d)
(
  set -e
  cd "$d"
  python "$root/experiments/swarm_001/pilot.py" >summary.txt
  python "$root/experiments/swarm_001/contrast.py" >comparison.txt
  for f in raw.csv summary.txt comparison.txt; do cmp "$f" "$root/results/swarm_001/$f"; done
)
```

Pilot, plan and outputs archived after observation, not retroactively registered. The contrast script reconstructs the later comparison. All three files matched on the author's Linux x86_64 replay; the CSV uses CRLF. Pilot code SHA-256: 4bffc6ab24c3934ab881f948d5b4a72ef7d39fe136c140f25d2cbc47c0952f0c. Raw SHA-256: 4a4645da490b3f78555cd54da55e302e52819ed042c2f4c13552544f0ab24ae8.

ChatGPT (OpenAI) designed and ran the pilot at the owner's direction; pilot build not recorded. Self-tested, no independent or human review claimed. This is an original exploratory submission, not an authorized PA study or a claim of priority.
