# Scientific audit · MQV 1.1.0

**Review date 23 December 2026.** This is an internal, AI-assisted implementation and source audit. No external peer review is implied. The audit asks which conclusions follow from the information the user actually supplied.

## Sources and evidence

Before coding, a snapshot of the relevant research files at revision `f3c681c0a8154805ce28642311699495379a6666` and a separate copy of the latest stability research were retained outside the distribution. [Initial catalogue](INVENTORY_INITIAL.md) records the first 62 entries, including the original provisional description of the four-axis cut. **Use the [corrected catalogue](BOUNDS.md) and [JSON registry](../mqv/bounds/registry.json) for decisions.** The current 76 entries contain diagnostics, sharp results, historical ceilings, conditional implications and research markers. Several entries use the same theorem.

| Material | Audited scope | Evidence boundary |
|---|---|---|
| [I](../frontend/papers/01_Affine_Purity.pdf), v1.2 | affine inequality, orbit equality, sign example, scalar ceilings | MAAT.Fermion.bound and real_classification concern real Four. The complex classification and global bound are covered by the [update log](../lean/updates.log). |
| [II](../frontend/papers/02_Pair_Maximum.pdf) | paired feasible set, loss, phase, equality and spectrum | Lean proofs in the ten-amplitude PairBox.Free coordinate model. The link to the 210-dimensional coordinate convention also has a separate exact polynomial check. |
| [III](../frontend/papers/03_Local_Crossing.pdf) | L near 2.562045564859208 with additional constraint | Analytical result with external interval calculations. Recorded for context. MQV does not replay the branch continuation or Hessian computation. |
| [IV](../frontend/papers/04_Nine_and_Ten.pdf) | eight- and nine-orbital envelope, double projection | ParticleHole.maximum gives the complex boundary. DoubleStep.scalar_cap requires additional geometric inputs. |
| [V](../frontend/papers/05_Pfaffian_Profiles.pdf) | rectangular Pfaffian profile, zero level, rank and angle | [Matrix guide](PFAFFIAN.md) distinguishes the formal results and numerical evaluations. |
| [Public continuation](https://github.com/Chris4081/MAAT-SO10-Lean/tree/f3c681c0a8154805ce28642311699495379a6666/research/purity) | deletion, block and support estimates, conditional ceilings | Full model, scalar implications and numerical exploration have distinct statuses. |
| Later working notes | variation and projection rounds, polar support, 9D and 10A–C | Local paths with null commit have no public commit attached. The catalogue carries signatures and hashes. Rebuilding these entries requires their original sources. |

[Source index](../lean/statements.json) has 357 file hashes and 2,333 extracted declaration entries. It is an auxiliary search index. A parser can truncate declarations containing local assignments or conflate short names in different namespaces. Read the actual module for definitions. The formal catalogue names were matched to their modules. [Core log](../lean/core.log) records the printed types and axiom dependencies of 19 declarations. They used only propext, Classical.choice and Quot.sound. All 397 source/configuration files of the two library trees and the root project were compared to the archived revision before the repeat query against an existing build. This checks source correspondence and reloads declarations. It does not authenticate compiled artifacts. The clean-build route is separate. [Conditional log](../lean/conditional.log) transcribes 15 earlier axiom reports, without claiming a new build of their geometry.

### Two distinct classifications

FORMAL_VERIFIED means the quoted statement includes the transfer required **within its declared model**. FORMAL_CONDITIONAL requires extra input inequalities or block data. ANALYTICAL covers a written argument or derivation without a full model proof. LITERATURE is reserved for independently checked published results. None was promoted on that basis in v1. NUMERICAL denotes experiments. CONJECTURE denotes an unresolved claim.

PASS and FAIL are evaluations under the supplied assumptions. INCONCLUSIVE includes tolerance and interval overlap. NOT APPLICABLE denotes missing prerequisites. RESEARCH marks information that cannot exclude the input. The code prevents CONJECTURE, NUMERICAL and FORMAL_CONDITIONAL from causing FAIL. A formal label on a result row refers to its source. No claim is made that Python, floating-point linear algebra, the web interface or a particular user's input were verified by Lean.

## Mathematical crosswalk

### Marginals and normalization

For an increasing blade I of degree four and a split into disjoint increasing A,B with |A|=k, set F[A,B]=sgn(A,B)X[I]. Each component occurs exactly C(4,k) times in the squared Frobenius norm. Hence γ₁ = F₁F₁†/4 = T/4 and γ₂ = F₂F₂†/6 = QQ†/6 on increasing pairs. The dagger is essential over the complex numbers. Embedding the exterior pairs into ordered pairs costs one factor 1/√2 per side. The independent tensor test uses every permutation, divides by √24 and contracts ordinary tensor axes. It checks every matrix entry, including imaginary parts.

For normalized pure vectors W=‖X∧X‖² satisfies

```text
36p₂ = W + 32p₁ − 2
P_h = P_4 + C(h,2) − 6 + (4−h)(4−16p₁)
```

Here h=d−4 and P_n=C(n,2)² tr(γ₂,n²). The implementation builds the conjugate Hodge complement and checks both unnormalized one-body matrices sum to I. The two-hole observable is undefined for h<2. The nonnegative W gives an independent lower bound. On the exact slice 972p₂=58+27W.

A positive trace-one matrix on m dimensions has purity at least 1/m. The fermionic occupation bound gives p₁≤1/4. The trace-one p₂≤1/6 test for mixtures follows by embedding each pure component into ten orbitals, applying I and Pauli there and using convexity of the squared Hilbert–Schmidt norm. MQV makes no automatic extension of the joint affine test to mixtures. A pure or mixed **parent** is distinct from a generally mixed reduced matrix.

### Exact dimension domains

| d | Pure p₁ interval | Boundary or equality |
|---|---|---|
| 4, 5 | {1/4} | p₂=1/6 |
| 6, 7 | [1/d,1/4] | 36p₂=32p₁−2, since the eighth exterior power vanishes |
| 8 | [1/8,1/4] | max p₂ = 2p₁/3 |
| 9 | [1/9,1/8] | max 36p₂ = 32p₁−2 + (5+√(1152p₁−128))²/81 |
| 9 | [1/8,1/4] | max p₂ = 2p₁/3 |
| 10 | [1/10,1/4] | 36p₂≤1+20p₁, equality precisely on the Slater and Yang orbits |

IV gives explicit witnesses for the straight and curved pieces. Tests build the two disjoint determinants and the cyclic ten-term family, including (1/9,151/2916). At fixed 7/54 the d=8,9 ceiling is 84/972. At d=10 the affine ceiling is 97/972. An interior equality in the affine scalar relation contradicts the equality classification. At the endpoints an equality flag only checks the matching values. MQV does not reconstruct a unitary orbital transformation from two scalars.

### Pairs and phase

Write y_ij=|z_ij|² and d_i=Σ_j y_ij. The paired constraints are Σy=1 and 27Σd_i²=28. They give p₁=Σd_i²/8=7/54. Three products of opposite edges arise on each four-vertex subgraph. Their squared sum contributes four times its modulus squared to W. Each pair of products a,b contributes 2(|a||b|−Re(a conjugate(b))) to Π.

```text
Σ [(18y−1)(2y−1)]² + 1080 Π ≤ 9720 (89/972−p₂).
```

The unenhanced loss is rechecked exactly on the binary ray. The enhanced loss uses floating-point moduli. True equality can therefore produce an inconclusive phase row. At exact equality the code also reconstructs unit vertex phases from the triangle 01, 02, 12 and compares every edge and the sorted weights. It checks the sorted eigenvalues of 108γ₂ against one 25, five 9s, 38 ones and one zero. The first simple sign comparison has equal γ₁ but a purity separation of 2/81. This is an explicit projection-loss example. No MAAT score enters a decision.

[check.py](../mqv/certificates/check.py) replays 120 permutations, 28 positive rational weights and 1,690 admissible monomials with zero residual. The count of admissible monomials differs conceptually from the count of nonzero coefficients after collection. [fock.py](../mqv/certificates/fock.py) checks all complex polynomial coefficients embedding the paired family into 210 blades. These are independent integer computations alongside the Lean statements.

### The ten-orbital gap

At p₁ = 7/54, Seven.unrestrictedTight supplies the strict test 972p₂ < 90.69808 in all 210 complex amplitudes. Seven.tensorMaximumTight locates the attained maximum in [89, 90.69808) on the same scale. The lower endpoint concerns the maximum. It is not a lower bound on each state. The earlier threshold 91 now has its own unconditional proof. CPair.unrestricted915475 likewise covers the older threshold 91.5475. A different, conditional proof may still be useful as an intermediate calculation.

The real input ceiling 118373/1215000 and the analytical complex ceiling 143/1458 are strict. Historical ceilings are retained for traceability. The registry omits no hypotheses from the primary Lean types by design. Its prose fields are abbreviated and the displayed statement and definitions control. In particular **FreshCap.scalar_cap** concludes W<1.2425 and p₂<183095/1944000 = 91.5475/972 given ordered occupations, trace four, squared trace 56/27, High, Low, common, Top3, Delete3 and PositiveCap.Joint inputs as spelled out in the source. These conditions do not follow from a pair of numbers supplied in the UI. The result remains blue. This also applies to the earlier scalar reductions.

**Correction from the inventory.** In MAAT.Fock.Cap.AB.reach_purity, Cut.H uses fixed zero-based axes 6–9, and O is the combined mass with one or three hits there. A natural eigenspace is not part of this theorem's type. MQV now computes these exact fixed-coordinate quantities for the real ray. Only if 0<o≤.003 and 0≤8/3−H≤.01o can that theorem exclude equality or excess. This check is separate from diagonalizing T.

For the diagnostic natural 4+6 cut, L is the top-four occupation sum. At p₁=7/54, Cauchy gives L²/4+(4−L)²/6≤56/27, hence L≤8/3. The 4,3,2 inner-index components of X² have norms m,v,y. Deleting any one axis i gives Wᵢ≤(1−Tᵢᵢ)² by the nine-dimensional envelope after rescaling. Equalizing the diagonal on a four-space and summing yields v²+2y²≤(4−L)²/4. The joint leading-block estimate gives 12m²≤(6−L)². See the project notes zero.md and positive.md. An exactly degenerate eigenspace leaves the selected cut basis-dependent. The code reports one choice. The further estimate W−319v²/320≤31/27 remains a research diagnostic.

For a nonzero degree-three component the code uses its conjugate Hodge dual as unit J, with the normalized degree-one state block F. It evaluates j=‖J∧F‖² and the two paired singular strengths of the skew complementary triple product. In zero-based indices its signs are (−1)^ΣI. The product is bilinear, with transpose on F. The SVD and norm use Hermitian inner products. Let Λ be the sum of the two largest squared singular values of J and μ²=Λ(1−Λ)+ℓ². Default ℓ=13629/31750, configurable with the state payload. The polar residual is Δ=1+μ−j−ℓ(fs+ft). The stability window .79≤Λ≤.8, .58≤μ≤.595, 0≤Δ≤.000016 enables the two-center diagnostic. For K in {Λ,1−Λ} use ρ_K=Kℓ(μ+1−K)/(μ(μ+2Λ(1−Λ))). The reported slack is the smaller of the two margins with coefficients 11 and 8.83. The extra signed test has its own narrower premises. Small blocks, near thresholds and loss of rank preclude reliable orientation claims. All such rows are informational. 9D, 10A and 10B are scalar exclusions under additional inputs. 10C illustrates survival of an older relaxation. None is a supplied counterexample state.

## Channels and phase rotations

The [new records](../lean/updates.log) include K27.groups, K27.lower and KPair.example27. For even and odd parts E and O, set A = E∧E and B = O∧O. In the fixed input cut 0123 the Gram difference ‖A‖²‖B‖² − |⟨B,A⟩|² is the sum of |AᵢBⱼ − AⱼBᵢ|² over i < j. The 6 and 15 active positions give 15 within the first sector, 105 within the other and 90 mixed terms. The mixed sum is at least (‖A₂‖‖B₄‖ − ‖A₄‖‖B₂‖)². This cut and the optional sector matrix refer to the supplied basis. Only the block diagnostics described above use a natural basis.

The phase example uses the unnormalized paired weights (√(197/13), 1, 1, 3, −1, 3, 1, 1, −1, 1). Single-cut tests and joint rotations refer to the same amplitudes. The independent Python control recomputes the two marginals directly. The signed joint rotations improve the score while remaining below 89. The example fails full stationarity.

## Numerical policy, negative controls and limitations

- Measurement strings use rational arithmetic where possible. Exact binary64 rays use integer Gram numerators divided by the exact norm powers. Conversion of user amplitude strings takes place before that operation. Decimal digits or rounded orbital rotations cannot certify p₁=7/54. Only an exact ray or exact scalar value with zero p₁ width activates that slice. Marginal data remain numerical.
- The absolute comparison scale is 10⁻¹⁰. Residuals below 10⁻¹² pass the numerical equality check, the intermediate band is inconclusive. Small inequality violations remain inconclusive. Purely numerical equality in a nonlinear bound usually stays inconclusive. Exact strict endpoints and exact interior affine equality are handled explicitly. The square-root branch receives an additional guard near 1/9. These are conservative engineering rules, not interval proofs of eigensolver error.
- The deliberate bad matrix, wrong trace, incorrect permutation sign, incompatible partial trace, failure of Pauli, impossible affine point, interval crossing and improper application of pairing are regression cases. A scalar 90/972 at 7/54 has no explicit witness. Its status cannot disprove the conjecture. The mixed example combines two disjoint determinants with equal probabilities.
- The first monolithic exported list of 210 complex fractions hit Lean's elaboration limit. Fifteen-entry chunks loaded successfully with Lean 4.24.0 and returned length 210. This validates data entry only. A first graphical guide filled a spurious triangle. The guide now has no fill. A browser test that used dynamic evaluation was replaced with a direct field-value assertion to preserve the page's restrictions. A direct wheel import also exposed a path assumption, replaced with package resources.
- The benchmark is a regression exercise. Neither method certified an exact counterexample. There is no proof of convergence or of the unrestricted maximum. Missing pieces include a general paired reduction, a complete unrestricted optimal curve, and a certified solver for marginal representability. Independent physical predictions are outside this calculation.
