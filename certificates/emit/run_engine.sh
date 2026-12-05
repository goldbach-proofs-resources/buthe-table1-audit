#!/bin/sh
set -e
R=/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e/handoff/emit
cd $R/root
export LEAN_PATH=$(cat $R/logs/leanpath.txt)
ulimit -v 14680064
exec /usr/bin/time -v /home/yanshiqwq/.elan/bin/lean -j 1 -s 131072 -R . -o Conjectures/Cuts/W11bEngine.olean Conjectures/Cuts/W11bEngine.lean
