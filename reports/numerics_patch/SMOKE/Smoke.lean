/-
  Numerics.Smoke: the build/import link for the trusted explicit-numerics bundle.
  This file is base code (lean/Numerics), not a task file: nothing here is judged.
-/

namespace Numerics

/-- A tiny definition: importing `Numerics.Smoke` builds if this file builds. -/
def smoke : Nat := 1

example : smoke = 1 := rfl

end Numerics
