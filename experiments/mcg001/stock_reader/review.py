"""Review one inventory draft supplied as an argument or piped from a local model."""

import argparse
import json
import sys

from reader import MAX_TEXT, Reader


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", help="draft text (default: standard input)")
    parser.add_argument("--observed", type=int, help="separate current physical count")
    args = parser.parse_args()
    # Allow a producer to pipe a long draft without an unbounded read.
    text = args.draft if args.draft is not None else sys.stdin.read(MAX_TEXT + 1)
    print(json.dumps(Reader.load().review(text, args.observed), ensure_ascii=True))
