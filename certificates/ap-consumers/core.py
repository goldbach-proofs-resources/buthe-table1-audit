"""Factor the frozen proof by replacing the BMOR input with its exact phase consequence."""
import hashlib
import json
from pathlib import Path

name = "Conjectures.Goldbach.FiniteCollarSignedBudget"


def make(repo: Path, here: Path):
    gaps = json.loads((repo / "research/gaps.json").read_text(encoding="utf8"))["gaps"]
    gap, = [g for g in gaps if g["module"] == name]
    statement = gap["statement"]
    raw = (repo / "lean/Conjectures/Goldbach/FiniteCollarSignedBudget.lean").read_text(encoding="utf8")
    data = raw.encode("utf8")
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != "406a43f6225eec962bd98ed77cf546a0d0a01102":
        raise ValueError("Expected runfengtsui's snapshot")
    target = "theorem " + name + " :\n    " + statement + " := by"
    target = target.replace("k%q=a%q", "k % q=a % q")
    if raw.count(target) != 1:
        raise ValueError("Expected the frozen type at the end of the input")
    premise, rest = statement.split("let arcs :=", 1)
    phase = """def Phase : Prop :=
  ∀ (q a n : ℕ) (β : ℝ), 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q →
    4000000000000000000 ≤ n → |β| ≤ 140/(n:ℝ) →
    ‖∑ k ∈ Icc 1 n, (((if k % q=a then vonMangoldt k else 0) -
      1/(Nat.totient q:ℝ):ℝ):ℂ)*E ((k:ℝ)*β)‖ ≤
      (n:ℝ)*(2/(10^9:ℝ)+1/(840*42)) +
        Real.pi* |β| *(5/6)*(n:ℝ)^2/(840*34)

"""
    suffix = "private noncomputable def V (n : ℕ)"
    result = (raw[:raw.index("private def BMOR")] + phase +
              raw[raw.index("private theorem logN "):raw.index("private theorem log40 ")] +
              raw[raw.index("private theorem piBound "):raw.index("private theorem logM1 ")] +
              raw[raw.index(suffix):])
    result = result.replace("private noncomputable def E ", "noncomputable def E ", 1)
    result = result.replace(target, "theorem FixedApAudit.collar_of_phase :\n    Phase →\nlet arcs :=" + rest + " := by")
    result = result.replace("threeRanges h ", "h ").replace("BMOR", "Phase")
    result += "\n#print axioms FixedApAudit.collar_of_phase\n"
    (here / "CollarCore.lean").write_bytes(result.encode("utf8"))
    return statement
