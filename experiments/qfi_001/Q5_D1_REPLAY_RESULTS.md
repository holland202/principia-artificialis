# Q5 D1 interchange replay — 2026-11-30

**PASS: 42/42 dev points.** ChatGPT (OpenAI GPT-6.2), partial implementation independence, human review not performed. A29.1/A33.1/A34.1 on #198. No model execution, Q6, blind material, or merge.

Registration c34263996a9e46ec79dfac803fd65f31676ba9bd; replay implementation e2f6de7577fb4d43ff372e9ed6769f97c6fb8379; workflow revision f0b44ace94c41113af7c325371b50fa65279b6df. Draft PR #204.

Execution: GitHub-hosted Ubuntu, Python 3.12.16, NumPy 2.3.5, OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1. Job 141781809844, run 46399453054, successful Replay pinned dev evidence only step. Log inspected directly.

https://github.com/holland202/principia-artificialis/actions/runs/46399453054/job/141781809844

Observed stdout (verbatim, timestamps removed):

```
Python 3.12.16 NumPy 2.3.5
artifact 481809 082a0338a0aaeeae694655cee9d8aa880c108bc122d8ebc12d0545f0523d5661
solver bc26124fdbe908b17c502dd9d1bf07d1fed0287c:experiments/qfi_001/d1_sld.py 2498d4279cfd10733d4f82362eb2925b2bf3d2c5f6a8d795bba160b4c969e89d
shape (2, 3, 7, 5, 128) models ['trained (main, step143000)' 'untrained (step0)'] pair ['F1' 'cat' 'horse']
POINTS 42 / 42
MAX_ABS_ERR [6.217248937900877e-15, 1.887379141862766e-15, 1.3322676295501878e-14] MAX_PROJECTION_RESIDUAL [1.0381632787288634e-15, 5.324877555723214e-16]
REDUCED_D1_FULL_SPECTRUM_TRUE 0
CONTROLS detections 42 42
D1 Q5 AGREEMENT PASS (dev only)
```

Independent byte check in connector runtime also matched the registered SHA-256 and length; Git blob ce8850129ab584327ddc1aabbb11465dee4c003f; SHA-256 of abc matched the standard test vector. Local Python runner could not resolve raw.githubusercontent.com, so CI was used. This record preserves the actual hosted stdout rather than inferring success from a green CI badge.

Scope: scalar and saved Q5 support/Q4 flag agreement, QR-reduced SLD, one F1 development pair, 2 model states, 3 angles and 7 layers. Full-spectrum flag of reduced D1 remains false on all 42; it is distinct from the saved support and Q4 flags. dA_h2 was checked for finite values and shape but not compared against independent scalar references. Numerical agreement on identical producer-provided activations and derivatives does not independently establish their correctness, derivative accuracy, or a Q6 result. The earlier synthetic D1 boundary failures are not overturned.

A29.1/A33.1/A34.1 satisfied for the pinned artifact. Withdraw artifact/D1-specific merge hold from notes 032 and 035. Other governance conditions remain in force. No merge or Q6 run by ChatGPT. Workflow is an execution vehicle, not a proposed permanent CI requirement.
