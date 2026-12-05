#!/bin/sh
# reproduce handoff/corr (single process, <2 GB, ~5 min: psi is 75 s, banks are 30-70 s)
set -e
cd "$(dirname "$0")/.."
gcc -O3 -march=native -o corr  src/corr.c  -lm
gcc -O3 -march=native -o pages src/pages.c -lm
./corr moments 17764351 10001334288                    > out/moments_anchor.txt   # corr4(A), A=1e10
./corr psi 10000000000                                 > out/psi1e10.txt          # psi(1e10)
./corr moments 1776203961 500001947664 500203274256     > out/moments_A0.txt       # record r0 endpoints
./pages 451942590 451942591 451942592 451942593 451942594 451942595 451942596 451942597 451942598 \
        451949344 451949345 451949346 451949347 451949348 451949349 451949350 451949351 451949352 451949353 \
        > out/pages.txt
python3 src/check.py                                   # -> CHECK.tsv + out/summary.txt
