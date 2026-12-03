#!/usr/bin/env python3
"""Generate the Buethe Table 1 receipt pack (schema v1) from table1.tsv.

Writes:
  <out>/receipts/row_00.json ... row_30.json
  <out>/receipts/index.json

Data source of truth is table1.tsv (31 rows).  fmin/fmax come from the
author's .psb log as transcribed in that TSV; the log file sha256 values are
taken from --psb-dir when supplied, else from PINNED (recorded 2026-12-04).

Usage:
  python3 gen_receipts.py --table table1.tsv --out ../.. \
      --psb-dir 3973-data/PsiBounds

No Lean is run; this only writes JSON.
"""
import argparse
import csv
import hashlib
import json
import os
import resource
import sys
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path

resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))

SCHEMA = "goldbach.buthe.receipt/v1"
INDEX_SCHEMA = "goldbach.buthe.receipt-index/v1"

# sha256 of netpub/dnb~files/3973-data.zip (stable); the outer DNB zip is
# generated per request and is NOT hashed here (its bytes vary).
MEMBER_SHA256 = "04fc360c2cae7268cdc675ade594a48893303e69797db05663c7310482843b4a"

# sha256 of the four PsiBounds .psb logs inside 3973-data.zip (stable).
PINNED_PSB = {
    "1e10-1e12.psb": "d65ef25624019c0ce77913efe96dfa9a92fffc4fae0ed755e54ad6049c1f0b12",
    "1e12-1e14.psb": "5bd7e34fcd98ad25ff06c63f7b9751a3568fcd3e530af03265096f09b3346c11",
    "1e14-1e16.psb": "ad1c83426a905710719af1949056ce1ddd45e22e6ead890916c6902891ec9e3d",
    "1e16-1e19.psb": "4f639589251974473a666f9176746279170ef8fc7186792c6fa43b9e139a9282",
}

# idx 6 and idx 12 carry no extra hundredth on the upper bound (plain ceil);
# all other rows are ceil + 0.01.  Both exceptions are still outside fmax.
UPPER_PAD_ZERO = {6, 12}

