#!/bin/sh
# FW-001 re-check. Usage: sh formal/fw_001/check.sh   (needs elan; toolchain pinned in lean-toolchain)
cd "$(dirname "$0")"
echo "lean: $(lean --version)"
sha256sum FW001.lean FW001_false.lean FW001_neg.lean FW001_sorry.lean lean-toolchain
for f in FW001 FW001_false FW001_neg FW001_sorry; do
  echo "=== $f.lean"; lean $f.lean 2>&1; echo "rc=$?"
done
