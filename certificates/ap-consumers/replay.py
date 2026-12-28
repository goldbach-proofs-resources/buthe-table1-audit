"""Rebuild the five AP consumers against a pinned resources checkout."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import coarse
import core
from energy import energy

HERE = Path(__file__).resolve().parent
COPIES = {
    "FinitePhaseAbelTwoRanges": "cfc2e8b3872a68d057b478a37bea38f55b78e04e",
    "FixedApThetaHalfBudget": "ce991c0b58df249628131e2aca1f419d300a99ec",
}
LOCAL = ["Progression", "MirrorCutoffs", "CollarPhase", "Sharper", "Collar"]
MODULES = [f"Conjectures/Goldbach/{name}" for name in COPIES] + [
    "Coarse", *LOCAL, "EnergyStrong", "CollarCore", "Checks"
]


def pinned(path, expected):
    text = path.read_text(encoding="utf8")
    data = text.encode()
    digest = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected blob {digest} for {path}")
    return text


def checks(goals):
    # Use the catalogue text, never the statement of a proposed replacement.
    fixed = goals["FiniteFixedProgressionUnitError"]
    if not goals["FixedApBmorReduction"].endswith("→ (" + fixed + ")"):
        raise ValueError("Fixed AP conclusion differs from the registered one")
    code = f"""import EnergyStrong
import CollarCore
import Collar

open Finset ArithmeticFunction MeasureTheory

namespace ConsumerChecks

theorem fixed :
    {fixed} := by
  intro q a n hq hu ha hn hx
  exact (FixedApAudit.tighter q a n hq hu ha hn hx).trans
    (by linarith [Nat.cast_nonneg (α := ℝ) n])

#print axioms ConsumerChecks.fixed
"""
    for name, cutoff, proof in [
        ("FiniteMajorPhaseBmorThreeRanges", 138000000000000000, "FixedApAudit.Tail.sharp_three_ranges"),
        ("FiniteMajorPhaseBmorTailCutoff", 138000000000000000, "FixedApAudit.Tail.sharp_three_ranges"),
        ("FinitePhaseBmorTailCost", 269000000000000000, "FixedApAudit.Tail.sharp_tail_cost"),
        ("FiniteMajorBmorConditionalEnergy", 138000000000000000, "FixedApAudit.energy"),
        ("FiniteCollarSignedBudget", 23000000000000000, """by
  intro h
  apply FixedApAudit.collar_of_phase
  intro q a n β hq hu ha hc hn _
  apply (FixedApAudit.Tail.collar_phase h q a n β hq hu ha hc hn).trans
  exact add_le_add (by linarith [Nat.cast_nonneg (α := ℝ) n]) le_rfl"""),
    ]:
        original = goals[name]
        old = "3000000000000" if name == "FiniteMajorPhaseBmorTailCutoff" else "8000000000"
        # Bound variable groups also end in ') →'. Split at the first let instead.
        premise, sep, conclusion = original.partition("let ")
        if not sep or premise.count(old) != 1 or not re.search(old + r" ≤ [mn] →", premise):
            raise ValueError(f"Unexpected cutoff in {name}")
        later = premise.replace(old, str(cutoff), 1) + sep + conclusion
        code += f"""
theorem {name} :
    {later} :=
  {proof}

#print axioms ConsumerChecks.{name}

example :
    {original} := by
  intro h
  exact {name} (fun q a m hq hu ha hc hm => h q a m hq hu ha hc (by omega))
"""
    return code + "\nend ConsumerChecks\n"


def prepare(repo, work):
    catalog = pinned(repo / "research/gaps.json", "c0670664eca629c8646e1d4d942c5bd8e1236ee2")
    goals = {x["module"].split(".")[-1]: x["statement"] for x in json.loads(catalog)["gaps"]}
    for name, digest in COPIES.items():
        rel = Path("Conjectures/Goldbach") / (name + ".lean")
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        (work / rel).write_bytes(pinned(repo / "lean" / rel, digest).encode())
    for name in LOCAL:
        file = name + ".lean"
        (work / file).write_bytes((HERE / file).read_text(encoding="utf8").rstrip().encode() + b"\n")
    coarse.make(repo, work)
    core.make(repo, work)
    (work / "EnergyStrong.lean").write_bytes(energy(repo).encode())
    (work / "Checks.lean").write_bytes(checks(goals).encode())
    return {m: hashlib.sha256((work / (m + ".lean")).read_bytes()).hexdigest() for m in MODULES}


def check_report(source, report):
    if "sorryAx" in report or "error:" in report:
        raise RuntimeError(report[-2000:])
    for name in re.findall(r"^#print axioms (\S+)", source, re.M):
        line = f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
        if line not in report:
            raise RuntimeError(f"Missing expected axiom report for {name}")
        print(line)


def compile_all(work, lean):
    version = subprocess.check_output([lean, "--version"], text=True)
    if "version 4.36.0" not in version:
        raise ValueError(version)
    env = dict(os.environ)
    env["LEAN_PATH"] = os.pathsep.join(filter(None, [str(work), env.get("LEAN_PATH")]))
    for name in MODULES:
        print(f"Building {name}", flush=True)
        res = subprocess.run([lean, "-j2", "-o", name + ".olean", name + ".lean"],
                             cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = res.stdout.decode("utf8", errors="replace")
        if res.returncode:
            raise RuntimeError(log)
        check_report((work / (name + ".lean")).read_text(encoding="utf8"), log)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--lean", default="lean")
    p.add_argument("--sources-only", action="store_true", help="compare generated sources without Lean")
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        actual = prepare(args.repo.resolve(), work)
        if actual != json.loads((HERE / "sources.json").read_text(encoding="utf8")):
            raise ValueError("Source manifest differs. Inspect the generated Lean before updating it.")
        print(f"Matched all {len(actual)} Lean source hashes.")
        if not args.sources_only:
            compile_all(work, args.lean)


if __name__ == "__main__":
    main()
