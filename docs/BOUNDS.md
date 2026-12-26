# Audited mathematical catalogue · 26 December 2026

The catalogue uses trace-one marginals. See the [machine catalogue](../mqv/bounds/registry.json) for exact Lean assumptions and the [declaration index](../lean/statements.json) for the auxiliary source inventory. A conditional ceiling is informational until its premises are checked. The formal scope is the Lean coordinate model. The [new evidence](../lean/updates.log) covers additional results, including the independent Pfaffian panel. Some entries explain a theorem without applying it to every input.

|ID|Statement|Domain|Evidence|Source|
|---|---|---|---|---|
| norm | Σ&#124;X&#124;² = 1 | pure vector ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| anti | Xπ = sgn(π)X | exterior coordinates or ordered tensor ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| trace | tr γₖ = 1 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| herm | γ = γ† | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| psd | 0 ≤ λ ≤ 1 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| pauli | 0 ≤ tᵢ ≤ 1, Σtᵢ = 4 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| one | 1/d ≤ p₁ ≤ 1/4. Pure lower limits for d=4,5,6 are 1/4, 1/4, 1/6 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| two | 1/C(d,2) ≤ p₂ ≤ 1/6 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I, Pauli and convexity of squared Hilbert-Schmidt norm, zero extension to d=10 |
| partial | ½ Σⱼ γ₂[ij,kj] = γ₁[i,k] | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| natural | 16p₁ = Σtᵢ² | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| entropy | S = −Σλ ln λ, S₂ = −ln p | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| wedge | W = 2 − 32p₁ + 36p₂ | pure vector ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| hole | Pₕ−P₄=C(h,2)−6+(4−h)(4−16p₁) | pure vector, d≥6, h=d−4, Pₙ=C(n,2)²p₂ ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| affR | 36p₂ ≤ 1+20p₁ | pure • d=10 • trace 1 ℝ | FORMAL_VERIFIED | I (1) |
| aff | 36p₂ ≤ 1+20p₁ | pure • d=10 • trace 1 ℝ, ℂ | FORMAL_VERIFIED | I (1), pp. 3–6 |
| eq | Slater or Yang orbit | pure • d=10 • trace 1 ℝ | FORMAL_VERIFIED | I (1) |
| eqC | Slater or Yang orbit | pure • d=10 • trace 1 ℝ, ℂ | FORMAL_VERIFIED | I pp. 3–6 |
| small | Δ=4−16p₁, 36p₂=6−2Δ | pure • d=4,5 only Δ=0; d=6 Δ≤4/3; d=7 Δ≤12/7 ℝ, ℂ | FORMAL_VERIFIED | IV § Duality / Nine Orbitals §1 |
| eight | p₂ ≤ 2p₁/3 | pure • d=8,9 • 1/8 ≤ p₁ ≤ 1/4 ℝ, ℂ | FORMAL_VERIFIED | IV Thm 1 |
| nine | 36p₂ ≤ 32p₁−2+(5+√(1152p₁−128))²/81 | pure • d=9 • 1/9 ≤ p₁ ≤ 1/8 ℝ, ℂ | FORMAL_VERIFIED | IV Thm 1 |
| pair | p₂ ≤ 89/972 | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 ℝ, ℂ | FORMAL_VERIFIED | II Thm 1 / Appendix |
| gap | Σ[(18y−1)(2y−1)]² ≤ 9720(89/972−p₂) | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 ℝ, ℂ | FORMAL_VERIFIED | II Thm 1 / Appendix |
| phase | loss + 1080 penalty ≤ 9720(89/972−p₂) | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 ℝ, ℂ | FORMAL_VERIFIED | II Thm 1 / Appendix |
| spec | spec(108γ₂) = 25¹ 9⁵ 1³⁸ 0¹ | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 • p₂=89/972 ℝ, ℂ | FORMAL_VERIFIED | II Thm 1 / Appendix |
| phases | zᵢⱼ=vᵢvⱼx*ᵢⱼ up to permutation | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 • p₂=89/972 ℝ, ℂ | FORMAL_VERIFIED | II Thm 1 / Appendix |
| cross | L* ≈ 2.562045564859208 | pure • d=10 • trace 1 • p₁ = 7/54 • two local branches, L fixed near crossing ℝ, ℂ | ANALYTICAL | III Thm 1 • external interval proof |
| global | 972p₂ < 90.69808 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | FORMAL_VERIFIED | Seven • all 210 amplitudes |
| window | 89 ≤ 972 max p₂ < 90.69808 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | FORMAL_VERIFIED | Seven • attained maximum, open upper endpoint |
| bridge | 972p₂ < 91.5475 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | FORMAL_VERIFIED | Joint • full geometric transfer of the earlier scalar bound |
| cauchy | D = S₂₂ + S₄₄ + S₂₄ | pure vector • d=10 • 4+6 cut • A=E∧E, B=O∧O, D=‖A‖²‖B‖²−&#124;⟨B,A⟩&#124;² ℝ, ℂ | FORMAL_VERIFIED | K27 • 15 + 105 + 90 squared minors |
| mismatch | (‖A₂‖‖B₄‖ − ‖A₄‖‖B₂‖)² ≤ S₂₄ ≤ D | pure vector • d=10 • 4+6 cut • A=E∧E, B=O∧O, D=‖A‖²‖B‖²−&#124;⟨B,A⟩&#124;² ℝ, ℂ | FORMAL_VERIFIED | K27 • 15 + 105 + 90 squared minors |
| jointPhase | p₂(joint) > p₂(start) ≥ p₂(single) | only the exact KPair.X 0 state • opposite phases on 0456 and 2458 • 0 < angle < π ℝ, ℂ | FORMAL_VERIFIED | KPair • special example, all angles for single cuts |
| pfProfile | p = &#124;Pf(2 F D Fᵀ)&#124; ≤ M/r^r | Dᵀ = −D • 2r rows • r ≥ 1 • rank D ≥ 2r • unit F • gradient only at p > 0 ℝ, ℂ | FORMAL_VERIFIED | V • rectangular matrices • M is the product of the r largest pair strengths |
| pfZero | max slope = M 2^r / (2r−1)^(r−1/2) | Dᵀ = −D • 2r rows • r ≥ 1 • rank D ≥ 2r • unit F • p = 0 ℝ, ℂ | FORMAL_VERIFIED | V • rectangular matrices • M is the product of the r largest pair strengths |
| pfLow | p = 0 for every F | Dᵀ = −D • 2r rows • r ≥ 1 • rank D < 2r ℝ, ℂ | FORMAL_VERIFIED | V • rectangular matrices • M is the product of the r largest pair strengths |
| pfDim | dim ≥ 2r rank D | Dᵀ = −D • 2r rows • r ≥ 1 • rank D ≥ 2r • fixed linear observation on all matrices, including non-unit inputs ℝ, ℂ | FORMAL_VERIFIED | V • rectangular matrices • M is the product of the r largest pair strengths |
| conjecture | p₂ ≤ 89/972 ? | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | CONJECTURE | I open question |
| target | 972p₂ < 91 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | FORMAL_VERIFIED | Attack91 • unrestricted |
| full_new | p₂ < 5947/60750 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/OrbitCheck/Global.lean |
| full1368 | p₂ < 11867/121500 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/OrbitCheck/Result.lean |
| full1360 | p₂ < 592/6075 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/BridgeCheck/Global.lean |
| full13595 | p₂ < 189413/1944000 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/TailCheck/Global.lean |
| full13592 | p₂ < 118373/1215000 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/SymCheck/Global.lean |
| full191 | p₂ < 191/1944 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/Coupled/Global.lean |
| full143 | p₂ < 143/1458 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/Coupled/Final.lean |
| full9575 | p₂ < 95.75/972 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/Upper96/Improved.lean |
| full96 | p₂ < 96/972 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/Upper96/Global.lean |
| full287 | p₂ < 287/2916 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/Upper96/Final.lean |
| full4 | p₂ < 4763/48600 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | I • Fermion/FourthCheck/Global4.lean |
| upperC | p₂ < 143/1458 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | ANALYTICAL | I (11) |
| var | p₂ < 1889/19440 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • Variation.Cap |
| project | p₂ < 94/972 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • Project.Cap |
| double | p₂ < 1157/12150 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • DoubleStep |
| shared | p₂ < 91885/972000 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • SharedR |
| zero | p₂ < 9184/97200 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • Sharper |
| positive | p₂ < 458/4860 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • PositiveCap |
| channel | p₂ < 91561/972000 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • SharedCap |
| fresh | p₂ < 183095/1944000 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | IV / continuation • FreshCap |
| edge | p₂ < 89/972 | pure real • d=10 • trace 1 • p₁ = 7/54 • H and odd mass o on fixed axes 6–9 (zero-based), 0<o≤.003, 0≤8/3−H≤.01o ℝ | FORMAL_VERIFIED | Edge check |
| occ | L₄ ≤ 8/3 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | ANALYTICAL | I • Cauchy on 4+6 |
| block | v²+2y² ≤ (4−L)²/4 | pure • d=10 • trace 1 • 4+6 split ℝ, ℂ | ANALYTICAL | zero.md §2, deletion and equal diagonals |
| mass | 12m² ≤ (6−L)² | pure • d=10 • trace 1 • 4+6 split ℝ, ℂ | ANALYTICAL | zero.md §1, weighted block bound at zero odd weight |
| defect | W−v²+v²/320 ≤ 31/27 | pure • d=10 • trace 1 • p₁ = 7/54 • natural 4+6 split ℝ, ℂ | ANALYTICAL | positive.md §1 |
| delete | 2W ≤ 4−16p₁ | pure d=8,9 ℝ, ℂ | ANALYTICAL | IV eq. 3 |
| polar | j+ℓ(fs+ft) ≤ 1+μ | unit J,F • .5≤Λ≤.8, .5≤μ≤.625 ℝ, ℂ | FORMAL_CONDITIONAL | Polar §1 |
| stability | &#124;fs−ρA&#124; ≤ 11√Δ, &#124;ft−ρB&#124; ≤ 8.83√Δ | unit J,F • .79≤Λ≤.8, .58≤μ≤.595, 0≤Δ≤.000016 ℝ, ℂ | FORMAL_CONDITIONAL | Stability §§1–6 |
| signed | L > .54 | unit J,F • Λ=.8, ℓ=13629/31750, Δ≤.00121, fs−ft≥.4012 ℝ, ℂ | FORMAL_CONDITIONAL | Stability • candidates §2 |
| lab9D | exclusion under geometric inputs | scalar relaxation only • see exact statement • no four-form supplied ℝ, ℂ | FORMAL_CONDITIONAL | Stability • candidates |
| lab10A | exclusion under geometric inputs | scalar relaxation only • see exact statement • no four-form supplied ℝ, ℂ | FORMAL_CONDITIONAL | Stability • candidates |
| lab10B | exclusion under geometric inputs | scalar relaxation only • see exact statement • no four-form supplied ℝ, ℂ | FORMAL_CONDITIONAL | Stability • candidates |
| lab10C | old relaxation only | scalar relaxation only • see exact statement • no four-form supplied ℝ, ℂ | FORMAL_CONDITIONAL | Stability • candidates |
| lab | compare p₂ to 89/972 | pure vectors, residual recorded ℝ, ℂ | NUMERICAL | MQV search |
| wpos | 36p₂ ≥ 32p₁−2 | pure • d≥8 ℝ, ℂ | ANALYTICAL | IV eq. 2, squared norm is nonnegative |
| gram1 | tr(γ₁²) = p₁(X) | pure state ℝ, ℂ | ANALYTICAL | MQV independent ray recomputation |
| gram2 | tr(γ₂²) = p₂(X) | pure state ℝ, ℂ | ANALYTICAL | MQV independent ray recomputation |
| axis | Wᵢ ≤ (1−Tᵢᵢ)² | pure • d=10 • delete coordinate i ℝ, ℂ | ANALYTICAL | IV Thm 1 and zero.md §2 |
