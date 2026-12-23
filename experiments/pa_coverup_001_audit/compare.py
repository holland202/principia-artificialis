import json
expect=json.load(open("pa/experiments/pa_coverup_001/expected.json"))
own=json.load(open("../work/findings.json"))
expected={(key,col):set(v[col]) for key,v in expect['content'].items() for col in ['C','W']}
expected.update({(key,"W"):set(v) for key,v in expect['ladder'].items()})
observed={(key,col):set(o) for key,v in own.items() for col,o in v.items()}
assert len(observed)==49 and observed.keys()==expected.keys()
failures=[]
for k in expected:
    if expected[k]!=observed[k]:
        failures.append((k,sorted(expected[k]),sorted(observed[k])))
print("Compared:",len(observed),"Agreed:",len(observed)-len(failures),"Differences:",failures)
