#!/usr/bin/env python3
"""Verify the three Extra.lean theorem types against today's API statements."""
import json, re, sys
from pathlib import Path

WS = Path("/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e")
LEAN = WS / "handoff/leanproof/Extra.lean"
API = WS / "handoff/leanproof/reverify_api/json"
PAIRS = {
    "task_ddcd994327b2928ec65b3f50": "L-goldbach-cut-ddcd994327b2928ec65b3f50",
    "task_9d71819fe7ab5e3668be5390": "L-goldbach-cut-9d71819fe7ab5e3668be5390",
    "task_4852f9188fd05dfe6564b445": "L-goldbach-cut-4852f9188fd05dfe6564b445",
}
norm = lambda s: re.sub(r"\s+", " ", s).strip()
src = LEAN.read_text()
ok = True
for name, tid in PAIRS.items():
    m = re.search(r"theorem\s+" + re.escape(name) + r"\s*:\s*(.*?)\s*:= by", src, re.S)
    got = norm(m.group(1))
    want = norm(json.loads((API / f"{tid}.json").read_text())["statement"])
    same = got == want
    ok &= same
    print(("MATCH  " if same else "DIFF   ") + name + "  <- " + tid)
    if not same:
        i = next(j for j in range(min(len(got), len(want))) if got[j] != want[j])
        print("  lean:", got[max(0,i-40):i+80]); print("  api :", want[max(0,i-40):i+80])
code = re.sub(r"/-.*?-/", "", src, flags=re.S)
code = re.sub(r"--[^\n]*", "", code)
print("axioms:", re.findall(r"^\s*axiom\s+(\S+)", code, re.M))
for bad in ["sorry", "admit", "native_decide", "decide!", "implemented_by"]:
    print(f"forbidden {bad!r}:", [i+1 for i,l in enumerate(code.splitlines()) if bad in l])
print("RESULT:", "OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
