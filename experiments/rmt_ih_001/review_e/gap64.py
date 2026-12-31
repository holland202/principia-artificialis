"""The same faults with both passes in double precision: rounding and faults then lie far apart. Untrained models, no study seed."""
import copy, re, runpy, sys
src = open("gap.py").read()
src = src.replace("with torch.no_grad(): g = float((space[\"run\"](m, x)[0] - m(x)).abs().max())",
                  "md = copy.deepcopy(m).double()\n        with torch.no_grad(): lg = md(x); g = float((space[\"run\"](md, x)[0] - lg).abs().max() / lg.abs().max())").replace("import inspect", "import copy\nimport inspect").replace("v > 1e-4", "v > 1e-9")
exec(compile(src, "gap64", "exec"))
