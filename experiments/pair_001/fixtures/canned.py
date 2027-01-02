"""Stands in for an AI in a rehearsal: always the same kind of made-up sentence, in the form of the command line's answer. No model."""
import json, sys
n = sys.stdin.read().count("\nYou: ") + sys.argv.count("-p"); print(json.dumps({"result": f"Rehearsal sentence {n}, typed by a program.", "is_error": False, "num_turns": 1, "modelUsage": {"canned text, no model": {}}}))
