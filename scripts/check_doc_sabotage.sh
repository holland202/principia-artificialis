#!/usr/bin/env bash
# Only the exact known synthetic planted-link refusal may pass.
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
rc=0
python scripts/doc_evidence_check.py --sabotage > "$tmp/out" 2> "$tmp/err" || rc=$?
cat "$tmp/out"
if [ -s "$tmp/err" ]; then cat "$tmp/err" >&2; exit 1; fi
[ "$rc" -eq 1 ] || exit 1
printf '%s\n' 'INSTRUMENT_SELFTEST PASS' 'BROKEN_LOCAL_LINK planted; gate refuses success' > "$tmp/expected"
cmp "$tmp/expected" "$tmp/out"
