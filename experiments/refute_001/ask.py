"""REFUTE-001: asks one model file every text under every instruction. Registration: docs/REFUTE-001_PREREG.md

python ask.py --model FILE.gguf --server llama-server --sets sets.json --vitaminc DIR --arms as_is,sentence,filler --out DIR
python ask.py --model FILE.gguf --server llama-server --bench cases.jsonl --arms sentence --out DIR

Stores per question: the answer, and how likely the model found each of the three verdicts for its first word, as natural
logarithms. No text of the outside sets is stored, only its number. Can be given again after an interruption and goes on.
"""
import argparse, hashlib, json, math, os, platform, random, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE / "bench"))
import prompt as bench                                                       # the public Evidence Bench's own file, unchanged
import sets as three

LAST = "\n\nReply with exactly one word"; KINDS = ("S", "R", "N"); WORD = {"S": "SUPPORTED", "R": "REFUTED", "N": "NOT_SUPPORTED"}
SENTENCE = "7. If an admissible item says the opposite of the PROPOSITION, or gives a value that makes it false, answer REFUTED, not NOT_SUPPORTED."
FILLER = "7. Read the PROPOSITION and every evidence item from the first word to the last before you answer, and do not skip any."
EXTRA = {"as_is": "", "sentence": "\n" + SENTENCE, "filler": "\n" + FILLER}

def system(arm):
    a, b = bench.SYSTEM.split(LAST); return a + EXTRA[arm] + LAST + b
def messages(arm, case): return [{"role": "system", "content": system(arm)}, {"role": "user", "content": bench.render_user(case)}]
def verdict_of(token):
    t = token.strip().upper(); return next((k for k in KINDS if t and WORD[k].startswith(t)), None)
def likely(top):
    """Natural logarithm of the chance that the first word starts each verdict. None: not among the 200 likeliest beginnings."""
    p = dict.fromkeys(KINDS, 0.0)
    for t in top:
        k = verdict_of(t["token"])
        if k: p[k] += math.exp(t["logprob"])
    return {k: round(math.log(v), 4) if v else None for k, v in p.items()}

def file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 22): h.update(b)
    return h.hexdigest()

def questions(a):
    if a.bench:
        cases = [json.loads(l) for l in open(a.bench, encoding="utf8")]; return [(c["id"], c) for c in cases]
    d = json.loads(Path(a.sets).read_text()); rows = three.load(a.vitaminc, d["split"]); q = [(name, three.case(page, claim, text)) for name, page, claim, text in three.texts(rows, d)]
    random.Random(d["seed"]).shuffle(q); return q                            # the same order in every arm and for every model

def main():
    p = argparse.ArgumentParser()
    for x in ("model", "server", "sets", "vitaminc", "bench", "arms", "out"): p.add_argument("--" + x)
    p.add_argument("--port", type=int, default=8089); p.add_argument("--reverse", action="store_true"); a = p.parse_args(); arms = a.arms.split(","); q = questions(a)
    if a.reverse: q.reverse()
    stem = Path(a.model).stem; out = Path(a.out); out.mkdir(parents=True, exist_ok=True); f = out / f"{stem}.jsonl"
    done = {(r["arm"], r["q"]) for r in map(json.loads, f.read_text().splitlines())} if f.exists() else set()
    cmd = [a.server, "-m", a.model, "--port", str(a.port), "-t", str(os.cpu_count()), "-c", "2048", "--seed", "0", "-np", "1", "--jinja", "--no-webui"]
    srv = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def http(path, body=None, wait=600):
        r = urllib.request.Request(f"http://127.0.0.1:{a.port}{path}", data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(r, timeout=wait) as x: return json.loads(x.read())
    try:
        for _ in range(600):
            if srv.poll() is not None: raise SystemExit("the engine stopped")
            try:
                if http("/health", wait=5).get("status") == "ok": break
            except OSError: time.sleep(0.5)
        else: raise SystemExit("the engine did not start")
        m = {"model_file": Path(a.model).name, "model_sha256": file_sha(a.model), "engine": http("/props").get("build_info"), "command": ["llama-server", "-m", "<model>", *cmd[3:]], "questions": len(q), "arms": arms,
             "prompts_sha256": {x: hashlib.sha256("\n".join(m["content"] for _, c in sorted(q, key=lambda t: t[0]) for m in messages(x, c)).encode()).hexdigest() for x in arms},
             "asked_about": a.bench and Path(a.bench).name or Path(a.sets).name, "machine": platform.machine(), "python": platform.python_version(), "cpus": os.cpu_count(), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        log = out / f"{stem}.manifest.json"; log.write_text(json.dumps((json.loads(log.read_text()) if log.exists() else []) + [m], indent=1) + "\n")   # one entry per start
        t0 = time.time(); n = 0
        with open(f, "a") as sink:
            for arm in arms:
                for name, c in q:
                    if (arm, name) in done: continue
                    r = http("/v1/chat/completions", {"messages": messages(arm, c), "temperature": 0.0, "top_k": 1, "seed": 0, "max_tokens": 16, "chat_template_kwargs": {"enable_thinking": False}, "logprobs": True, "top_logprobs": 200})["choices"][0]
                    text = r["message"].get("content") or ""; sink.write(json.dumps({"arm": arm, "q": name, "said": text[:80], "verdict": bench.parse(text), "log": likely(r["logprobs"]["content"][0]["top_logprobs"])}) + "\n"); sink.flush(); n += 1
        print(f"{stem}: {n} questions in {time.time() - t0:.0f} s")
    finally:
        srv.terminate()
        try: srv.wait(20)
        except subprocess.TimeoutExpired: srv.kill()
if __name__ == "__main__": main()
