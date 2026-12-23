# MAAT Quantum Validator · MQV 1.0

**Mathematical Consistency Checks for Fermionic Quantum States**

Christof Krieg · Independent Researcher, Germany · 23 December 2026

MQV checks necessary conditions for four fermions in four to ten orbitals. Use a pure state, one or both reduced density matrices, or scalar measurements. A valid normalized four-form supplies an explicit state. Passing scalar or matrix tests alone leaves the representability question open.

[Deutsch](README.de.md) · [Deutscher Schnellstart](docs/START_DE.md) · [Input conventions and API](docs/GUIDE.md) · [Scientific audit](docs/AUDIT.md) · [Evidence catalogue](docs/BOUNDS.md) · [Reproduction](docs/REPRODUCE.md)

[Sample PDF report](docs/Example_Report.pdf)

![Dashboard showing the paired extremal example](docs/Dashboard.png)

## Run locally

On macOS, with Python 3.11 or newer installed, double-click **Start_MAAT_Quantum.command** or run the following in the source folder.

```sh
./Start_MAAT_Quantum.command
```

The launcher creates a virtual environment as needed. Its first installation fetches packages. Subsequent evaluation works locally at [127.0.0.1:8764](http://127.0.0.1:8764/), without an account or remote computation. Keep the terminal open. Stop with Control-C. Set `MQV_PORT` to change the port or `MQV_NO_BROWSER=1` to suppress opening the browser. The UI, reference PDFs, diagrams and exports are local. Following an external link is voluntary.

For manual setup on macOS or Linux, from this directory run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m backend.app
```

## First experiment

1. Open **Pair Structure**. The heavy edge carries weight 1/2, each other edge 1/18.
2. Select **Compare** in the projection panel. Reversing the sign on the heavy edge preserves the one-body matrix. The two-body purity changes from 89/972 to 65/972.
3. Choose **Scalar candidate**. This gives 90/972 at the same one-body purity. No pair amplitudes are supplied. The paired theorem is inapplicable and the unrestricted target stays blue.
4. Choose **Affine violation**, then **With measurement uncertainty**. Compare FAIL and INCONCLUSIVE. Select a check to open its formula and evidence.
5. Export JSON to retain the full input, matrices, error policy and theorem metadata. Search runs have a separate JSON download for the final vectors.

## Python library

The wheel contains the mathematical library. Run the website, examples, tests and Lean commands from the source distribution. For library-only installation use `python3 -m pip install .`.

```python
from mqv import QuantumState, Validator

state = QuantumState.five_pair_extremal()
result = Validator().validate(state)
print(result.purity_1, result.purity_2)
print(result.exact)  # {'p1': '7/54', 'p2': '89/972'}
print(result.checks)

candidate = Validator().validate(
    dict(kind="measure", N=4, d=10, pure=True, p1="7/54", p2="90/972")
)
print([t for t in candidate.checks if t["id"] in {"pair", "conjecture"}])
```

## What the proof labels cover

The ten-orbital maximum **89/972 is proved in the five-pair model at p₁ = 7/54**. Whether all pure four-forms satisfy the same upper bound is open here. A result tagged FORMAL_VERIFIED describes a theorem in its stated coordinate model. The Python evaluation is separate. Conditional Lean reductions such as 91.5475/972 are displayed as research comparisons. A local maximum or a numerical optimization supplies no global proof.

- [Machine-readable catalogue](mqv/bounds/registry.json) contains the rules and source links by path and commit.
- [Lean core queries](lean/Check.lean) and [their output](lean/core.log) document 19 queries. [Conditional excerpts](lean/conditional.log) have a separate provenance.
- [Reference code](mqv/certificates/) checks the complex polynomial identities and rational 28-square certificate.
- [Benchmark](docs/benchmark.json) is a measured run with seeds, residuals and numerical environment.
- [Papers](frontend/papers/) are included unchanged. The public source revision is [f3c681c0](https://github.com/Chris4081/MAAT-SO10-Lean/tree/f3c681c0a8154805ce28642311699495379a6666).

Read [NOTICE.md](NOTICE.md) for attribution and release boundaries. This local research tool has no telemetry, hosting integration or publishing command.
