# Data formats and interpretation

## State coordinates

Use N = 4, d = 4…10. The full basis is `itertools.combinations(range(d),4)`, with increasing zero-based indices and unit-norm blades. The Slater vector length is 1, 5, 15, 35, 70, 126 or 210. A missing d can be inferred for an unambiguous vector or a rank-four tensor. A tensor contains every signed permutation of the increasing coefficient, without a 1/√24 prefactor. The relative maximum permutation defect is measured against the largest component. The direct ordered tensor test in the suite divides by √24 when interpreting it as an ordinary tensor-product vector.

```json
{"kind":"pairs","N":4,"d":10,"normalize":true,"amplitudes":[3,1,1,1,1,1,1,1,1,1]}
```

Pair i spans orbitals 2i and 2i+1, 0 ≤ i < 5. The ten edges in order are 01, 02, 03, 04, 12, 13, 14, 23, 24, 34. Graph labels run from 1 to 5. In `kind="state"` the code recognizes explicit support in this fixed basis only. Nonzero off-support values prevent automatic pairing, even when tiny. Unit norm is checked unless the user requests normalization. Zero cannot be normalized. A vector passing the norm tolerance is evaluated on its normalized ray. The original data and norm are recorded.

Use JSON numbers or strings such as `"2/3"` and `"0.3-0.7j"`. Vector and matrix elements use complex binary64. For large exact integer ratios, rescale to small integers before importing if possible. Supply scalar measurements as fraction strings for exact rational decisions. Matrix and vector pasting accepts nested JSON arrays or comma-separated rows with a decimal point. Multiline tensors use JSON or NPY.

## Marginals

```json
{"kind":"density","d":4,"trace1":4,"pure":false,"gamma1":[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]}
```

Use `gamma1` and/or `gamma2`. The latter is a square matrix of order d(d−1)/2 in increasing lexicographic pairs or order d² with `ordered=true` in row-major tensor order. Declare total input trace `trace1` of 1 or 4 and `trace2` of 1, 6 or 12. Defaults are 1. The declared divisor applies before any basis change. A declared trace is never inferred from the entries. Supplying trace 12 for unordered coordinates means the matrix really sums to 12 in those coordinates.

Write E(ij)=(i⊗j−j⊗i)/√2. Ordered support is checked against E(E†γ₂E)E† before compression. In increasing pairs MQV computes the partial trace of Eγ₂E†. If only γ₂ is supplied, the inferred γ₁ cannot independently corroborate the contraction. Both matrices of a valid normalized pure vector are computed independently. Entropies use the natural logarithm and the positive eigenvalues, with 0 log 0 = 0. Tiny negative numerical eigenvalues are recorded by the PSD diagnostic. Incompatible matrix dimensions are rejected. Failed Hermiticity, trace or significant negativity prevents dependent purity calculations for that matrix.

An unknown parent is handled conservatively as possibly mixed. This choice disables the pure-state envelopes. A declared pure parent is a hypothesis from the caller. MQV accepts reduced densities of mixtures. It has no input mode for the full many-body mixed density operator.

## Measurements and uncertainty

```json
{"kind":"measure","N":4,"d":10,"p1":"7/54","p2":"90/972","u1":0,"u2":0,"pure":true,"field":"complex"}
```

Scalar fields are optional individually. A list `occupations` has d entries, each in [0,1] with sum four. It determines p₁ if absent. Simultaneous values are compared independently. Uncertainties `u1,u2` are absolute closed half-widths. Zero is the default. Intersect the p₁ interval with the physical domain before testing monotone bounds. A disjoint domain is a failure of the range check. The affine interval is [1+20l−36(q+v), 1+20h−36(q−v)] for feasible p₁ endpoints l,h and p₂=q±v. MQV has no statistical noise model or correlated matrix error propagation. The point estimate on the dashboard is separate from the interval decision.

Use `field="real"` only for a known real representative. For an explicit state the actual entries determine realness. Measurements and marginals default to `pure=false`. The example selector supplies the hypotheses of each example. Mixed and pure data should be rechecked whenever one changes these settings.

## Fixed purity and channel diagnostics

For a pure ten-orbital input with exact p₁ = 7/54 and u₁ = 0, `global_window` records the score 972p₂, its interval and the signed margin in these scaled units. The `global` check uses the unscaled p₂ margin like the other scalar checks. A closed interval strictly below the upper bound passes. An interval whose lower endpoint is at or above the bound fails. Any other intersection is inconclusive. Use strings for exact fractions and decimals. A rounded p₁, a floating density matrix or an interval containing 7/54 does not establish exact membership. The dashboard's separate affine margin remains relative to the affine line.

