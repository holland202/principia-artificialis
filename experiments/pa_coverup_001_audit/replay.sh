#!/usr/bin/env bash
# From the audit tree, replay against local copies of the two public source trees.
set -eu
if [ "$#" -ne 2 ]; then
    echo "usage: bash replay.sh PA_CHECKOUT SV_CHECKOUT" >&2
    exit 2
fi
here=$(cd "$(dirname "$0")" && pwd)
pa=$(cd "$1" && pwd)
sv=$(cd "$2" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir -p "$tmp/work" "$tmp/kit" "$tmp/home"
export PYTHONDONTWRITEBYTECODE=1 HOME="$tmp/home" TMPDIR="$tmp/home"
ln -s "$pa" "$tmp/kit/pa"
ln -s "$sv" "$tmp/kit/sv"
cp "$here/"*.py "$tmp/work/"
cd "$tmp/kit"
sha256sum --check --quiet "$here/SOURCES.sha256"
python3 --version
python3 ../work/independent.py
cmp ../work/findings.json "$here/../../results/PA-COVERUP-001-AUDIT/findings.json"
sha256sum ../work/findings.json
for test in compare rivals scope probes additional pairs; do
    python3 "../work/$test.py"
done
sha256sum --check --quiet "$here/SOURCES.sha256"
echo "Reviewer scripts finished. This replay prints observations. It does not score a new case set."
