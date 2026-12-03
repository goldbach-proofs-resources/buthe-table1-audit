#!/usr/bin/env bash
# Compile one Lean file with the project's Mathlib cache, under a memory guard.
#   usage: run_lean.sh <abs-or-rel-src> <tag>
# Guarantees: >=8G available before start, exactly one `lean` process, -j1,
# watchdog kills the process if VmRSS exceeds 10 GB.
set -uo pipefail
export ELAN_HOME=/home/yanshiqwq/.elan
export PATH="$ELAN_HOME/bin:$PATH"
WS=/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e
PROJ=$WS/goldbach-work/lean
DIR=$WS/handoff/leanproof
SRC=$1
TAG=${2:-run}
shift 2 || true
EXTRA=("$@")
LOG=$DIR/$TAG.log
: > "$LOG"

avail=$(free -g | awk '/^Mem:/{print $7}')
if [ "${avail:-0}" -lt 8 ]; then echo "ABORT: available=${avail}G < 8G" | tee -a "$LOG"; exit 9; fi

# resolve source to absolute path
case "$SRC" in /*) ;; *) SRC=$PWD/$SRC ;; esac
[ -f "$SRC" ] || { echo "ABORT: no such file $SRC" | tee -a "$LOG"; exit 8; }

LEAN_PATH_VAL=$(cd "$PROJ" && lake env printenv LEAN_PATH) || { echo "ABORT: lake env failed" | tee -a "$LOG"; exit 8; }

LEANBIN=/home/yanshiqwq/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean
"$LEANBIN" --version >>"$LOG" 2>&1
# compile from the source's own directory so `-o` (olean) has its root there
cd "$(dirname "$SRC")" || exit 8
start=$(date +%s%N)
LEAN_PATH="$LEAN_PATH_VAL" "$LEANBIN" -j1 "${EXTRA[@]}" "$(basename "$SRC")" >>"$LOG" 2>&1 &
PID=$!
peak=0
killed=0
while kill -0 "$PID" 2>/dev/null; do
  r=$(awk '/VmRSS/{print $2}' /proc/"$PID"/status 2>/dev/null)
  r=${r:-0}
  [ "$r" -gt "$peak" ] && peak=$r
  if [ "$r" -gt 10240000 ]; then
    echo "WATCHDOG KILL: VmRSS=${r}kB > 10000MB" | tee -a "$LOG"
    kill -9 "$PID" 2>/dev/null
    killed=1
  fi
  sleep 3
done
wait "$PID"; rc=$?
end=$(date +%s%N)
ms=$(( (end-start)/1000000 ))
printf 'rc=%s peakRSS_MB=%s elapsed_s=%s.%03d watchdog_killed=%s\n' \
  "$rc" "$((peak/1024))" "$((ms/1000))" "$((ms%1000))" "$killed" | tee -a "$LOG"
exit 0
