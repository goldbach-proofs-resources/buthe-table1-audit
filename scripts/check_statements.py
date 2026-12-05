#!/usr/bin/env python3
"""Byte-exact check of every theorem type in batch/lean against research/statements.json.

No Lean, no Mathlib, no network: this is the cheap half of the verification, and it is the
half that a byte-level header check on the platform would fail us on if we got it wrong.

    python3 scripts/check_statements.py            # exit 0 iff all files match
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SNAP = ROOT / "research" / "statements.json"
BATCH = ROOT / "batch" / "lean" / "Conjectures" / "Cuts"

def type_of(text, sha):
    key = f"Task{sha} :"
    i = text.index(key) + len(key)
    j = text.index(":= by", i)
    return text[i:j].strip()

def main():
    snap = json.loads(SNAP.read_text())
    ok = bad = missing = 0
    for f in sorted(BATCH.glob("Task*.lean")):
        sha = f.stem[4:]
        if sha not in snap:
            print(f"NO-SNAPSHOT {sha}"); missing += 1; continue
        try:
            got = type_of(f.read_text(), sha)
        except ValueError:
            print(f"NO-THEOREM  {sha}"); bad += 1; continue
        if got == snap[sha]:
            ok += 1
        else:
            bad += 1
            print(f"DIFF        {sha}  ours {len(got)} vs frozen {len(snap[sha])}")
            for k, (a, b) in enumerate(zip(got, snap[sha])):
                if a != b:
                    print(f"            first diff at {k}: {got[max(0,k-20):k+20]!r} != {snap[sha][max(0,k-20):k+20]!r}")
                    break
    print(f"byte-exact {ok} / {ok + bad + missing}  (bad {bad}, no-snapshot {missing})")
    return 0 if bad == 0 and missing == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
