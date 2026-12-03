#!/usr/bin/env python3
"""Coverage of the free goldbach.tech task pool by the Buethe Table 1 pack.

Reads
  --tasks       tasks_YYYYMMDD.json  (list with id/points/active_claims/...)
  --statements  pool_statements.json (id -> {statement, ...})

Writes a TSV with columns
  id, points, active_claims, max_exp, verdict, evidence_line

Verdicts are SYNTAX-LEVEL only, read off the Lean statement:
  T2a      constant 0.94 with an interval inside (11, 10^19]:
           one Buethe Theorem 2(a) axiom + abs_le projection.
  row:<i>  a genuine psi bound with constant < 0.94 whose interval is
           covered gap-free by Table 1 rows whose mLo/mHi are at least as
           strong as the requested constant.
  none     everything else.

No Lean, no solver, no semantic guessing: numeric literals and hypotheses of
the form `a <= x` / `x <= b` are parsed, nothing more.

Usage:
  python3 coverage.py --tasks .../tasks_20261204.json \
      --statements .../pool_statements.json --table table1.tsv \
      --out reports/coverage.tsv
"""
import argparse
import csv
import json
import math
import re
import resource
import sys
from decimal import Decimal
from pathlib import Path

resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))

NUM = r"(?:\d+(?:\.\d+)?)"

# ---------------------------------------------------------------- numeric ----


def strip_types(s: str) -> str:
    """(10 : ℝ) -> (10); keeps the arithmetic shape only."""
    return re.sub(r"\(\s*(" + NUM + r")\s*:\s*[ℝℕℤ]\s*\)", r"(\1)", s)


def _to_python(expr: str) -> str:
    """Translate a small Lean numeric expression to a whitelisted Python one."""
    s = strip_types(expr)
    s = s.replace("√", "sqrt").replace("Real.sqrt", "sqrt").replace("Real.exp", "exp")
    s = s.replace("^", "**")
    s = re.sub(r"\s+", "", s)
    # strip outer parens
    while s.startswith("(") and s.endswith(")"):
        inner = s[1:-1]
        depth = 0
        ok = True
        for ch in inner:
            depth += ch == "("
            depth -= ch == ")"
            if depth < 0:
                ok = False
                break
        if not ok or depth != 0:
            break
        s = inner
    if len(s) > 200:
        raise ValueError("expression too long")
    if not re.fullmatch(r"[0-9.+\-*/()e ]*((sqrt|exp)\([0-9.+\-*/() ]*\))?[0-9.+\-*/()e ]*", s):
        raise ValueError(f"non-arithmetic expression: {expr!r} -> {s!r}")
    # after the crude check, require only known identifiers
    for tok in re.findall(r"[A-Za-z]+", s):
        if tok not in ("sqrt", "exp", "e"):
            raise ValueError(f"unknown token {tok!r} in {expr!r}")
    if s.count("**") > 6:
        raise ValueError("too many powers")
    return s


def eval_num(expr: str) -> float:
    s = _to_python(expr)
    v = eval(s, {"__builtins__": {}}, {"sqrt": math.sqrt, "exp": math.exp})  # noqa: S307
    if not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f"bad value from {expr!r}")
    return float(v)


def max_exp_of(statement: str):
    """Largest decimal order of magnitude of a numeric literal in the text."""
    s = strip_types(statement)
    mags = []
    # 10^k literals (also (10) ^ (k))
    for m in re.finditer(r"10\s*\)?\s*\^\s*\(?\s*(\d+)\s*\)?", s):
        k = int(m.group(1))
        if 0 <= k <= 400:
            mags.append(10.0 ** min(k, 300))
    # scientific notation
    for m in re.finditer(r"(?<![\w.])(" + NUM + r")[eE](-?\d+)", s):
        mags.append(float(m.group(1)) * 10.0 ** int(m.group(2)))
    # Real.exp (k)
    for m in re.finditer(r"Real\.exp\s*\(\s*(\d+(?:\.\d+)?)\s*\)", s):
        k = float(m.group(1))
        if 0 <= k <= 2000:
            mags.append(math.exp(min(k, 700)))
    # plain numbers not part of an exponent
    stripped = re.sub(r"10\s*\)?\s*\^\s*\(?\s*\d+\s*\)?", " ", s)
    for m in re.finditer(r"(?<![\w.])(" + NUM + r")(?![\w.])", stripped):
        try:
            v = float(m.group(1))
        except ValueError:
            continue
        mags.append(v)
    exps = [math.floor(math.log10(v)) for v in mags if v >= 1]
    return max(exps) if exps else "-"


def fmt(v: float) -> str:
    if not math.isfinite(v):
        return "inf" if v > 0 else "-inf"
    if v == 0:
        return "0"
    a = abs(v)
    if a >= 1000:
        e = math.floor(math.log10(a))
        c = v / 10.0 ** e
        if abs(c - round(c)) < 1e-9 and round(c) == 1:
            return f"10^{e}"
        return f"{c:.6g}e{e}"
    if abs(v - round(v)) < 1e-12:
        return str(int(round(v)))
    return f"{v:.6g}"


