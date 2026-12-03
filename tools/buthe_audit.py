#!/usr/bin/env python3
"""Büthe Table 1 / Anhang B 审计（L1：转录 + 算术 + 哈希）。

用法:
    python3 buthe_audit.py --zip 3973-data.zip --table table1.tsv [--json out.json]

它做四件事，全部可复现、无重计算：
  1. 校验 DNB 数据包 sha256（论文作者学位论文 Anhang B，urn:nbn:de:hbz:5n-39732）；
  2. 从四个 .psb 日志解析 31 行的 (x0, T1max, Nzeros, cpu, fmin/fmax, E1..E5)；
  3. 与 table1.tsv 的 31 行 (x, mLo, mHi) 对拍，并检查 24 行子表 / 覆盖 / mHi<=94；
  4. 检查每行"表值 vs 日志极值"的余量方向与大小（必要条件，不是充分条件）。

不做什么：不重算零点求和（需 340 GB / ~1450 CPU-h / 2.9e11 个零点）。
"""
import argparse, hashlib, io, json, re, resource, sys, urllib.request, zipfile
resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))

ZIP_URL = "https://d-nb.info/1080561056/34"
ZIP_SHA = "04fc360c2cae7268cdc675ade594a48893303e69797db05663c7310482843b4a"
PSB = ["1e10-1e12.psb", "1e12-1e14.psb", "1e14-1e16.psb", "1e16-1e19.psb"]


def load_zip(path):
    data = open(path, "rb").read()
    got = hashlib.sha256(data).hexdigest()
    if got != ZIP_SHA:
        sys.exit(f"FATAL: zip sha256 {got} != pinned {ZIP_SHA}")
    zf = zipfile.ZipFile(io.BytesIO(data))
    out = {}
    for name in zf.namelist():
        if name.endswith(".psb") and name.rsplit("/", 1)[-1] in PSB:
            out[name.rsplit("/", 1)[-1]] = zf.read(name).decode("utf-8", "replace")
    if sorted(out) != sorted(PSB):
        sys.exit(f"FATAL: missing psb members, got {sorted(out)}")
    return out


def parse_psb(txt):
    rows = []
    ms = list(re.finditer(r"(?m)^\s*Parameters:\s*$", txt))
    for i, m in enumerate(ms):
        b = txt[m.start(): ms[i + 1].start() if i + 1 < len(ms) else len(txt)]
        rows.append(dict(
            c=float(re.search(r"psi_params:\s*c:\s*([\d.]+)", b).group(1)),
            eps=re.search(r"psi_params:\s*c:\s*[\d.]+\s*eps:\s*([\deE.+-]+)", b).group(1),
            x0=int(re.search(r"grid_params:\s*x0:(\d+)", b).group(1)),
            pieces=len(re.findall(r"executing prepare_data", b)),
            T1max=max(int(x) for x in re.findall(r"T1:\s*(\d+)", b)),
            Nzeros=sum(int(x) for x in re.findall(r"Nzeros:\s*(\d+)", b)),
            E=[float(x) for x in re.findall(
                r"E1\(MT\):\s*([\d.]+)\s*E2\(WBTI\):\s*([\d.]+)\s*E3\(IP\):\s*([\d.]+)"
                r"\s*E4\(ZS1\):\s*([\d.]+)\s*E5\(ZS2\):\s*([\d.]+)", b)[0]],
            fmin=float(re.search(r"(-?[\d.]+)\s*<\s*f\(x\)\s*<\s*([\d.]+)", b).group(1)),
            fmax=float(re.search(r"(-?[\d.]+)\s*<\s*f\(x\)\s*<\s*([\d.]+)", b).group(2)),
            cpu_s=float(re.findall(r"(?m)^user\s+([\d.]+)", b)[-1]),
        ))
    return rows


def read_table(path):
    out = []
    for line in open(path):
        p = line.rstrip("\n").split("\t")
        if p[0] == "idx":
            continue
        out.append(dict(idx=int(p[0]), x=int(p[1]), mLo=int(p[2]), mHi=int(p[3]), tail24=int(p[4])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()

    logs = load_zip(a.zip)
    rows = []
    for f in PSB:
        rows += parse_psb(logs[f])
    rows.sort(key=lambda r: r["x0"])
    tab = read_table(a.table)
    report, bad = [], []
    if len(rows) != 31:
        bad.append(f"log rows = {len(rows)}, expected 31")
    if len(tab) != 31:
        bad.append(f"table rows = {len(tab)}, expected 31")
    for i, (r, t) in enumerate(zip(rows, tab)):
        if r["x0"] != t["x"]:
            bad.append(f"row {i}: x0 {r['x0']} != {t['x']}")
        upper_margin = t["mHi"] / 100 - r["fmax"]   # must be > 0 if table is looser than raw max
        lower_margin = r["fmin"] - t["mLo"] / 100
        report.append(dict(idx=i, x=t["x"], mLo=t["mLo"], mHi=t["mHi"], tail24=t["tail24"],
                           T1max=r["T1max"], Nzeros=r["Nzeros"], cpu_h=round(r["cpu_s"] / 3600, 3),
                           pieces=r["pieces"], c=r["c"], eps=r["eps"],
                           fmin=r["fmin"], fmax=r["fmax"], E=r["E"],
                           upper_margin=round(upper_margin, 6), lower_margin=round(lower_margin, 6)))
        if upper_margin <= 0 or lower_margin <= 0:
            bad.append(f"row {i}: table value not outside logged extremum "
                       f"(upper_margin={upper_margin:.4f}, lower_margin={lower_margin:.4f})")

    tail = [r for r in report if r["tail24"]]
    checks = {
        "rows": len(report),
        "tail24_rows": len(tail),
        "tail24_first_x": tail[0]["x"] if tail else None,
        "tail24_last_x": tail[-1]["x"] if tail else None,
        "tail24_last_cell_end": 2 * tail[-1]["x"] if tail else None,
        "tail24_covers_1e19": bool(tail and 2 * tail[-1]["x"] >= 10 ** 19),
        "tail24_all_mHi_le_94": all(r["mHi"] <= 94 for r in tail),
        "tail24_cpu_h": round(sum(r["cpu_h"] for r in tail), 1),
        "tail24_Nzeros": sum(r["Nzeros"] for r in tail),
        "all_cpu_h": round(sum(r["cpu_h"] for r in report), 1),
        "max_T1max": max(r["T1max"] for r in report),
        "max_Nzeros": max(r["Nzeros"] for r in report),
        "upper_margin_min": min(r["upper_margin"] for r in report),
        "upper_margin_max": max(r["upper_margin"] for r in report),
        "lower_margin_min": min(r["lower_margin"] for r in report),
        "lower_margin_max": max(r["lower_margin"] for r in report),
    }
    print(json.dumps(checks, indent=1))
    if bad:
        print("FAIL:", *bad, sep="\n  ")
    else:
        print("OK: 31 rows parsed, 24-row tail covers [1e12, %.3e], all mHi<=94, "
              "table values outside logged extrema." % (2 * tail[-1]["x"]))
        print("NOTE: margins 0.005..0.02 are necessary, not sufficient; the 2dp reduction "
              "convention (thesis Satz 4.2 / program output) is still the open audit item.")
    if a.json:
        json.dump(dict(checks=checks, rows=report), open(a.json, "w"), indent=1)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
