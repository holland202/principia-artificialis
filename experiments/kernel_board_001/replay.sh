set -e
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
python3 --version
sha256sum --check --quiet SHA256SUMS
python3 verify.py
for table in . repeat2 repeat3 repeat4; do
    out="$tmp/$table/replay"
    python3 pilot.py rules "$out" --timings "$table/timings.csv" > /dev/null
    for f in trials.csv summary.json events.jsonl; do
        cmp "$table/observed/$f" "$out/$f"
        echo "identical $table/observed/$f"
    done
done
wc -l observed/events.jsonl repeat*/observed/events.jsonl
python3 -m unittest -v
