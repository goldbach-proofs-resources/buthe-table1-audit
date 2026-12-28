"""Generate a local variant of the pinned energy proof using the new phase bound."""
import hashlib
from pathlib import Path


def energy(repo: Path) -> str:
    name = 'FiniteMajorBmorConditionalEnergy'
    original = (repo / 'lean/Conjectures/Goldbach' / (name+'.lean')).read_text(encoding='utf8')
    data = original.encode()
    digest = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if digest != '93f64a6df5db6b40d334413c6cba44b8e417216e':
        raise ValueError(f"Unexpected {name} source {digest}")
    code = """import Sharper
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.NumberTheory.ArithmeticFunction.Moebius
import Mathlib.Tactic
""" + original.removeprefix("import Mathlib\n")
    code = code[:code.index('private theorem abelTwo')] + code[code.index('private noncomputable def ph '):]
    # Only the private proposition and the final theorem use this exact antecedent.
    if code.count('8000000000 ≤ m →') != 2:
        raise ValueError('Unexpected BMOR quantifier')
    code = code.replace('8000000000 ≤ m →', '138000000000000000 ≤ m →')
    code = code[:code.index('private theorem prefixBound')] + code[code.index('private theorem piBound'):]
    start = code.index('  let T : ℕ :=', code.index('private theorem threeRanges'))
    end = code.index('private noncomputable def V', start)
    code = code[:start] + (
        "  exact FixedApAudit.Tail.sharp_three_ranges h q a n β hq hq' ha hc hn hβ\n\n"
    ) + code[end:]
    tag = 'FixedApAudit.energy'
    code = code.replace('theorem Conjectures.Goldbach.'+name+' :', 'theorem '+tag+' :')
    return code + '\n#print axioms ' + tag + '\n'
