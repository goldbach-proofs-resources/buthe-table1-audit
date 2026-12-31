#!/usr/bin/env python3
"""Independently count zeta zeros at Büthe's cutoffs and in the DNB log bands."""

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from fractions import Fraction
from functools import cache
from pathlib import Path

import flint

ROOT = Path(__file__).resolve().parents[2]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(ball):
    value = ball.unique_fmpz()
    require(ball.is_exact() and value is not None, f"not an exact integer: {ball}")
    return int(value)


@cache
def count(t):
    """N(t) counts zeros with multiplicity in 0 < Im(s) <= t."""
    require(type(t) is int and t >= 0, f"invalid height {t!r}")
    return integer(flint.arb(t).zeta_nzeros())


def read_pinned(path, digest):
    # Compare the repository's canonical LF bytes even on CRLF checkouts.
    text = (ROOT / path).read_text(encoding="utf-8")
    require(hashlib.sha256(text.encode()).hexdigest() == digest, f"{path}: SHA-256 mismatch")
    return text


def load_rows():
    index = json.loads((ROOT / "receipts/index.json").read_text(encoding="utf-8"))
    table = read_pinned("table1.tsv", index["table"]["sha256"])
    rows = list(csv.DictReader(io.StringIO(table), delimiter="\t"))
    require(len(rows) == len(index["items"]) == 31, "expected 31 rows and receipts")
    logs = {}
    for i, (row, item) in enumerate(zip(rows, index["items"])):
        path = f"receipts/row_{i:02d}.json"
        require(item["receipt"] == path, f"row {i}: receipt path mismatch")
        receipt = json.loads(read_pinned(path, item["sha256"]))
        require(int(row["idx"]) == i, f"row {i}: table index mismatch")
        for record in (receipt, item):
            run = record["run"]
            actual = (record["idx"], record["x"], run["T1_max"], run["Nzeros"], run["pieces"])
            expected = tuple(int(row[k]) for k in ("idx", "x", "T1max", "Nzeros", "pieces"))
            require(actual == expected, f"row {i}: inconsistent count metadata")
        log = receipt["sources"]["log"]
        row["log_file"] = log["file"]
        require(logs.setdefault(log["file"], log) == log, f"row {i}: inconsistent source")
    return rows, logs


def load_blocks(path, logs):
    """Read either the outer DNB download or its pinned 3973-data.zip member."""
    source = next(iter(logs.values()))
    member = source["member"]
    with zipfile.ZipFile(path) as outer:
        if member in outer.namelist():
            require(outer.getinfo(member).file_size <= 1 << 20, "oversized DNB member")
            raw = outer.read(member)
        else:
            require(path.stat().st_size <= 1 << 20, "oversized inner archive")
            raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(all(log["member"] == member and digest == log["member_sha256"]
                for log in logs.values()), "3973-data.zip: SHA-256 mismatch")
    blocks = []
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        for name, log in logs.items():
            data = archive.read(name)
            require(hashlib.sha256(data).hexdigest() == log["file_sha256"],
                    f"{name}: SHA-256 mismatch")
            for block in re.split(r"(?m)^\s*Parameters:\s*$", data.decode())[1:]:
                blocks.append((name, block))
    return blocks


def one(pattern, text, label):
    hits = re.findall(pattern, text)
    require(len(hits) == 1, f"{label}: expected exactly one match for {pattern}")
    return hits[0]


def check_block(row, block):
    label = f"row {row['idx']}"
    x = int(row["x"])
    require(int(one(r"grid_params:\s*x0:(\d+)(?=\s)", block, label)) == x, f"{label}: wrong x")
    lo, hi = one(r"for x in \[([\d.]+), ([\d.]+)\]", block, label)
    require(Fraction(lo) <= x and 2 * x <= Fraction(hi), f"{label}: incomplete x interval")
    lower, upper = one(r"(-?[\d.]+)\s*<\s*f\(x\)\s*<\s*([\d.]+)", block, label)
    require((Fraction(lower), Fraction(upper)) == (Fraction(row["fmin"]), Fraction(row["fmax"])),
            f"{label}: wrong logged extrema")
    require(Fraction(int(row["mLo"]), 100) < Fraction(lower) < Fraction(upper)
            < Fraction(int(row["mHi"]), 100), f"{label}: nonpositive rounding margin")

    # An interpolation round can include multiple prepare_data calls for one band.
    *rounds, suffix = block.split("executing trigs_interpol...")
    require("executing prepare_data..." not in suffix, f"{label}: unfinished round")
    previous = total = pieces = 0
    for i, section in enumerate(rounds, 1):
        where = f"{label} round {i}"
        chunks = section.split("executing prepare_data...")[1:]
        require(chunks, f"{where}: no pieces")
        bands = set()
        observed = 0
        for chunk in chunks:
            a, b = one(r"T0:\s*(\d+)\s+T1:\s*(\d+)(?=\s)", chunk, where)
            bands.add((int(a), int(b)))
            n = int(one(r"(?m)^Nzeros:\s*(\d+)\s*$", chunk, where))
            require(n > 0, f"{where}: empty piece")
            observed += n
        require(len(bands) == 1, f"{where}: mixed height bands")
        a, b = bands.pop()
        require(a == previous and a < b <= int(row["T1max"]), f"{where}: bad band ({a}, {b}]")
        expected = count(b) - count(a)
        require(observed == expected, f"{where}: logged {observed}, counted {expected}")
        previous = b
        pieces += len(chunks)
        total += observed
    require((previous, pieces, total) == tuple(int(row[k]) for k in ("T1max", "pieces", "Nzeros")),
            f"{label}: incomplete log or wrong totals")
    return len(rounds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="DNB download or 3973-data.zip for per-band checks")
    args = parser.parse_args()
    flint.ctx.threads = 1
    flint.ctx.prec = 80
    rows, logs = load_rows()
    blocks = load_blocks(args.zip, logs) if args.zip else None
    if blocks is not None:
        require(len(blocks) == len(rows), "wrong number of log blocks")
    rounds = 0
    for i, row in enumerate(rows):
        t = int(row["T1max"])
        n = count(t)
        require(n == int(row["Nzeros"]), f"row {i}: logged {row['Nzeros']}, counted {n}")
        if blocks is not None:
            name, block = blocks[i]
            require(name == row["log_file"], f"row {i}: wrong log file")
            rounds += check_block(row, block)
    print(f"python-flint {flint.__version__}, FLINT {flint.__FLINT_VERSION__}")
    print(f"Verified {len(rows)} row totals, {count.cache_info().currsize} distinct heights.")
    if blocks is not None:
        print(f"Verified {rounds} band totals across {sum(int(r['pieces']) for r in rows)} pieces"
              " and all logged x intervals and extrema.")
    else:
        print("DNB log checks skipped. Supply --zip for per-band verification.")
    print("No zero sums or bounds on psi were recomputed.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, zipfile.BadZipFile) as exc:
        raise SystemExit(f"FAIL: {exc}")
