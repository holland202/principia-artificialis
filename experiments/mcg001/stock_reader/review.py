"""Review a draft from stdin or ask a local chat model for a bounded stock report."""

import argparse
import json
from pathlib import Path
import sys

from controller import Controller
from reader import MAX_TEXT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--draft", help="draft to review (default: standard input)")
    source.add_argument("--task", help="ask the local model to write a draft")
    parser.add_argument("--observed", type=int, help="separate current physical count")
    parser.add_argument("--model", help="model ID offered by the local chat server")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080/v1/chat/completions")
    parser.add_argument("--trace", action="store_true", help="include diagnostic data for inspection")
    args = parser.parse_args()
    controller = Controller()
    if args.task is None:
        text = args.draft if args.draft is not None else sys.stdin.read(MAX_TEXT + 1)
        result, hint = controller.inspect(text, args.observed)
        if args.trace:
            result["reader_candidate"] = hint
    else:
        if not args.model:
            parser.error("--model is required with --task")
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from local_chat import chat_generator
        result = controller.generate(chat_generator(args.endpoint, args.model), args.task, args.observed)
        if not args.trace:
            result.pop("attempts")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