# --------------------------------------------------------------- statements --


def split_top_arrows(s: str):
    """Split on -> at paren depth 0."""
    out, depth, cur = [], 0, ""
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and s.startswith("→", i):
            out.append(cur)
            cur = ""
            i += 1
            continue
        cur += ch
        i += 1
    out.append(cur)
    return out


def _drop_unclosed_lead_paren(c: str) -> str:
    """Drop a leading '(' only when it is a stray binder wrapper (never closes)."""
    if not c.startswith("("):
        return c
    depth = 0
    for i, ch in enumerate(c):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and i < len(c) - 1:
            return c          # the leading paren closes early: a real group
    return c[1:].strip() if depth > 0 else c


def parse_interval(statement: str):
    """Return (lo, hi) from hypotheses of the form a <= x1 / x1 <= b."""
    lo, hi = -math.inf, math.inf
    body = re.sub(r"∀\s*\(?x1\s*:\s*ℝ\)?\s*,", "", statement)
    for clause in re.split(r"→|∧", body):
        c = clause.strip().lstrip(",").strip()
        c = _drop_unclosed_lead_paren(c)
        c = c.strip()
        m = re.fullmatch(r"(.+?)\s*(≤|<)\s*x1", c)
        if m:
            try:
                lo = max(lo, eval_num(m.group(1)))
            except ValueError:
                pass
            continue
        m = re.fullmatch(r"x1\s*(≤|<)\s*(.+)", c)
        if m:
            try:
                hi = min(hi, eval_num(m.group(2)))
            except ValueError:
                pass
    return lo, hi


PSI_CONST_RE = re.compile(r"(\d+\.\d+)\s*\*\s*(?:√x1|Real\.sqrt\s*x1)")


def classify_psi(statement: str):
    """Return dict with constant C, sides, interval, or None if not a psi bound."""
    if "Chebyshev.psi" not in statement:
        return None
    m = PSI_CONST_RE.search(statement)
    if not m:
        # relative-error forms such as 193378e-13 * x1
        return {
            "kind": "psi-relative" if re.search(r"\*\s*x1", statement) else "psi-other",
            "C": None,
            "sides": set(),
            "interval": parse_interval(statement),
        }
    C = Decimal(m.group(1))
    body = statement.split("→")[-1]
    sides = set()
    if "|Chebyshev.psi" in body:
        sides = {"lower", "upper"}
    elif "Chebyshev.psi x1 - x1 ≤" in body or "Chebyshev.psi x1 ≤ x1 +" in body:
        sides = {"upper"}
    elif "-(0.94" in body or re.search(r"-\s*\(\s*\d+\.\d+\s*\*", body):
        sides = {"lower"}
    elif "x1 - Chebyshev.psi x1 ≤" in body:
        sides = {"upper"}
    elif "x1 -" in body and "≤ Chebyshev.psi x1" in body:
        sides = {"lower"}
    return {"kind": "psi", "C": C, "sides": sides, "interval": parse_interval(statement)}


# --------------------------------------------------------------------- rows --


def load_rows(table_path: Path):
    rows = []
    for r in csv.DictReader(open(table_path, newline=""), delimiter="\t"):
        rows.append({
            "idx": int(r["idx"]),
            "x": int(r["x"]),
            "mLo": int(r["mLo"]),
            "mHi": int(r["mHi"]),
        })
    return rows


def rows_covering(rows, lo, hi):
    """Smallest list of Table 1 cells whose union covers [lo, hi]; None on a gap."""
    if lo is None or hi is None or not (math.isfinite(lo) and math.isfinite(hi)):
        return None
    if hi > 2 * max(r["x"] for r in rows) or lo < min(r["x"] for r in rows):
        return None
    start = None
    for r in sorted(rows, key=lambda r: r["x"]):
        if r["x"] <= lo <= 2 * r["x"]:
            start = r
    if start is None:
        return None
    sel = [start]
    cover = 2 * start["x"]
    while cover < hi:
        nxt = [r for r in rows if r["x"] <= cover < 2 * r["x"] and r not in sel]
        if not nxt:
            return None
        nxt.sort(key=lambda r: r["x"])
        sel.append(nxt[-1])
        cover = 2 * nxt[-1]["x"]
    return sel


def row_verdict(rows, C, sides, lo, hi):
    C100 = C * 100
    sel = rows_covering(rows, lo, hi)
    if sel is None:
        return None, "no gap-free Table 1 cover"
    if "upper" in sides and any(r["mHi"] > C100 for r in sel):
        bad = [r["idx"] for r in sel if r["mHi"] > C100]
        return None, f"cover exists but mHi too weak on {bad}"
    if "lower" in sides and any(r["mLo"] < -C100 for r in sel):
        bad = [r["idx"] for r in sel if r["mLo"] < -C100]
        return None, f"cover exists but mLo too weak on {bad}"
    if not sides:
        return None, "psi statement, but no recognised <=/>= side"
    return sel, "ok"


# ------------------------------------------------------------------ verdict --