For a valid ten-orbital state `channels` splits the input by even and odd occupation of orbitals 0–3. The 45 eight-orbital coordinates of each exterior square contain 24 forced zeros. The 21 remaining coordinates yield 210 squared minors. The reported Gram difference is checked against the three sums. The mixed sum is checked against its sector norm lower bound. Near zero the Gram difference can be slightly negative from rounding.

For paired amplitudes `pair.cut_phases` records a sweep of 210 even-cut rotations at +π/2 and the separate and joint results for 0456 at +π/2 and 2458 at −π/2. Only the exact algebraic example has the recorded all-angle guarantee. The numerical preview uses the actual p₁ of the loaded vector.

An optional `sector_matrix` supplies a normalized-state sector with its original mass. Send only `F`, `D`, `normalize` and `target` to `POST /api/pfaffian`. See the [matrix guide](PFAFFIAN.md) for units, examples and edge cases.

## Files

- Full JSON objects carry the input settings. A JSON report can be reloaded through its `inputs` field. A bare JSON array uses the active input target.
- CSV amplitudes form one row or column. CSV matrix entries occupy a rectangular grid. Measured values use a header row (e.g. `N,d,pure,p1,p2,u1,u2`) and a single observation row. Use a period as decimal separator. The exported check-table CSV is a report, separate from this measurement input.
- NPY v1/v2 and NPZ contain numeric arrays. Use `amplitudes`, `arr_0` or the named matrix keys `gamma1` and `gamma2`. Select the corresponding target before import. Array files inherit the form's d and normalization settings. Pickle and nonnumeric types are refused. Each array is limited to 10,000 elements. The HTTP request and the total declared NPZ expansion are limited to 4,000,000 bytes each.
- For a full JSON object choose the file on the appropriate input page. Array data populates fields. Press Validate after reviewing them. The current report refers to the last submitted input. A complete JSON object with d may run immediately.

## Local API and laboratory

`GET /api/info` supplies the examples and catalogue. `POST /api/validate` takes a JSON input object. `POST /api/compare` takes two such states as `left` and `right` in one basis. `POST /api/report/{pdf,json,csv,md,tex}` takes the original input and recomputes results. `POST /api/import?name=x.npy&target=state` takes binary file contents. The local service accepts one active optimization at a time.

```python
from mqv.optimization import search, lean_vector
cfg = dict(field="complex", start="outside", method="compare", seed=4081,
           d=10, target="7/54", steps=12, runs=1)
results = search(cfg)
for row in results:
    print(row["p2_70"], row["exact_residual"], row["retained"])
with open("Candidate.lean","w") as out:
    out.write(lean_vector(results[0]["state"]))
```

Submit cfg to `POST /api/lab` and poll `GET /api/lab/{id}`. Use `DELETE` on the same path to request cancellation. Progress covers iteration budgets. A stopped line search can skip unused iterations. The peak memory is the process high-water mark including Python, the server and earlier requests. The current job replaces the previous one in memory. Download the run before closing or reloading the page. A completed record contains the entire state. `POST /api/lean-vector` accepts that state. It creates a list of unnormalized rational pairs, with no arbitrary commands from the request.

Valid starts include `free`, `random`, `paired`, `rotated` and `outside`. The first can mix a determinant into the random vector to approach the requested purity. The paired seed is a starting point for a free search. The rotated start uses a QR-generated orbital change. The outside filter detects a gap greater than 10⁻⁷ between adjacent sorted occupations after pairing. Exact double degeneracy is necessary for an orbital image of a paired state. Passing this floating-point filter is numerical evidence of a split. Failure of the filter does not establish pairing.

The projected method subtracts the norm and p₁ gradients before a line search and corrects the constraint using a tangent step. SLSQP uses both equality constraints on real coordinates, separating real and imaginary parts. Both use the same starting vector when compared. Target range is d=6…10, up to 16 runs and 500 iterations per method. Degeneracy may prevent convergence. Cancellation is cooperative between objective or gradient evaluations. Results record the solver's stop reason. Use `exact_residual` and `on_slice` for exact feasibility of the stored binary ray. A numerical lead within 10⁻¹⁰ is only a target for further work.
