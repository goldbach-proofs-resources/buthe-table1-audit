#!/usr/bin/env python3
"""Emit the Lean prototype (v2): 8 independent, kernel-checked block steps at 1e12,
glued by BoundOn.trans.  Data: ./gen TSV; psi anchors from theta+prime-power sums."""
import sys, os
from decimal import Decimal, getcontext, ROUND_FLOOR, ROUND_CEILING
getcontext().prec = 80
D = 10**30; A0 = 10**12
W = int(os.environ.get("HALF", "262144")); H = 2*W
PSI0_INT = 1000000040137

def logIncLo(A,h):
    q=2*A+h; return 2*D*h//q + 2*D*h**3//(3*q**3) + 2*D*h**5//(5*q**5)
def logIncHi(A,h):
    q=2*A+h; return logIncLo(A,h) + 2*D*h**7//(7*q**5*(4*A*(A+h))) + 4
def guardUp(num,den,point,up):
    return up <= point*D or (up-point*D)**2*den*den <= num*num*point*D*D
def guardLow(num,den,point,low):
    return point*D <= low or (point*D-low)**2*den*den <= num*num*point*D*D
def dlog(A):
    v=Decimal(A).ln()*Decimal(D)
    return int(v.to_integral_value(rounding=ROUND_FLOOR)), int(v.to_integral_value(rounding=ROUND_CEILING))

B=[]
for line in open(sys.argv[1]):
    k,a,b,c,pp,th=line.split(); B.append((int(k),int(a),int(b),int(c),Decimal(pp),Decimal(th)))
psi=Decimal(PSI0_INT)+Decimal("0.04")
S=[];T=[];C=[];P=[];ok=True
for (k,a,b,c,pp,th) in B:
    plo=int(psi.to_integral_value(rounding=ROUND_FLOOR))*D; phi=plo+D
    llo,lhi=dlog(a); S.append((plo,phi,llo,lhi))
    lhi2=lhi+logIncHi(a,H); ppHi=int((Decimal(D)*pp).to_integral_value(rounding=ROUND_CEILING))+10**20
    T.append((plo+c*llo, phi+c*lhi2+ppHi, llo+logIncLo(a,H), lhi2)); C.append(c); P.append(ppHi)
    ok &= guardUp(47,50,a,T[-1][1]) and guardLow(47,50,a+H,plo)
    psi += th+pp
print("guards_ok",ok,file=sys.stderr)
out=["import Conjectures.Cuts.Taska94d632967570e9e5d4aeac8",
     "open ChebyshevRangeA94d.PsiWalkFive","open scoped ArithmeticFunction.vonMangoldt","",
     "set_option maxRecDepth 1000000","set_option maxHeartbeats 0","",
     f"def HL : Nat := {H}", f"def WW : Nat := {W}", ""]
for i,(k,a,b,c,pp,th) in enumerate(B):
    out.append(f"def S{i} : St := ⟨{S[i][0]}, {S[i][1]}, {S[i][2]}, {S[i][3]}⟩")
    out.append(f"def T{i} : St := ⟨{T[i][0]}, {T[i][1]}, {T[i][2]}, {T[i][3]}⟩")
    out.append(f"def C{i} : Nat := {C[i]}")
    out.append(f"def P{i} : Nat := {P[i]}")
    out.append("")
for i,(k,a,b,c,pp,th) in enumerate(B):
    out.append(f"-- kernel check: guard arithmetic of block {i} ([{a}, {b}])")
    out.append(f"theorem step{i} : blockStep 47 50 {a} HL C{i} 0 P{i} S{i} = some T{i} := by decide")
    out.append("")
for i,(k,a,b,c,pp,th) in enumerate(B):
    out.append(f"theorem bnd{i} (hs : Encl {a} S{i})")
    out.append(f"    (hc : (C{i} : ℝ) = ∑ j ∈ Finset.range WW, (if ({a} + 1 + 2*j).Prime then (1:ℝ) else 0))")
    out.append(f"    (hp : (D:ℝ) * ∑ m ∈ Finset.Ioc {a} {b}, (if IsPrimePow m ∧ ¬ m.Prime then (Λ m : ℝ) else 0) ≤ (P{i}:ℝ)) :")
    out.append(f"    Encl {b} T{i} ∧ BoundOn 47 50 {a} {b} := by")
    out.append(f"  have h := blockStep_sound (num := 47) (den := 50) (A := {a}) (W := WW) (c := C{i}) (ppLo := 0) (ppHi := P{i}) (s := S{i}) (s' := T{i})")
    out.append(f"    (by decide) (by decide) (by decide) (by decide) (by decide) step{i} hs hc (by positivity) hp")
    out.append(f"  simpa [HL, WW, BoundOn] using h")
    out.append("")
out.append("theorem proto (hs0 : Encl 1000000000000 S0) (hs1 : Encl 1000000524288 S1) (hs2 : Encl 1000001048576 S2)")
out.append("    (hs3 : Encl 1000001572864 S3) (hs4 : Encl 1000002097152 S4) (hs5 : Encl 1000002621440 S5)")
out.append("    (hs6 : Encl 1000003145728 S6) (hs7 : Encl 1000003670016 S7)")
for i in range(8):
    out.append(f"    (hc{i} : (C{i} : ℝ) = ∑ j ∈ Finset.range WW, (if ({A0+i*H} + 1 + 2*j).Prime then (1:ℝ) else 0))")
for i in range(8):
    out.append(f"    (hp{i} : (D:ℝ) * ∑ m ∈ Finset.Ioc {A0+i*H} {A0+(i+1)*H}, (if IsPrimePow m ∧ ¬ m.Prime then (Λ m : ℝ) else 0) ≤ (P{i}:ℝ))")
out.append("    : BoundOn 47 50 1000000000000 1000004194304 := by")
for i in range(8):
    out.append(f"  have b{i} : BoundOn 47 50 {A0+i*H} {A0+(i+1)*H} := (bnd{i} hs{i} hc{i} hp{i}).2")
out.append("  exact ((b0.trans b1).trans (b2.trans b3)).trans ((b4.trans b5).trans (b6.trans b7))")
out.append("")
open(sys.argv[2],"w").write("\n".join(out)+"\n")
print("wrote",sys.argv[2],os.path.getsize(sys.argv[2]),"bytes",file=sys.stderr)