PAPER = {
    "citation": "J. Büthe, An analytic method for bounding ψ(x)",
    "arxiv": "1511.02032v2 (2017-10-22), §6 \"Numerical results\", Table 1",
    "journal": "Math. Comp. 87 (2018), no. 312, 1991-2009",
    "doi": "10.1090/mcom/3264",
    "table": "Table 1",
}
THESIS = {
    "citation": "J. P. Büthe, Untersuchung der Primzahlzählfunktion und verwandter Funktionen",
    "degree": "Dissertation, Univ. Bonn, Juni 2014",
    "urn": "urn:nbn:de:hbz:5n-39732",
    "table": "Tabelle 4.1",
    "appendix": "Anhang B",
}
DEPOSIT = {
    "url": "https://d-nb.info/1080561056/34",
    "member": "netpub/dnb~files/3973-data.zip",
    "member_sha256": MEMBER_SHA256,
    "note": "public DNB deposit; the outer download zip is regenerated per request, the member hash is stable",
}
PNT_PLUS = {
    "repo": "AlexKontorovich/PrimeNumberTheoremAnd",
    "file": "PrimeNumberTheoremAnd/IEANTN/Buthe.lean",
    "defs": ["table_1 (31 tuples)", "eq_6_2", "theorem_2a (sorry)"],
    "role": "independent third-party transcription",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def log_file_for(x):
    if x < 10**12:
        return "1e10-1e12.psb"
    if x < 10**14:
        return "1e12-1e14.psb"
    if x < 10**16:
        return "1e14-1e16.psb"
    return "1e16-1e19.psb"


def lean_props(x, mLo, mHi):
    xs = str(x)
    lo = f"∀ t ∈ Set.Icc ({xs} : ℝ) (2 * ({xs} : ℝ)), ({mLo} : ℝ) / 100 ≤ (t - Chebyshev.psi t) / Real.sqrt t"
    hi = f"∀ t ∈ Set.Icc ({xs} : ℝ) (2 * ({xs} : ℝ)), (t - Chebyshev.psi t) / Real.sqrt t ≤ ({mHi} : ℝ) / 100"
    both = (
        f"∀ t ∈ Set.Icc ({xs} : ℝ) (2 * ({xs} : ℝ)), "
        f"({mLo} : ℝ) / 100 ≤ (t - Chebyshev.psi t) / Real.sqrt t ∧ "
        f"(t - Chebyshev.psi t) / Real.sqrt t ≤ ({mHi} : ℝ) / 100"
    )
    return {
        "combined": both,
        "lower": lo,
        "upper": hi,
        "imports": [
            "Mathlib.NumberTheory.Chebyshev",
            "Mathlib.Analysis.SpecialFunctions.Pow.Real",
        ],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, help="table1.tsv")
    ap.add_argument("--out", required=True, help="repo root that gets receipts/")
    ap.add_argument("--psb-dir", default=None, help="optional 3973-data/PsiBounds")
    ap.add_argument("--audit", default=None, help="optional audit.json (defaults to <out>/audit.json)")
    args = ap.parse_args()

    table = Path(args.table).resolve()
    out = Path(args.out).resolve()
    psbdir = Path(args.psb_dir).resolve() if args.psb_dir else None

    rows = list(csv.DictReader(open(table, newline=""), delimiter="\t"))
    if len(rows) != 31:
        sys.exit(f"expected 31 rows, got {len(rows)}")
    table_sha = sha256_file(table)

    audit_path = Path(args.audit).resolve() if args.audit else (out / "audit.json")
    run_meta = {}
    if audit_path.is_file():
        for a in json.load(open(audit_path))["rows"]:
            run_meta[a["idx"]] = {"c": a.get("c"), "eps": a.get("eps")}

    psb_sha = dict(PINNED_PSB)
    psb_verified = False
    if psbdir and psbdir.is_dir():
        for name in PINNED_PSB:
            p = psbdir / name
            if not p.is_file():
                sys.exit(f"missing {p}")
            got = sha256_file(p)
            if got != PINNED_PSB[name]:
                sys.exit(f"sha256 mismatch for {name}: {got}")
        psb_verified = True

    receipts_dir = out / "receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)

    items = []
    for r in rows:
        idx = int(r["idx"])
        x = int(r["x"])
        mLo = int(r["mLo"])
        mHi = int(r["mHi"])
        tail24 = bool(int(r["tail24"]))
        fmin = Decimal(r["fmin"])
        fmax = Decimal(r["fmax"])

        # rounding reconstruction (ROUNDING.md section 4)
        lo_calc = (fmin * 100).to_integral_value(rounding=ROUND_FLOOR) / 100 - Decimal("0.01")
        hi_plain = (fmax * 100).to_integral_value(rounding=ROUND_CEILING) / 100
        hi_pad = hi_plain + Decimal("0.01")
        mlo = Decimal(mLo) / 100
        mhi = Decimal(mHi) / 100
        if mlo != lo_calc:
            sys.exit(f"idx {idx}: lower rounding rule mismatch ({mlo} != {lo_calc})")
        if mhi not in (hi_plain, hi_pad):
            sys.exit(f"idx {idx}: upper rounding rule mismatch ({mhi})")
        pad = 0 if mhi == hi_plain else 1
        if pad != (0 if idx in UPPER_PAD_ZERO else 1):
            sys.exit(f"idx {idx}: unexpected upper pad {pad}")
        if mhi == hi_plain and idx not in UPPER_PAD_ZERO:
            sys.exit(f"idx {idx}: plain ceil outside the known exceptions")

        margin_lo = fmin - mlo          # positive = table row is outside the log bound
        margin_hi = mhi - fmax
        if margin_lo <= 0 or margin_hi <= 0:
            sys.exit(f"idx {idx}: non-positive margin")
        mlo_r = float(margin_lo.quantize(Decimal("0.000001")))
        mhi_r = float(margin_hi.quantize(Decimal("0.000001")))

        log_name = log_file_for(x)
        receipt = {
            "schema": SCHEMA,
            "idx": idx,
            "x": x,
            "mLo": mLo,
            "mHi": mHi,
            "interval": [x, 2 * x],
            "tail24": tail24,
            "fmin": float(fmin),
            "fmax": float(fmax),
            "run": dict(
                {"c": run_meta.get(idx, {}).get("c"), "eps": run_meta.get(idx, {}).get("eps")}
                if idx in run_meta else {},
                T1_max=int(r["T1max"]),
                Nzeros=int(r["Nzeros"]),
                cpu_h=float(r["cpu_h"]),
                pieces=int(r["pieces"]),
                E1_E5=[float(r[f"E{i}"]) for i in range(1, 6)],
            ),
            "margin_lo": mlo_r,
            "margin_hi": mhi_r,
            "margin_convention": {
                "margin_lo": "fmin - mLo/100 (positive: table lower bound is below the author's final lower bound)",
                "margin_hi": "mHi/100 - fmax (positive: table upper bound is above the author's final upper bound)",
                "note": "prompt form 'mLo/100 - fmin' is the negative of this; |diff| is identical. Signed form is -margin_lo.",
            },
            "rounding_rule": {
                "lower": "M^- = floor(fmin*100)/100 - 0.01",
                "upper": "M^+ = ceil(fmax*100)/100 + 0.01",
                "applied_upper_pad_hundredths": pad,
                "upper_rule_for_this_row": (
                    "ceil(fmax*100)/100 + 0.01" if pad else "ceil(fmax*100)/100 (plain ceil, no extra hundredth)"
                ),
                "outward": True,
                "verified": "lower exact 31/31; upper exact 29/31 (idx 6, 12 plain ceil); 31/31 strictly outside fmin/fmax",
                "reference": "ROUNDING.md sections 4.3-4.4",
            },
            "trust_level": "L1",
            "lean_statement": lean_props(x, mLo, mHi),
            "claim_lean": {
                "lower": f"Numerics.Buthe.r{idx:02d}_lower",
                "upper": f"Numerics.Buthe.r{idx:02d}_upper",
                "row_upper": "Numerics.Buthe.Row.upper",
                "row_lower": "Numerics.Buthe.Row.lower",
            },
            "sources": {
                "paper": dict(PAPER),
                "thesis": dict(THESIS),
                "log": dict(
                    DEPOSIT,
                    file=f"3973-data/PsiBounds/{log_name}",
                    file_sha256=psb_sha[log_name],
                    file_sha256_verified_now=psb_verified,
                    block_lookup="grid_params: x0 = the row's x",
                ),
                "pnt_plus": dict(PNT_PLUS),
            },
            "audit": {
                "level": "L1-arithmetic",
                "status": "pass",
                "checked": [
                    "table value matches paper Table 1 / thesis Tabelle 4.1 / PNT+ table_1 (31/31, DESIGN.md section 1.1)",
                    f"mHi/100 - fmax = {mhi_r:+.6f} > 0",
                    f"fmin - mLo/100 = {mlo_r:+.6f} > 0",
                    "Nzeros == N(T1max) by Riemann-von Mangoldt (31/31, DESIGN.md section 2.1)",
                    "upper/lower rounding rule reproduced from fmin/fmax",
                ],
                "not_checked": [
                    "recomputation of the zero sums (L2; needs ~1450 CPU-h, 340 GB, up to 2.9e11 zeros)",
                    "Lean kernel check (this is a literature-trusted L1 receipt, not a proof)",
                    "journal (Math. Comp.) PDF: not obtained (AMS Cloudflare 403); arXiv v2 used",
                ],
                "note": "Trust anchor is the peer-reviewed paper and the author's log, not this receipt. The receipt pins provenance and arithmetic only.",
            },
        }

        path = receipts_dir / f"row_{idx:02d}.json"
        payload = json.dumps(receipt, ensure_ascii=False, indent=2) + "\n"
        path.write_text(payload, encoding="utf-8")
        items.append({
            "idx": idx,
            "x": x,
            "mLo": mLo,
            "mHi": mHi,
            "tail24": tail24,
            "fmin": float(fmin),
            "fmax": float(fmax),
            "run": dict(
                {"c": run_meta.get(idx, {}).get("c"), "eps": run_meta.get(idx, {}).get("eps")}
                if idx in run_meta else {},
                T1_max=int(r["T1max"]),
                Nzeros=int(r["Nzeros"]),
                cpu_h=float(r["cpu_h"]),
                pieces=int(r["pieces"]),
                E1_E5=[float(r[f"E{i}"]) for i in range(1, 6)],
            ),
            "margin_lo": mlo_r,
            "margin_hi": mhi_r,
            "upper_pad_hundredths": pad,
            "receipt": f"receipts/row_{idx:02d}.json",
            "sha256": hashlib.sha256(payload.encode()).hexdigest(),
        })

    tail = [it for it in items if it["tail24"]]
    if len(tail) != 24 or tail[0]["idx"] != 7 or tail[-1]["idx"] != 30:
        sys.exit("tail24 filter is not idx 7..30")
    # seamless: consecutive x are doubles, and block boundaries overlap
    for a, b in zip(tail, tail[1:]):
        if 2 * a["x"] < b["x"]:
            sys.exit(f"gap between idx {a['idx']} and {b['idx']}")
    if 2 * tail[-1]["x"] < 10**19:
        sys.exit("tail24 does not reach 10^19")

    index = {
        "schema": INDEX_SCHEMA,
        "path_base": "repository root",
        "generated_local": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "table": {
            "file": "table1.tsv",
            "sha256": table_sha,
            "rows": len(items),
        },
        "receipt_schema": SCHEMA,
        "trust_level": "L1",
        "trust_levels": {
            "L0": "transcription: table values compared across paper / thesis / PNT+",
            "L1": "L0 + arithmetic self-consistency against the author's log (this pack); NOT recomputed",
            "L2": "recomputation of the zero sums (1450 CPU-h, 340 GB, 2.3-4.6 TB of zeros); not done",
        },
        "tail24": {
            "filter": "x >= 10^12",
            "filter_lean": "rows.filter (fun r => 10^12 <= r.x)",
            "count": len(tail),
            "idx": [it["idx"] for it in tail],
            "first_x": tail[0]["x"],
            "last_x": tail[-1]["x"],
            "coverage": [10**12, 1024 * 10**16],
            "seamless": True,
            "note": "closed cells [x,2x]; adjacent rows share the endpoint 2x, block changes overlap; not drop 6 (that would be 25 rows)",
        },
        "margins": {
            "margin_hi_min": min(it["margin_hi"] for it in items),
            "margin_hi_max": max(it["margin_hi"] for it in items),
            "margin_lo_min": min(it["margin_lo"] for it in items),
            "margin_lo_max": max(it["margin_lo"] for it in items),
            "positive": all(it["margin_lo"] > 0 and it["margin_hi"] > 0 for it in items),
        },
        "upper_pad_exceptions": {
            "idx": sorted(UPPER_PAD_ZERO),
            "note": "plain ceil(fmax*100)/100, no extra hundredth; still strictly outside fmax (+0.004436, +0.004642)",
        },
        "items": items,
    }
    (receipts_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"wrote {len(items)} receipts -> {receipts_dir}")
    print(f"tail24: {len(tail)} rows idx {tail[0]['idx']}..{tail[-1]['idx']}, covers [1e12, 1.024e19]")
    print(f"margins: hi [{index['margins']['margin_hi_min']}, {index['margins']['margin_hi_max']}], "
          f"lo [{index['margins']['margin_lo_min']}, {index['margins']['margin_lo_max']}]")
    print(f"psb hashes verified now: {psb_verified}")
    print(f"index sha256: {sha256_file(receipts_dir / 'index.json')}")


if __name__ == "__main__":
    main()
