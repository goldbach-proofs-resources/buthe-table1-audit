#!/usr/bin/env python3
"""Compare today's API statements against the Lean theorem types, verbatim
after whitespace normalisation. Writes REVERIFY.tsv and a summary JSON."""
import json, re, sys
from pathlib import Path

WS = Path("/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e")
LEANDIR = WS / "pub/buthe-table1-audit/lean"
API = WS / "handoff/leanproof/reverify_api/json"
COV = LEANDIR / "COVERAGE.tsv"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def truthy(v):
    return "yes" if v is True else ("no" if v in (False, None) else str(v))


# --- parse theorem types out of the two Lean files -------------------------
def parse_theorems(path: Path):
    src = path.read_text()
    # strip block comments and line comments to avoid matching doc text
    code = re.sub(r"/-.*?-/", "", src, flags=re.S)
    code = re.sub(r"--[^\n]*", "", code)
    out = {}
    for m in re.finditer(r"theorem\s+(task_[0-9a-f]{24})\s*:\s*(.*?)\s*:= by", code, re.S):
        out[m.group(1)] = norm(m.group(2))
    return out

thms = {}
for f in ["Buthe2a_Full.lean", "Bmobr.lean"]:
    for k, v in parse_theorems(LEANDIR / f).items():
        thms[k] = (f, v)
print(f"parsed {len(thms)} theorem types", file=sys.stderr)

rows = []
ids = [l.strip() for l in (WS / "handoff/leanproof/reverify_api/ids.txt").read_text().splitlines() if l.strip()]
cov = [l.split("\t") for l in COV.read_text().splitlines()[1:] if l.strip()]
cov = [r for r in cov if r[0] in set(ids)]
assert len(cov) == 54 and len(ids) == 54, (len(cov), len(ids))
for r in cov:
    tid = r[0]
    d = json.loads((API / f"{tid}.json").read_text())
    stmt = d.get("statement")
    name = "task_" + tid.replace("L-goldbach-cut-", "")
    got = thms.get(name)
    if stmt is None:
        match, note = "NO_STATEMENT", "API returned no `statement` field"
    elif got is None:
        match, note = "NO_THEOREM", f"no theorem {name} in Lean files"
    else:
        fname, typ = got
        if norm(stmt) == typ:
            match, note = "MATCH", f"{fname}"
        else:
            a, b = norm(stmt), typ
            i = next((j for j in range(min(len(a), len(b))) if a[j] != b[j]), min(len(a), len(b)))
            lo = max(0, i - 40)
            match = "DIFF"
            note = (f"{fname}: first diff at char {i}: api={a[lo:i+60]!r} lean={b[lo:i+60]!r}")
    flags = []
    if d.get("proved") is True: flags.append("PROVED")
    if d.get("claims_closed") is True: flags.append("CLAIMS_CLOSED")
    if d.get("active_claims", 0): flags.append(f"active_claims={d['active_claims']}")
    if d.get("pending_verifications", 0): flags.append(f"pending_verifications={d['pending_verifications']}")
    if d.get("claims_closed_reason"): flags.append(f"reason={d['claims_closed_reason']}")
    note = (note + " | " + " ".join(flags)) if flags else note
    rows.append((tid, str(d.get("points")), truthy(d.get("proved")), truthy(d.get("claims_closed")),
                 "" if d.get("claims_closed_reason") is None else str(d.get("claims_closed_reason")),
                 match, note))

hdr = "task_id\tpoints_now\tproved\tclaims_closed\treason\tstmt_match\tnote"
(WS / "handoff/leanproof/REVERIFY.tsv").write_text(hdr + "\n" + "\n".join("\t".join(x) for x in rows) + "\n")
print(hdr)
for x in rows:
    print("\t".join(x))

nmatch = sum(1 for x in rows if x[5] == "MATCH")
nproved = sum(1 for x in rows if x[2] == "yes")
nclosed = sum(1 for x in rows if x[3] == "yes")
nactive = sum(1 for x in rows if "active_claims=" in x[6])
pts_all = sum(int(x[1]) for x in rows)
# points that are claimable today: not proved, not claims_closed, no active claims
claimable = [x for x in rows if x[2] == "no" and x[3] == "no"
             and "active_claims=" not in x[6] and "pending_verifications=" not in x[6]]
summary = {
  "n": len(rows), "match": nmatch, "diff_or_missing": len(rows) - nmatch,
  "proved": nproved, "claims_closed": nclosed, "active_claims": nactive,
  "pending_verifications": sum(1 for x in rows if "pending_verifications=" in x[6]),
  "points_all": pts_all,
  "points_claimable_now": sum(int(x[1]) for x in claimable),
  "n_claimable_now": len(claimable),
}
(WS / "handoff/leanproof/reverify_api/summary.json").write_text(json.dumps(summary, indent=1))
print(json.dumps(summary, indent=1), file=sys.stderr)
