#!/usr/bin/env python3
"""Check that every theorem type in Buthe2a.lean is the frozen task statement
verbatim (modulo whitespace) from the platform API snapshot.

Usage: verify_stmts.py [leanfile]
Prints one line per theorem: name, snapshot id, MATCH/DIFF, and writes rc.
"""
import json
import re
import sys
from pathlib import Path

WS = Path("/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e")
LEAN = Path(sys.argv[1]) if len(sys.argv) > 1 else WS / "handoff/leanproof/Buthe2a.lean"
SNAPDIR = WS / "handoff/triage/tasks_api"

# theorem name in the Lean file  ->  pool task id
PAIRS = {
    "task_cc06f2117ef76f499077bcc3": "L-goldbach-cut-cc06f2117ef76f499077bcc3",
    "task_dc020fe256f426af9c414594": "L-goldbach-cut-dc020fe256f426af9c414594",
    "task_8ad20b50f23b0177733da610": "L-goldbach-cut-8ad20b50f23b0177733da610",
    "task_e2fa1784786a076297930b27": "L-goldbach-cut-e2fa1784786a076297930b27",
    "task_8c8d4336aafe8cf26e14733f": "L-goldbach-cut-8c8d4336aafe8cf26e14733f",
}

src = LEAN.read_text()


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


ok = True
for name, tid in PAIRS.items():
    m = re.search(r"theorem\s+" + re.escape(name) + r"\s*:\s*(.*?)\s*:= by", src, re.S)
    if not m:
        print(f"MISSING  {name}")
        ok = False
        continue
    got = norm(m.group(1))
    want = norm(json.loads((SNAPDIR / f"{tid}.json").read_text())["statement"])
    same = got == want
    ok = ok and same
    print(("MATCH  " if same else "DIFF   ") + f"{name}  <- {tid}")
    if not same:
        print("   file:", got)
        print("   snap:", want)

# structural audit of the Lean source (comments stripped: the header comment
# names the forbidden tactics, so auditing raw text would false-positive)
code = re.sub(r"/-.*?-/", "", src, flags=re.S)
code = re.sub(r"--[^\n]*", "", code)
axioms = re.findall(r"^\s*axiom\s+(\S+)", code, re.M)
print("axioms declared:", axioms)
if len(axioms) != 1:
    ok = False
for bad in ["sorry", "admit", "native_decide", "decide!", "implemented_by"]:
    hits = [i + 1 for i, l in enumerate(code.splitlines()) if bad in l]
    print(f"forbidden token {bad!r}: lines {hits}")
    if hits:
        ok = False
print("RESULT:", "OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
