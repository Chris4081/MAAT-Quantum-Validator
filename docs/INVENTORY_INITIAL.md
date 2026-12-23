# Inventory before implementation · 23 December 2026

The catalogue uses trace-one marginals. See the [machine catalogue](../mqv/bounds/registry.json) for exact Lean assumptions and the [declaration index](../lean/statements.json) for the auxiliary source inventory. A conditional ceiling is informational until its premises are checked. The formal scope is the Lean coordinate model.

|ID|Statement|Domain|Evidence|Source|
|---|---|---|---|---|
| norm | Σ&#124;X&#124;² = 1 | pure vector ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| anti | Xπ = sgn(π)X | exterior coordinates or ordered tensor ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| trace | tr γₖ = 1 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| herm | γ = γ† | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| psd | 0 ≤ λ ≤ 1 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| pauli | 0 ≤ tᵢ ≤ 1, Σtᵢ = 4 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| one | 1/d ≤ p₁ ≤ 1/4 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| two | 1/C(d,2) ≤ p₂ ≤ 1 | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| partial | ½ Σⱼ γ₂[ij,kj] = γ₁[i,k] | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| natural | 16p₁ = Σtᵢ² | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| entropy | S = −Σλ ln λ, S₂ = −ln p | pure or mixed, trace-one marginals ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| wedge | W = 2 − 32p₁ + 36p₂ | pure vector ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| hole | Pₕ−P₄=C(h,2)−6+(4−h)(4−16p₁) | pure vector, d≥6, h=d−4, Pₙ=C(n,2)²p₂ ℝ, ℂ | ANALYTICAL | I §3 / IV eq. 2 / MQV derivation |
| affR | 36p₂ ≤ 1+20p₁ | pure • d=10 • trace 1 ℝ | FORMAL_VERIFIED | MAAT.Fermion.bound |
| aff | 36p₂ ≤ 1+20p₁ | pure • d=10 • trace 1 ℝ, ℂ | ANALYTICAL | I (1), pp. 3–6 |
| eq | Slater or Yang orbit | pure • d=10 • trace 1 ℝ | FORMAL_VERIFIED | MAAT.Fermion.real_classification |
| eqC | Slater or Yang orbit | pure • d=10 • trace 1 ℝ, ℂ | ANALYTICAL | I pp. 3–6 |
| small | Δ=4−16p₁, 36p₂=6−2Δ | pure • d=4,5 only Δ=0; d=6 Δ≤4/3; d=7 Δ≤12/7 ℝ, ℂ | ANALYTICAL | IV § Duality / Nine Orbitals §1 |
| eight | p₂ ≤ 2p₁/3 | pure • d=8,9 • 1/8 ≤ p₁ ≤ 1/4 ℝ, ℂ | ANALYTICAL | IV Thm 1 |
| nine | 36p₂ ≤ 32p₁−2+(5+√(1152p₁−128))²/81 | pure • d=9 • 1/9 ≤ p₁ ≤ 1/8 ℝ, ℂ | ANALYTICAL | IV Thm 1 |
| pair | p₂ ≤ 89/972 | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 ℝ, ℂ | FORMAL_VERIFIED | PairBox.Free.complex_max |
| gap | Σ[(18y−1)(2y−1)]² ≤ 9720(89/972−p₂) | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 ℝ, ℂ | FORMAL_VERIFIED | PairBox.Free.complex_gap |
| phase | loss + 1080 penalty ≤ 9720(89/972−p₂) | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 ℝ, ℂ | FORMAL_VERIFIED | PairBox.Free.enhanced_gap |
| spec | spec(108γ₂) = 25¹ 9⁵ 1³⁸ 0¹ | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 • p₂=89/972 ℝ, ℂ | FORMAL_VERIFIED | PairBox.Free.spectrum108 |
| phases | zᵢⱼ=vᵢvⱼx*ᵢⱼ up to permutation | pure • d=10 • trace 1 • p₁ = 7/54 • ten amplitudes on five disjoint pairs, Σy=1, 27Σdegree²=28 • p₂=89/972 ℝ, ℂ | FORMAL_VERIFIED | PairBox.Free.complex_iff |
| cross | L* ≈ 2.562045564859208 | pure • d=10 • trace 1 • p₁ = 7/54 • two local branches, L fixed near crossing ℝ, ℂ | ANALYTICAL | III Thm 1 • external interval proof |
| conjecture | p₂ ≤ 89/972 ? | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | CONJECTURE | I open question |
| target | 972p₂ < 91 ? | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | CONJECTURE | Research notes |
| full_new | p₂ < 5947/60750 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full_new |
| full1368 | p₂ < 11867/121500 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full1368 |
| full1360 | p₂ < 592/6075 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full1360 |
| full13595 | p₂ < 189413/1944000 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full13595 |
| full13592 | p₂ < 118373/1215000 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full13592 |
| full191 | p₂ < 191/1944 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full191 |
| full143 | p₂ < 143/1458 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full143 |
| full9575 | p₂ < 95.75/972 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.full9575 |
| full96 | p₂ < 96/972 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.full96 |
| full287 | p₂ < 287/2916 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.full287 |
| full4 | p₂ < 4763/48600 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.full4 |
| upperC | p₂ < 143/1458 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | ANALYTICAL | I (11) |
| var | p₂ < 1889/19440 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | Variation.Cap.scalar_cap |
| project | p₂ < 94/972 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | Project.Cap.scalar_cap |
| double | p₂ < 1157/12150 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | DoubleStep.scalar_cap |
| shared | p₂ < 91885/972000 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | SharedR.scalar_cap |
| zero | p₂ < 9184/97200 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | Sharper.scalar_cap |
| positive | p₂ < 458/4860 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | PositiveCap.scalar_cap |
| channel | p₂ < 91561/972000 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | SharedCap.scalar_cap |
| fresh | p₂ < 183095/1944000 | pure • d=10 • trace 1 • p₁ = 7/54 • ordered occupations, trace 4, squared trace 56/27 and all geometric inputs in source signature ℝ, ℂ | FORMAL_CONDITIONAL | FreshCap.scalar_cap |
| edge | p₂ < 89/972 | pure • d=10 • trace 1 • p₁ = 7/54 • 0<o≤.003, 0≤8/3−L≤.01o, natural split as in theorem ℝ | FORMAL_VERIFIED | MAAT.Fock.Cap.AB.reach_purity |
| occ | L₄ ≤ 8/3 | pure • d=10 • trace 1 • p₁ = 7/54 ℝ, ℂ | ANALYTICAL | I • Cauchy on 4+6 |
| block | v²+2y² ≤ (4−L)²/4 | pure • d=10 • trace 1 • 4+6 split ℝ, ℂ | ANALYTICAL | zero.md §1 |
| mass | 12m² ≤ (6−L)² | pure • d=10 • trace 1 • 4+6 split ℝ, ℂ | ANALYTICAL | zero.md §1 |
| defect | W−v²+v²/320 ≤ 31/27 | pure • d=10 • trace 1 • p₁ = 7/54 • natural 4+6 split ℝ, ℂ | ANALYTICAL | positive.md §1 |
| delete | 2W ≤ 4−16p₁ | pure d=8,9 ℝ, ℂ | ANALYTICAL | IV eq. 3 |
| polar | j+ℓ(fs+ft) ≤ 1+μ | unit J,F • .5≤Λ≤.8, .5≤μ≤.625 ℝ, ℂ | FORMAL_CONDITIONAL | Match9.support |
| stability | &#124;fs−ρA&#124; ≤ 11√Δ, &#124;ft−ρB&#124; ≤ 8.83√Δ | unit J,F • .79≤Λ≤.8, .58≤μ≤.595, 0≤Δ≤.000016 ℝ, ℂ | FORMAL_CONDITIONAL | Stability.stability |
| signed | L > .54 | unit J,F • Λ=.8, ℓ=13629/31750, Δ≤.00121, fs−ft≥.4012 ℝ, ℂ | FORMAL_CONDITIONAL | Strong.force |
| lab9D | exclusion under geometric inputs | pure • d=10 • trace 1 • p₁ = 7/54 • specific scalar tuple, never a state ℝ, ℂ | FORMAL_CONDITIONAL | Stability.no9D |
| lab10A | exclusion under geometric inputs | pure • d=10 • trace 1 • p₁ = 7/54 • specific scalar tuple, never a state ℝ, ℂ | FORMAL_CONDITIONAL | Signed.exclusion |
| lab10B | exclusion under geometric inputs | pure • d=10 • trace 1 • p₁ = 7/54 • specific scalar tuple, never a state ℝ, ℂ | FORMAL_CONDITIONAL | Strong.tenB |
| lab10C | old relaxation only | pure • d=10 • trace 1 • p₁ = 7/54 • specific scalar tuple, never a state ℝ, ℂ | FORMAL_CONDITIONAL | TenC.joint |
| lab | compare p₂ to 89/972 | pure vectors, residual recorded ℝ, ℂ | NUMERICAL | MQV search |
