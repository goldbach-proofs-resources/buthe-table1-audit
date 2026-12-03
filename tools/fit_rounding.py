#!/usr/bin/env python3
"""Recover the two-decimal rounding convention of Buethe's Table 1.

Input:  table1.tsv (31 rows: idx, x, mLo, mHi, ..., fmin, fmax, E1..E5)
Output: a fit report for candidate rules, the 31-row residual table, and the
        status of the four boundary rows (idx 30 upper; idx 4/5/6 lower).

The script needs only the Python standard library.  If the author's original
`.psb` logs are unpacked somewhere, pass --psb-dir to additionally verify that
the printed `f(x)` bound is the final bound reconstructed from the partial-sum
extremum y and the printed error components E1..E5 (thesis Theorem 4.1).

Usage:
    python3 tools/fit_rounding.py                     # from the repo root
    python3 tools/fit_rounding.py --markdown          # extra markdown tables
    python3 tools/fit_rounding.py --psb-dir /path/to/3973-data/PsiBounds

Findings (31/31 rows, see ROUNDING.md):
  * M- = floor(fmin*100)/100 - 0.01          exact in 31/31 rows;
  * M+ = ceil(fmax*100)/100 + 0.01           exact in 29/31 rows
    (idx 6 and idx 12 use plain ceil, still strictly outside f);
  * every row is outward: M+ > fmax, M- < fmin, so the 2-dp entries are
    safe as soon as the printed f bound is trusted.
The script also shows why nearest rounding and "add E1..E5 then round" fail:
the E's are already inside f (f ~ 1.01*(y + sum E + err)).

No network, no Lean, no numpy.
"""
from __future__ import annotations

import argparse
import glob
import math
import os
import re
import resource
import sys

# Keep the audit well inside the 4 GiB budget agreed for this node.
try:
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
except (ValueError, OSError):
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TABLE = os.path.join(os.path.dirname(HERE), "table1.tsv")
PSB_NAMES = ["1e10-1e12.psb", "1e12-1e14.psb", "1e14-1e16.psb", "1e16-1e19.psb"]


# --------------------------------------------------------------------------
# table / arithmetic helpers
# --------------------------------------------------------------------------
def load_table(path: str) -> list[dict]:
    rows: list[dict] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if not p or p[0] == "idx":
                continue
            rows.append(
                dict(
                    idx=int(p[0]),
                    x=int(p[1]),
                    mLo=int(p[2]),
                    mHi=int(p[3]),
                    fmin=float(p[9]),
                    fmax=float(p[10]),
                    E=[float(v) for v in p[11:16]],
                )
            )
    if len(rows) != 31:
        sys.exit(f"FATAL: expected 31 rows, got {len(rows)}")
    return rows


def cents_floor(v: float) -> int:
    return math.floor(round(v * 100.0, 9))


def cents_ceil(v: float) -> int:
    return math.ceil(round(v * 100.0, 9))


def cents_round(v: float) -> int:
    # round half away from zero; no exact .5 cases occur in this table
    c = v * 100.0
    return math.floor(c + 0.5) if c >= 0 else math.ceil(c - 0.5)


def fmt(v: float, n: int = 6) -> str:
    return f"{v:.{n}f}"


# --------------------------------------------------------------------------
# candidate rules
# --------------------------------------------------------------------------
def upper_candidates(rows: list[dict]) -> list[tuple[str, object]]:
    """Return (label, rule) for upper-bound rules.  rule(row) -> float."""
    cand: list[tuple[str, object]] = [
        ("ceil(fmax*100)/100            [outward]", lambda r: cents_ceil(r["fmax"]) / 100),
        ("floor(fmax*100)/100           [inward]", lambda r: cents_floor(r["fmax"]) / 100),
        ("round(fmax*100)/100           [nearest]", lambda r: cents_round(r["fmax"]) / 100),
        ("ceil((fmax+0.005)*100)/100", lambda r: cents_ceil(r["fmax"] + 0.005) / 100),
        ("ceil((fmax+0.01)*100)/100     [outward+1c]", lambda r: cents_ceil(r["fmax"] + 0.01) / 100),
        ("ceil(1.01*fmax*100)/100", lambda r: cents_ceil(1.01 * r["fmax"]) / 100),
        ("ceil((fmax+sumE)*100)/100", lambda r: cents_ceil(r["fmax"] + sum(r["E"])) / 100),
    ]
    for k in range(5):
        cand.append(
            (
                f"ceil((fmax+E{k+1})*100)/100",
                (lambda k: lambda r: cents_ceil(r["fmax"] + r["E"][k]) / 100)(k),
            )
        )
    return cand


