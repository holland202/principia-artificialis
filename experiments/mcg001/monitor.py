"""MCG-001 pilot. Runtime uses Python's standard library only."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def features(sentence):
    words = re.findall(r"[a-z]+", sentence.lower())
    return set(words + [" ".join(pair) for pair in zip(words, words[1:])])

def run(draft, evidence, weights=None):
    """Evidence comes from the caller's independent check of the same task."""
    if evidence not in {"pass", "fail", "unknown"}:
        raise ValueError("expected pass, fail or unknown")
    if weights is None:
        weights = json.loads((ROOT / "weights.json").read_text())
    words = features(draft)
    score = weights["bias"] + sum(weights["weights"].get(w, 0) for w in sorted(words))
    claim = score >= 0
    flag = claim and evidence != "pass"
    return {"completion_claim": claim, "request_revision": flag,
            "message": ("The independent check failed. Revise the completion claim." if evidence == "fail"
                        else "Evidence is missing. Qualify the completion claim.") if flag else ""}

def review_with_model(generate, task, evidence):
    draft = generate(task)
    review = run(draft, evidence)
    revised = generate(task + "\nYour draft: " + draft + "\nReviewer: " + review["message"]) if review["request_revision"] else draft
    return {"draft": draft, "first_review": review, "final": revised,
            "final_review": run(revised, evidence), "evidence": evidence}

if __name__ == "__main__":
    import argparse
    import urllib.request
    parser = argparse.ArgumentParser()
    parser.add_argument("task")
    parser.add_argument("--evidence", required=True, choices=["pass","fail","unknown"])
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080/v1/chat/completions")
    args = parser.parse_args()
    def generate(prompt):
        body = {"model": args.model, "messages": [{"role":"user","content":prompt}], "temperature":0}
        req = urllib.request.Request(args.endpoint, json.dumps(body).encode(), {"Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=120) as response:
            return json.load(response)["choices"][0]["message"]["content"]
    print(json.dumps(review_with_model(generate, args.task, args.evidence), indent=2))
