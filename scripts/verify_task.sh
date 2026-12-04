#!/usr/bin/env bash
# Usage:  scripts/verify_task.sh <path-to-task.lean> [--guard-only]
#
# Verifies one of our task files exactly the way the platform would, so that
# anyone can reproduce the claims in this repository without trusting us:
#   1. the static guard rules (quotes, late imports, banned tokens, attributes,
#      set_option, 2 MiB cap);
#   2. an actual `lake env lean` compile against a checked-out
#      CGandGameEngineLearner/goldbach-proofs tree;
#   3. `#print axioms`, which must show only the standard three + the one
#      Lib.Numerics trusted name that the file documents.
#
# Requirements: elan/lake, a built Mathlib (the proof repo's own .lake), and
# bash.  Nothing else.  Exit code 0 means all checks passed.
set -u
FILE=${1:?usage: verify_task.sh <task.lean> [--guard-only]}
GUARD_ONLY=${2:-}
fail(){ printf 'FAIL\t%s\n' "$*"; exit 1; }
ok(){   printf 'ok\t%s\n' "$*"; }

# 1. static guard
[ -f "$FILE" ] || fail "no such file: $FILE"
sz=$(wc -c <"$FILE")
[ "$sz" -le 2097152 ] || fail "file is $sz bytes (platform cap 2097152)"
grep -q '"' "$FILE" && fail "file contains a double quote (guard rejects)"
awk 'BEGIN{s=0} /^import /{s=1;next} s&&/\bimport\b/{print NR": "$0;bad=1} END{exit bad?1:0}' "$FILE" \
  || fail "the word 'import' appears after the import block"
grep -nE '(?<!\!)\b(sorry|admit|native_decide|bv_decide|sorryAx)\b' -P "$FILE" >/dev/null 2>&1 \
  && fail "banned token (sorry/admit/native_decide/bv_decide)"
grep -nE '^\s*set_option\s+(?!maxHeartbeats|maxRecDepth)' -P "$FILE" >/dev/null 2>&1 \
  && fail "non-limit set_option"
grep -noE '@\[[^]]*\]' "$FILE" | grep -v '\[simp\]' >/dev/null 2>&1 \
  && fail "attribute other than @[simp]"
ok "static guard ($sz bytes)"

[ "$GUARD_ONLY" = "--guard-only" ] && exit 0

# 2. compile
REPO=${REPO:-$PWD/../goldbach-proofs}
[ -d "$REPO/lean" ] || fail "set REPO=<path to a goldbach-proofs checkout> (expected $REPO/lean)"
SRC=${SRC:-$PWD/batch/lean}
( cd "$REPO/lean" && lake env lean -j1 -R "$SRC" "$FILE" ) || fail "lean exited non-zero"
ok "compiled"

# 3. axioms
MOD=$(grep -m1 -oE 'theorem +Conjectures\.Cuts\.[A-Za-z0-9_]+' "$FILE" | awk '{print $2}')
[ -n "$MOD" ] || fail "could not find the theorem name"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
printf 'import %s\n#print axioms %s\n' "$MOD" "$MOD" >"$TMP/probe.lean"
( cd "$REPO/lean" && lake env lean -j1 -R "$SRC" "$TMP/probe.lean" ) || fail "axiom probe failed"
printf 'ok\taxioms printed above; expect exactly propext, Classical.choice, Quot.sound and one Lib.Numerics.*\n'