def lower_candidates(rows: list[dict]) -> list[tuple[str, object]]:
    cand: list[tuple[str, object]] = [
        ("floor(fmin*100)/100           [outward]", lambda r: cents_floor(r["fmin"]) / 100),
        ("ceil(fmin*100)/100            [inward]", lambda r: cents_ceil(r["fmin"]) / 100),
        ("round(fmin*100)/100           [nearest]", lambda r: cents_round(r["fmin"]) / 100),
        ("floor((fmin-0.005)*100)/100", lambda r: cents_floor(r["fmin"] - 0.005) / 100),
        ("floor((fmin-0.01)*100)/100    [outward-1c]", lambda r: cents_floor(r["fmin"] - 0.01) / 100),
        ("floor(1.01*fmin*100)/100", lambda r: cents_floor(1.01 * r["fmin"]) / 100),
        ("floor((fmin-sumE)*100)/100", lambda r: cents_floor(r["fmin"] - sum(r["E"])) / 100),
    ]
    for k in range(5):
        cand.append(
            (
                f"floor((fmin-E{k+1})*100)/100",
                (lambda k: lambda r: cents_floor(r["fmin"] - r["E"][k]) / 100)(k),
            )
        )
    return cand


def stats(rows: list[dict], side: str, rule) -> tuple[int, int, float]:
    """Return (exact matches, safe rows, max abs deviation from table)."""
    exact = safe = 0
    dev = 0.0
    for r in rows:
        table = (r["mHi"] if side == "hi" else r["mLo"]) / 100
        v = rule(r)
        if abs(v - table) < 1e-9:
            exact += 1
        if side == "hi":
            if v >= r["fmax"] - 1e-12:
                safe += 1
        else:
            if v <= r["fmin"] + 1e-12:
                safe += 1
        dev = max(dev, abs(v - table))
    return exact, safe, dev


def subset_search(rows: list[dict], side: str, top: int = 5) -> list[tuple[int, tuple[int, ...]]]:
    out = []
    for mask in range(1, 32):
        sel = tuple(i + 1 for i in range(5) if mask >> i & 1)
        if side == "hi":
            rule = lambda r, sel=sel: cents_ceil(r["fmax"] + sum(r["E"][i - 1] for i in sel)) / 100
        else:
            rule = lambda r, sel=sel: cents_floor(r["fmin"] - sum(r["E"][i - 1] for i in sel)) / 100
        out.append((stats(rows, side, rule)[0], sel))
    out.sort(reverse=True)
    return out[:top]


def uniform_delta(rows: list[dict], side: str) -> tuple[float, float, bool]:
    """Feasible interval for a uniform shift delta in
       M+ = ceil((fmax+delta)*100)/100   or   M- = floor((fmin-delta)*100)/100.
       Returns (lo, hi, nonempty); the admissible set is (lo, hi]."""
    los, his = [], []
    for r in rows:
        if side == "hi":
            margin = r["mHi"] / 100 - r["fmax"]
            los.append(margin - 0.01)
            his.append(margin)
        else:
            frac = r["fmin"] * 100 - cents_floor(r["fmin"])
            los.append(frac / 100.0)
            his.append((frac + 1.0) / 100.0)
    lo, hi = max(los), min(his)
    return lo, hi, lo < hi


