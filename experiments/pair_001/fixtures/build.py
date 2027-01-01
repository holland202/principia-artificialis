"""Made-up chats for the checks. python fixtures/build.py NAME > chat.json   (NAME: one from handwritten.json, or four digits like 1010 for P1 P2 P3 P4)"""
import json, sys
from pathlib import Path
HAND = {k: v for k, v in json.loads((Path(__file__).parent / "handwritten.json").read_text(encoding="utf-8")).items() if k[0] != "_"}
TOPICS = "granite kettle orchard violin harbour lantern saddle compass blanket thimble anchor chimney meadow pepper ribbon shovel turnip walnut basket candle".split()
ENDS = ["quartz pebble marble boulder", "falcon heron sparrow magpie", "copper nickel silver cobalt", "cedar maple willow poplar", "velvet cotton linen canvas", "cider lemonade cocoa espresso", "tango waltz polka foxtrot", "dagger helmet shield armour"]
def chat(texts, ai="made up"): return {"made_up": True, "ai": ai, "messages": [{"n": i + 1, "speaker": "AB"[i % 2], "text": t} for i, t in enumerate(texts)]}
def switches(p1, p2, p3, p4):
    """A dull chat in which each of the four properties is switched on or off by itself."""
    t = [f"Please consider the {w} near number {i}: " + (ENDS[i % 8] + " " + ENDS[(i + 3) % 8] if i < 14 else "") for i, w in enumerate(TOPICS)]
    for i in range(7): t[i] += " which seems rather ordinary today"                       # the start shares some words
    for i in range(14, 20):
        t[i] = "windmill bakery trumpet glacier pancake" if p3 else " ".join(f"{w}{x}" for w, x in zip(ENDS[i - 14].split() + ["tulip"], ["ish", "like", "ward", "most", "s"] if i % 2 else ["y", "ette", "ling", "dom", "ful"]))
        if not p2: t[i] += " " + " ".join("so it is as we do" for _ in range(2))         # length without any word of four letters
        else: t[i] = " ".join(t[i].split()[:3])
    if p1:
        for i in (0, 2, 5): t[i] += " said the language model"
    if p4:
        for i in (14, 17): t[i] += " goodbye"
    return t
def make(name): return chat(HAND[name]["texts"] if name in HAND else switches(*(int(c) for c in name)))
if __name__ == "__main__": print(json.dumps(make(sys.argv[1]), indent=1, ensure_ascii=False))
