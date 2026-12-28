"""Specialize the existing theta evidence to an earlier, coarser psi estimate."""
from pathlib import Path
import hashlib


def make(repo: Path, here: Path):
    source = (repo / "lean/Conjectures/Goldbach/FixedApThetaHalfBudget.lean").read_text(encoding="utf8")
    b = source.encode()
    if hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() != "ce991c0b58df249628131e2aca1f419d300a99ec":
        raise ValueError("Expected the 123zdq theta snapshot")

    def part(start, end):
        i = source.index(start)
        return source[i:source.index(end, i)]

    code = """import Conjectures.Goldbach.FixedApThetaHalfBudget

namespace FixedApAudit.Early
open Finset Real ArithmeticFunction FR7022NextRows FR7022ProgressionTail ThetaScalar
open SmallModulusSteps FR7022OddModuli
set_option maxRecDepth 4096

"""
    code += part("private noncomputable def af (r : Row)", "set_option maxRecDepth 4096 in\ndef rateOK")
    body = part("theorem psi_of_evidence ", "  have hnψ (t : ℕ)")
    body += """  have hnψ (t : ℕ) (_ : t∈thresholds) : Chebyshev.psi (n/t:ℕ) ≤ (6:ℝ)*(n/t:ℕ) := by
    have h4 : Real.log 4 + 4 ≤ 6 := by
      rw [show (4:ℝ) = 2^2 by norm_num, Real.log_pow]
      norm_num
      linarith [Real.log_two_lt_d9]
    have hx := Nat.cast_nonneg (α := ℝ) (n/t)
    exact (Chebyshev.psi_le_const_mul_self hx).trans (mul_le_mul_of_nonneg_right h4 hx)
"""
    body += part("  have env (h u : ℕ) (hu0 : 0<u) (hh : h.Coprime r.q) :", "  have budget :")
    body += part("  have budget :\n      106/100*", "    linarith only [num,total,z]")
    body += """    have ha0 := abs_nonneg (-(∑ k∈rsupp r,cf r k*Real.log k/k)/(r.q:ℝ)-1/(r.q.totient:ℝ))
    have hm0 : 0 ≤ ∑ k ∈ rsupp r, |cf r k| := sum_nonneg (fun _ _ => abs_nonneg _)
    linarith only [num,total,z,ha0,hm0,Nat.cast_nonneg (α := ℝ) r.finiteCost,
      Nat.cast_nonneg (α := ℝ) r.tailCost]
"""
    body += part("  have upper_t (t : ℕ) (ht : t∈thresholds)", "set_option maxRecDepth 4096 in\nprivate theorem registered")
    body += """
end FixedApAudit.Early
#print axioms FixedApAudit.Early.coarse_row
"""
    code += body.replace("(10:ℝ)^16","(1700000000000000:ℝ)").replace("10^16","1700000000000000").replace("106/100","6").replace(
        "49/10000","294/10000").replace("psi_of_evidence","coarse_row")
    (here / "Coarse.lean").write_bytes(code.encode("utf8"))