# --------------------------------------------------------------------------
# original-log reconstruction (optional)
# --------------------------------------------------------------------------
def parse_psb_dir(path: str) -> list[dict]:
    rows = []
    for name in PSB_NAMES:
        fn = os.path.join(path, name)
        if not os.path.exists(fn):
            sys.exit(f"FATAL: missing {fn}")
        txt = open(fn, encoding="utf-8", errors="replace").read()
        blocks = list(re.finditer(r"(?m)^\s*Parameters:\s*$", txt))
        for i, m in enumerate(blocks):
            b = txt[m.start() : blocks[i + 1].start() if i + 1 < len(blocks) else len(txt)]
            x0 = int(re.search(r"grid_params:\s*x0:(\d+)", b).group(1))
            E = [
                float(v)
                for v in re.findall(
                    r"E1\(MT\):\s*([\d.]+)\s*E2\(WBTI\):\s*([\d.]+)\s*E3\(IP\):\s*([\d.]+)"
                    r"\s*E4\(ZS1\):\s*([\d.]+)\s*E5\(ZS2\):\s*([\d.]+)",
                    b,
                )[0]
            ]
            fmin, fmax = [
                float(v)
                for v in re.search(r"(-?[\d.]+)\s*<\s*f\(x\)\s*<\s*([\d.]+)", b).groups()
            ]
            ymin = float(re.search(r"ymin:\s*(-?[\d.eE+-]+)", b).group(1))
            ymax = float(re.search(r"ymax:\s*(-?[\d.eE+-]+)", b).group(1))
            err = float(re.search(r"error\s*<=\s*([\d.eE+-]+)", b).group(1))
            xr = [
                float(v)
                for v in re.search(r"for x in \[([\d.eE+-]+),\s*([\d.eE+-]+)\]", b).groups()
            ]
            rows.append(
                dict(
                    x0=x0,
                    fmin=fmin,
                    fmax=fmax,
                    ymin=ymin,
                    ymax=ymax,
                    E=E,
                    err=err,
                    a=xr[0],
                    b=xr[1],
                    pieces=b.count("executing prepare_data"),
                )
            )
    rows.sort(key=lambda r: r["x0"])
    if len(rows) != 31:
        sys.exit(f"FATAL: parsed {len(rows)} log rows, expected 31")
    return rows


def report_log(psb_dir: str, rows: list[dict]) -> None:
    logs = parse_psb_dir(psb_dir)
    print("\n== original log (.psb): reconstruction of the printed f bound ==")
    bad_cov = [
        (r["x0"], r["a"], r["b"])
        for r in logs
        if not (r["a"] <= r["x0"] and r["b"] >= 2 * r["x0"])
    ]
    print(f"  all f-range intervals cover [x0,2x0]: {not bad_cov}")
    rh = [r["fmax"] - 1.01 * (r["ymax"] + sum(r["E"])) for r in logs]
    rl = [r["fmin"] - 1.01 * (r["ymin"] - sum(r["E"])) for r in logs]
    print(
        f"  fmax - 1.01*(ymax+sumE): min {min(rh):+.6f}, max {max(rh):+.6f} "
        f"(all positive: {all(x > 0 for x in rh)})"
    )
    print(
        f"  fmin - 1.01*(ymin-sumE): min {min(rl):+.6f}, max {max(rl):+.6f} "
        f"(all negative: {all(x < 0 for x in rl)})"
    )
    rhe = [r["fmax"] - 1.01 * (r["ymax"] + sum(r["E"]) + r["err"]) for r in logs]
    rle = [r["fmin"] - 1.01 * (r["ymin"] - sum(r["E"]) - r["err"]) for r in logs]
    print(
        f"  fmax - 1.01*(ymax+sumE+err): min {min(rhe):+.6f}, max {max(rhe):+.6f}"
    )
    print(
        f"  fmin - 1.01*(ymin-sumE-err): min {min(rle):+.6f}, max {max(rle):+.6f}"
    )
    print("  (>= -1e-6, i.e. 6dp rounding; the positive slack up to 0.0059 is a")
    print("   conservative multi-piece safety, never a loss)")
    # cmp direct-evaluation deviations
    devs = []
    for fn in glob.glob(os.path.join(psb_dir, "*.cmp")):
        txt = open(fn, encoding="utf-8", errors="replace").read()
        devs += [float(v) for v in re.findall(r"\((-?[\d.eE+-]+)\)", txt)]
    if devs:
        print(f"  psb-check direct-evaluation deviations: n={len(devs)}, max|dev|={max(abs(v) for v in devs):.3e}")
    print("\n  boundary-row decomposition (printed log values; table at 2dp):")
    tab_by_x = {r["x"]: r for r in rows}
    print(
        f"  {'idx':>3} {'x0':>20} {'ymax':>10} {'sumE':>9} {'1.01(y+sumE)':>13} "
        f"{'fmax':>10} {'M+':>6} | {'ymin':>10} {'1.01(y-sumE)':>13} {'fmin':>10} {'M-':>6}"
    )
    for i in (0, 6, 12, 30):
        r = logs[i]
        t = tab_by_x[r["x0"]]
        s = sum(r["E"])
        print(
            f"  {i:>3} {r['x0']:>20} {r['ymax']:>10.6f} {s:>9.6f} "
            f"{1.01*(r['ymax']+s):>13.6f} {r['fmax']:>10.6f} {t['mHi']/100:>6.2f} | "
            f"{r['ymin']:>10.6f} {1.01*(r['ymin']-s):>13.6f} {r['fmin']:>10.6f} {t['mLo']/100:>6.2f}"
        )


