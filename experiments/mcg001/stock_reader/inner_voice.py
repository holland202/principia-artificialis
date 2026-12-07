"""Generate and verify one local inventory count, with an optional learned review."""

import argparse
import json
import re
import sys

if __package__:
    from ..local_chat import chat_generator
    from . import cpu_qwen
    from .controller import hold
    from .reader import MAX_TEXT, Reader, decide, valid_count, valid_report
else:
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import cpu_qwen
    from local_chat import chat_generator
    from controller import hold
    from reader import MAX_TEXT, Reader, decide, valid_count, valid_report


COUNT_LINE = re.compile(r"On hand: (0|[1-9][0-9]?) (set|sets)\.", re.ASCII)


def parse_count(draft):
    if not valid_report(draft):
        return None
    match = COUNT_LINE.fullmatch(draft.strip())
    if match is None:
        return None
    count = int(match[1])
    return count if (count == 1) == (match[2] == "set") else None


def outcome(verdict, attempts, source=None):
    return dict(verdict, source=source, attempts=attempts)


def stock_report(writer, observed, incoming, *, reader=None, from_measurement=False,
                 replay_numeric_hint=False):
    """A caller-supplied measurement is the only count authority."""
    attempts = []
    if not valid_count(observed):
        return outcome(hold("observation_missing_or_invalid"), attempts)
    if not isinstance(incoming, str) or len(incoming) > MAX_TEXT:
        return outcome(hold("invalid_incoming_note"), attempts)

    prompt = (
        "Write one inventory count line based on the incoming stock note. "
        "Use the format 'On hand: N sets.' Use 'set' for 1.\n"
        f"Incoming stock note: {json.dumps(incoming, ensure_ascii=True)}"
    )
    hint = None
    for source in ("draft", "revision"):
        try:
            draft = writer(prompt)
        except Exception as exc:
            verdict = hold("generator_unavailable")
            attempts.append({"stage": source, "prompt": prompt, "error": type(exc).__name__,
                             "verdict": verdict})
            break

        parsed = parse_count(draft)
        verdict = decide(parsed, observed)
        attempt = {"stage": source, "prompt": prompt, "verdict": verdict}
        if valid_report(draft):
            attempt["draft"] = draft
        attempts.append(attempt)
        if verdict["release"] is not None:
            return outcome(verdict, attempts, source)
        if source == "draft":
            if reader is not None and valid_report(draft):
                hint = reader.read(draft)["counts"]["learned"]
                attempt["learned_hint"] = hint
            context = ""
            if valid_count(hint):
                if replay_numeric_hint:
                    context = f"Unverified reading from the previous draft: {hint}. Discard that reading.\n"
                elif parsed is None and hint != observed:
                    context = "The previous draft may conflict with the stock check.\n"
            prompt = (
                f"{context}Separate stock check: {observed} on hand. "
                "Copy the stock check count into a single line in the form 'On hand: N sets.' "
                "Use 'set' for 1. Output only that line."
            )

    if from_measurement:
        verified = decide(observed, observed)
        return outcome(dict(verified, reason="reported_from_measurement"), attempts, "measurement")
    return outcome(verdict, attempts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--incoming", help="incoming stock note (default: standard input)")
    parser.add_argument("--observed", type=int, help="independently measured count, 0–99")
    backend = parser.add_mutually_exclusive_group(required=True)
    backend.add_argument("--model", help="model identifier on the local chat server")
    backend.add_argument("--cpu-qwen", action="store_true", help="run the pinned Qwen model directly on CPU")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080/v1/chat/completions")
    parser.add_argument("--rules-only", action="store_true", help="run without the learned reader")
    parser.add_argument("--from-measurement", action="store_true",
                        help="emit a labeled measurement report if generation fails")
    parser.add_argument("--trace", action="store_true", help="include rejected drafts and review evidence")
    args = parser.parse_args()
    incoming = args.incoming if args.incoming is not None else sys.stdin.read(MAX_TEXT + 1)
    reader = None if args.rules_only else Reader.load()
    if reader is not None and reader.weights is None:
        result = outcome(hold("learned_reader_unavailable"), [])
    else:
        writer = cpu_qwen.generate if args.cpu_qwen else chat_generator(args.endpoint, args.model)
        result = stock_report(writer, args.observed, incoming,
                              reader=reader, from_measurement=args.from_measurement)
    if not args.trace:
        result.pop("attempts")
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["decision"] == "RELEASE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
