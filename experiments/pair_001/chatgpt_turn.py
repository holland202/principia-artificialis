"""Single-step adapter for the native ChatGPT coordinator. Never generates answers.
Use start once, next before dispatch and add once with the exact UTF-8 answer
on stdin. The only count accepted is the worker's own post-answer count.
"""
import argparse
import json
import sys
import autorun
import harness
import run_claude

ROOT = run_claude.HERE
HOW = ("Fresh native ChatGPT worker per message, fork_turns=none. Coordinator relays "
       "the exact printed prompt and the first final response. Tool count obtained "
       "in a separate post-answer query to that worker. No independent tool telemetry "
       "or byte capture before relay. App instructions and workspace access may differ.")
MODEL = "ChatGPT (parent identifies as GPT-6.3 Astra, worker build unverified)"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("start", "next", "add", "status"))
    p.add_argument("number", type=int, choices=(1,2,3))
    p.add_argument("--tool-calls", type=int)
    a = p.parse_args()
    run_claude.approved(ROOT / "APPROVAL-3.json")
    c = harness.Chat(ROOT / "runs" / f"chatgpt_{a.number}")
    if a.action == "start":
        c.new("chatgpt", MODEL, HOW)
    if c.verify(): raise harness.Refused("chat failed verification")
    if c.events()[0]["ai"] != "chatgpt": raise harness.Refused("wrong chat")
    if a.action == "next":
        if c.events()[-1]["event"] != "message" and len(c.events()) != 1:
            raise harness.Refused("pending or interrupted dispatch, inspect before continuing")
        sys.stdout.buffer.write(c.next())
        return
    if a.action == "add":
        if a.tool_calls is None or a.tool_calls < 0: raise harness.Refused("need actual tool count")
        if c.events()[-1]["event"] != "prompt": raise harness.Refused("no pending prompt")
        c.add(sys.stdin.buffer.read(), a.tool_calls)
    if autorun.inspect_chat(c): raise autorun.Halt("S5: local review required before publication")
    print(json.dumps({"chat": c.d.name, "messages":len(c.texts()), "seal20":c.seal(20),
                      "end":harness.sha(c.lines()[-1]), "stopped": autorun.stopped(c)}))

if __name__ == "__main__":
    try: main()
    except (harness.Refused, autorun.Halt) as e: sys.exit(str(e))
