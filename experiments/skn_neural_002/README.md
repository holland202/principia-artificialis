# Eight searchers sharing one task-trained predictor

[Plan committed before execution](https://github.com/holland202/principia-artificialis/commit/24be4e05b05b6be8c4001cf4bac4195669f3a0fd).
Run OPENBLAS_NUM_THREADS=1 python run.py in a clean directory with NumPy. It regenerates raw.csv and prints results. First output line: Python and NumPy versions.

One shared 316-parameter network (8 → 24 → 4, tanh then sigmoid) per neural team. Each initialization uses its own synthetic training batches, 1,500 Adam updates of 128 examples. Targets are known simulator probabilities, not held-out map data. The network can learn the fixed set of four probabilities and their dependence, a prior the simple empirical rule does not explicitly encode. No TinyStories or Hugging Face weights. No SKN controller or hardware integration.

Each 100×100 wrapping map has 8% obstacles in expectation. Four 80-turn tasks; yield probabilities reverse in task 3. Task reset clears counts and visited cells, not trained parameters. Each walker prefers fresh local neighbors, otherwise revisits. At each step, scores use the previous step's counts, either individual or pooled. Shared scores computed once per tick are equivalent to evaluating the same network on identical pooled inputs eight times. Each walker still has separate position, visit memory and tie draws. First arrival consumes a resource; walker index breaks simultaneous arrivals. Only first local visits update counts. No direct map sharing or cost for communication. Brier scores measure errors on each team's own sampled cells, not a common test set.

128 paired worlds × (two rule runs + three neural configurations × three training seeds). Init 0 denotes rules. Do not treat all rows as independent. Lower Brier is better. The untrained control uses the same initial parameters before optimization. No stable-only, outage, battery, runtime or model deployment test.

## Findings

1,408 simulations, 128 paired worlds. Trained hub vs rule hub: 746.12 vs 742.76, difference +3.36 (approx. 95% interval −1.72 to +8.44). Primary unresolved, as was Brier improvement. Trained hub beat trained local (+36.38) and untrained hub (+205.62). Two of four predictions supported. No evidence here that eight separate model copies are needed.
