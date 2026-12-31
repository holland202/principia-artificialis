#!/bin/bash
# Plays back the stored answers. It is NOT Lean and proves nothing about the proofs.
[ "$1" = --version ] && { echo "Lean (version 4.37.1, x, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)"; exit 0; }
f=expected/$2.txt; head -n -1 "$f"; exit "$(tail -1 "$f" | sed s/rc=//)"