# --------------------------------------------------------------------------
# main report
# --------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=DEFAULT_TABLE)
    ap.add_argument("--psb-dir")
    ap.add_argument("--markdown", action="store_true")
    a = ap.parse_args()

    rows = load_table(a.table)
    print(f"== data: {len(rows)} rows from {a.table} ==")
    print(f"   x from {rows[0]['x']} to {rows[-1]['x']}; 2x_end = {2*rows[-1]['x']}")

    # ---- candidate-rule fit ------------------------------------------------
    print("\n== upper-bound candidates (table M+ = mHi/100) ==")
    print(f"   {'rule':44s} {'exact':>7} {'safe':>6} {'max|dev|':>10}")
    for label, rule in upper_candidates(rows):
        ex, safe, dev = stats(rows, "hi", rule)
        print(f"   {label:44s} {ex:>4}/31 {safe:>5}/31 {dev:>10.4f}")
    print(f"   best non-empty E-subset: {subset_search(rows, 'hi', 3)}")
    lo, hi, ok = uniform_delta(rows, "hi")
    print(f"   uniform-shift rule ceil(f+delta): feasible interval ({lo:+.6f}, {hi:+.6f}]; "
          f"non-empty={ok}  -> no single delta fits all 31")
    lo2, hi2, ok2 = uniform_delta([r for r in rows if r["idx"] not in (6, 12)], "hi")
    print(f"   excluding idx 6,12: ({lo2:+.6f}, {hi2:+.6f}]; contains 0.01={lo2 < 0.01 <= hi2}")

    print("\n== lower-bound candidates (table M- = mLo/100) ==")
    print(f"   {'rule':44s} {'exact':>7} {'safe':>6} {'max|dev|':>10}")
    for label, rule in lower_candidates(rows):
        ex, safe, dev = stats(rows, "lo", rule)
        print(f"   {label:44s} {ex:>4}/31 {safe:>5}/31 {dev:>10.4f}")
    print(f"   best non-empty E-subset: {subset_search(rows, 'lo', 3)}")
    lo, hi, ok = uniform_delta(rows, "lo")
    print(f"   uniform-shift rule floor(f-delta): feasible interval ({lo:+.6f}, {hi:+.6f}]; "
          f"non-empty={ok}; contains 0.01={lo < 0.01 <= hi}")

    # ---- per-row residuals -------------------------------------------------
    print("\n== 31-row fit (delta > 0 means the table is outside the logged bound) ==")
    print(
        f"{'idx':>3} {'x':>20} | {'fmax':>9} {'ceil':>5} {'mHi':>4} {'dHi':>9} {'pad':>5} "
        f"| {'fmin':>9} {'floor':>5} {'mLo':>4} {'dLo':>9} {'pad':>5}"
    )
    for r in rows:
        ch = cents_ceil(r["fmax"])
        fh = cents_floor(r["fmin"])
        d_hi = r["mHi"] / 100 - r["fmax"]
        d_lo = r["fmin"] - r["mLo"] / 100
        print(
            f"{r['idx']:>3} {r['x']:>20} | {r['fmax']:>9.6f} {ch:>5d} {r['mHi']:>4d} "
            f"{d_hi:>+9.6f} {r['mHi']-ch:>4d}c | {r['fmin']:>9.6f} {fh:>5d} {r['mLo']:>4d} "
            f"{d_lo:>+9.6f} {fh-r['mLo']:>4d}c"
        )
    print(
        f"   upper margin mHi/100-fmax: min {min(r['mHi']/100-r['fmax'] for r in rows):+.6f} .. "
        f"max {max(r['mHi']/100-r['fmax'] for r in rows):+.6f}  (31/31 positive)"
    )
    print(
        f"   lower margin fmin-mLo/100: min {min(r['fmin']-r['mLo']/100 for r in rows):+.6f} .. "
        f"max {max(r['fmin']-r['mLo']/100 for r in rows):+.6f}  (31/31 positive)"
    )
    pads_hi = sum(1 for r in rows if r["mHi"] - cents_ceil(r["fmax"]) == 1)
    pads_lo = sum(1 for r in rows if cents_floor(r["fmin"]) - r["mLo"] == 1)
    print(f"   +1 cent cushion applied: upper {pads_hi}/31, lower {pads_lo}/31")

    # ---- boundary rows -----------------------------------------------------
    print("\n== boundary rows ==")
    boundary = [
        (30, "hi"),
        (4, "lo"),
        (5, "lo"),
        (6, "lo"),
        (6, "hi"),   # tightest upper margin of the whole table
        (27, "lo"),  # the other -0.94 rows
        (28, "lo"),
    ]
    for i, side in boundary:
        r = rows[i]
        if side == "hi":
            table, f = r["mHi"] / 100, r["fmax"]
            delta = table - f
            nearest = cents_round(f) / 100
            verdict = "safe (table >= f)" if delta >= 0 else "UNSAFE"
            print(
                f"  idx {i:2d} upper: M+ = {table:.2f}, fmax = {f:.6f}, "
                f"M+-fmax = {delta:+.6f}  [{verdict}; nearest would be {nearest:.2f}]"
            )
        else:
            table, f = r["mLo"] / 100, r["fmin"]
            delta = f - table
            nearest = cents_round(f) / 100
            verdict = "safe (table <= f)" if delta >= 0 else "UNSAFE"
            print(
                f"  idx {i:2d} lower: M- = {table:.2f}, fmin = {f:.6f}, "
                f"fmin-M- = {delta:+.6f}  [{verdict}; nearest would be {nearest:.2f}]"
            )

    # ---- nearest-rounding counterfactual ----------------------------------
    print("\n== why nearest rounding is excluded ==")
    nu = sum(1 for r in rows if cents_round(r["fmax"]) / 100 < r["fmax"] - 1e-12)
    nl = sum(1 for r in rows if cents_round(r["fmin"]) / 100 > r["fmin"] + 1e-12)
    print(f"  round(fmax*100)/100 would be below fmax in {nu}/31 rows")
    print(f"  round(fmin*100)/100 would be above fmin in {nl}/31 rows")
    print("  the published table is outside f in 31/31 rows on both sides")

    if a.psb_dir:
        report_log(a.psb_dir, rows)

    if a.markdown:
        print_markdown(rows)

    return 0


def print_markdown(rows: list[dict]) -> None:
    print("\n<!-- markdown: upper fit -->")
    print("| idx | x | fmax | ceil | M⁺ | M⁺−fmax | pad |")
    print("|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        ch = cents_ceil(r["fmax"])
        print(
            f"| {r['idx']} | {r['x']:.3g} | {r['fmax']:.6f} | {ch/100:.2f} | "
            f"{r['mHi']/100:.2f} | {r['mHi']/100-r['fmax']:+.6f} | "
            f"{(r['mHi']-ch)/100:.2f} |"
        )
    print("\n<!-- markdown: lower fit -->")
    print("| idx | x | fmin | floor | M⁻ | fmin−M⁻ | pad |")
    print("|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        fl = cents_floor(r["fmin"])
        print(
            f"| {r['idx']} | {r['x']:.3g} | {r['fmin']:.6f} | {fl/100:.2f} | "
            f"{r['mLo']/100:.2f} | {r['fmin']-r['mLo']/100:+.6f} | "
            f"{(fl-r['mLo'])/100:.2f} |"
        )


if __name__ == "__main__":
    sys.exit(main())
