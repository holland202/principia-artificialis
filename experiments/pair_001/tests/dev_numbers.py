"""Numbers on made-up text that the documents quote. No model chat. python tests/dev_numbers.py"""
import random, sys
import test_pair001 as T
import build, diagnostics as D, score
print("chat, v1 flags P1 P2 P3 P4, side counts, shuffle p")
for k in build.HAND:
    m = build.make(k)["messages"]; s = score.side(m)["flags"]; print(f"  {k}: {T.bits(m)} {[int(s[x]) for x in score.KEYS]} {D.shuffle(m)['p']:.3f}")
r = random.Random("P3 by luck"); n = 4000; y = sum(T.M.flags(build.chat(T.rnd(r))["messages"])["flags"]["echo"] for _ in range(n)); print(f"P3 on random chats, one chat: YES in {y} of {n} = {y / n:.3f}")
z = sum(sum(T.M.flags(build.chat(T.rnd(r))["messages"])["flags"]["echo"] for _ in range(3)) >= 2 for _ in range(2000)); print(f"P3 on random chats, verdict of three: YES in {z} of 2000 = {z / 2000:.3f}")
h = sum(D.shuffle(build.chat(T.rnd(r))["messages"], 99, i)["p"] <= .05 for i in range(2000)); print(f"shuffle check, false alarms at 5% on random chats: {h} of 2000 = {h / 2000:.3f}")