def classify(task, stmt_rec, rows):
    if stmt_rec is None:
        return "none", "-", "no frozen Lean statement in the 607-entry snapshot (plain_statement only)"
    s = stmt_rec["statement"]
    mx = max_exp_of(s)

    info = classify_psi(s)
    if info and info["kind"] in ("psi", "psi-relative") and s.count("∀") > 1:
        return "none", mx, f"multi-segment conjunction ({s.count('∀')} quantified windows); not one Table 1 window"
    if info and info["kind"] == "psi":
        C, sides, (lo, hi) = info["C"], info["sides"], info["interval"]
        if C == Decimal("0.94"):
            if math.isfinite(lo) and math.isfinite(hi) and lo > 11 and hi <= 10**19:
                extra = ""
                if "∧ 0 ≤ x1" in s or "∧ (0 : ℝ) ≤ x1" in s:
                    extra = "; plus trivial 0<=x"
                return (
                    "T2a",
                    mx,
                    f"c=0.94*sqrt(x); I=[{fmt(lo)},{fmt(hi)}] ⊂ (11,1e19]; sides={'+'.join(sorted(sides))}{extra}",
                )
            verdict, why = row_verdict(rows, C, sides, lo, hi)
            if verdict:
                ids = "+".join(str(r["idx"]) for r in verdict)
                return f"row:{ids}", mx, f"c=0.94; I outside (11,1e19] but rows {ids} cover it"
            return "none", mx, f"c=0.94 but I=[{fmt(lo)},{fmt(hi)}] not inside (11,1e19] ({why})"
        # tighter constant: Table 1 rows can close it
        verdict, why = row_verdict(rows, C, sides, lo, hi)
        if verdict:
            ids = "+".join(str(r["idx"]) for r in verdict)
            return f"row:{ids}", mx, (
                f"c={C}*sqrt(x); I=[{fmt(lo)},{fmt(hi)}]; rows {ids} gap-free, "
                f"mLo/mHi meet c"
            )
        return "none", mx, f"c={C}*sqrt(x); I=[{fmt(lo)},{fmt(hi)}]; {why}"
    if info and info["kind"] == "psi-relative":
        lo, hi = info["interval"]
        return (
            "none",
            mx,
            f"relative psi bound (c*x, not c*sqrt(x)); I=[{fmt(lo)},{fmt(hi)}]; not a Table 1 constant",
        )

    # non-psi: report a short syntactic reason
    if "Chebyshev.psi" in s and " then " in s:
        return "none", mx, "piecewise (if-then-else) constant; not one constant, so no single Table 1 row set"
    if "Chebyshev.theta" in s:
        lo, hi = parse_interval(s)
        cs = sorted(set(re.findall(
            r"(\d+(?:\.\d+)?|\d+(?:\.\d+)?e-?\d+)\s*(?::\s*ℝ\s*)?\)?\s*\*\s*√x1", s)))
        return (
            "none",
            mx,
            f"Chebyshev.theta bound; constants={','.join(cs) or 'none'} (no 0.94); I=[{fmt(lo)},{fmt(hi)}]",
        )
    if "∃" in s:
        return "none", mx, "analytic/existential statement (∃); no explicit pointwise psi/theta bound"
    if "∑'" in s or "∫" in s:
        return "none", mx, "sum/integral statement; no explicit pointwise psi/theta bound"
    if "∑" in s:
        return "none", mx, "explicit-sum statement; no psi/theta bound"
    return "none", mx, "no psi/theta bound in statement"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--statements", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    tasks = json.load(open(args.tasks))["tasks"]
    stmts = json.load(open(args.statements))
    rows = load_rows(Path(args.table))

    free = [t for t in tasks if t["active_claims"] == 0]
    out = []
    for t in free:
        rec = stmts.get(t["id"])
        verdict, mx, ev = classify(t, rec, rows)
        out.append({
            "id": t["id"],
            "points": t["points"],
            "active_claims": t["active_claims"],
            "max_exp": mx,
            "verdict": verdict,
            "evidence_line": ev,
        })

    rank = {"T2a": 0, "row": 1, "none": 2}
    out.sort(key=lambda r: (rank[r["verdict"].split(":")[0]], -r["points"], r["id"]))

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    with open(outp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "points", "active_claims", "max_exp", "verdict", "evidence_line"],
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    n_t2a = sum(1 for r in out if r["verdict"] == "T2a")
    n_row = sum(1 for r in out if r["verdict"].startswith("row:"))
    n_none = len(out) - n_t2a - n_row
    print(f"tasks={len(tasks)} free={len(free)} -> {outp}")
    print(f"T2a={n_t2a} row={n_row} none={n_none}")
    print("sample T2a:")
    for r in [r for r in out if r["verdict"] == "T2a"][:3]:
        print(" ", r["id"], r["points"], r["max_exp"], r["evidence_line"])
    print("none buckets:")
    from collections import Counter
    c = Counter(r["evidence_line"].split(";")[0] for r in out if r["verdict"] == "none")
    for k, v in c.most_common(10):
        print(f"  {v:4d}  {k}")


if __name__ == "__main__":
    main()
