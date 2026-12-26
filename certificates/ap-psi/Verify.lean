import ApPsiEndpoints

-- Frozen FixedApBmorPsi statement in research/gaps.json at 2ba35ceef.
example : ApPsiEndpoints.Target = (∀ (q a n : ℕ), 3 ≤ q → q ≤ 105 → a < q → Nat.Coprime a q → 8000000000 ≤ n → |(∑ k ∈ (Finset.range (n+1)).filter (fun k => k % q = a % q), ArithmeticFunction.vonMangoldt k) - (n:ℝ)/Nat.totient q| ≤ (n:ℝ)/(840 * Real.log (n:ℝ))) := rfl

#print axioms ApPsiEndpoints.target_iff
#print axioms ApPsiEndpoints.first_band
#print axioms ApPsiEndpoints.target_of_windows_and_tail
