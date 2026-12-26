"""Rebuild the scanner, check every sample class, and replay the full CSV."""

import csv
import math
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
BLOCK, SCALE = 200_000, 1 << 25
MODULI = range(3, 106)
UNITS = {q: [a for a in range(q) if math.gcd(a, q) == 1] for q in MODULI}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def series(m):
    grid, unit = 1 << 16, 1 << 30
    z = (m - grid) * unit // (m + grid)
    power, total = z, 0
    for odd in range(1, 24, 2):
        total += power // odd
        power = (power * z // unit) * z // unit
    return 2 * total


def check_sample(output):
    # Full sieve and direct arithmetic progressions, independent of histogram buckets.
    weights = [0] * (BLOCK + 1)
    composite = bytearray(BLOCK + 1)
    log_two = series(1 << 17)
    for p in range(2, BLOCK + 1):
        if composite[p]:
            continue
        for k in range(p * p, BLOCK + 1, p):
            composite[k] = 1
        e = p.bit_length() - 1
        ticks = (e * log_two + series((p << 16) >> e)) // 32
        require(0 <= SCALE * math.log(p) - ticks < 768, f"log enclosure failed at {p}")
        k = p
        while k <= BLOCK:
            weights[k] = ticks
            k *= p
    expected = ["q,a,ticks"]
    for q in MODULI:
        for a in UNITS[q]:
            expected.append(f"{q},{a},{sum(weights[a::q])}")
    require(len(expected) == 3373, "unexpected class count")
    require(output.splitlines() == expected, "sample differs from direct sieve")


def check_scan(output, log):
    require(output == (HERE / "margins.csv").read_text(encoding="ascii"), "CSV changed")
    require(log.splitlines()[-2:] == [
        "n=10000000000 primes=455052511",
        "windows=10000 prime_powers_exp_ge_2=10084 sides=67440000 result=PASS",
    ], "incomplete scan")
    rows = csv.reader(output.splitlines())
    require(next(rows) == "q,phi,side,margin_ticks,l,u,a,lhs_ticks,rhs_ticks".split(","),
            "bad CSV header")
    remaining = {(q, side) for q in MODULI for side in ("lower", "upper")}
    minima = {"lower": [], "upper": []}
    for q, phi, side, margin, left, right, a, lhs, rhs in rows:
        q, phi, margin, left, right, a, lhs, rhs = map(
            int, (q, phi, margin, left, right, a, lhs, rhs))
        key = (q, side)
        require(key in remaining, f"unexpected or repeated {key}")
        remaining.remove(key)
        require(phi == len(UNITS[q]) and a in UNITS[q], f"invalid class for {key}")
        require(8_000_000_000 <= left < right <= 10**10 and
                left % BLOCK == 0 and right - left == BLOCK, f"invalid window for {key}")
        require(margin == lhs - rhs >= 0, f"invalid margin for {key}")
        if side == "lower":
            require(rhs == (right * SCALE + phi - 1) // phi, f"bad lower rounding for {key}")
        else:
            require(lhs == left * SCALE // phi + left * SCALE // 20160,
                    f"bad upper rounding for {key}")
        minima[side].append((margin, q, a, left))
    require(not remaining, f"missing extrema {remaining}")
    require(min(minima["lower"]) == (8913481694009, 6, 1, 8157600000), "lower minimum changed")
    require(min(minima["upper"]) == (7140169843861, 3, 2, 8367800000), "upper minimum changed")


def main():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "ap_window.exe"
        subprocess.run(["g++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-pedantic",
                        HERE / "ap_window.cpp", "-o", exe], check=True)
        check_sample(subprocess.check_output([exe, "--sample"], text=True))
        print("Matched 3372 reduced classes at 200000.", flush=True)
        run = subprocess.run([exe], capture_output=True, text=True, check=True)
        # Windows may briefly lock a just-exited executable.
        for attempt in range(7):
            try:
                exe.unlink()
                break
            except PermissionError:
                if attempt == 6:
                    raise
                time.sleep(0.1 * 2**attempt)
        check_scan(run.stdout, run.stderr)
        print(run.stderr, end="")
        print("Matched 206 extrema including both minima.")


if __name__ == "__main__":
    main()
