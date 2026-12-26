# Reproduction protocol

Run from the root of the source distribution. For the archive check use `shasum -a 256 -c SHA256SUMS` on macOS. A match checks the contents against the accompanying list. Independent provenance requires a trusted copy of that list.

## Setup and tests

The measured environment used Python 3.11.8. The direct application and test versions are pinned in requirements.txt and requirements-test.txt. Dependency resolution may vary by platform. The desktop source distribution uses a local HTML, CSS and JavaScript interface and SVG graphics without a separate front-end build. The library uses NumPy for linear algebra and SciPy for constrained optimization. The rational and polynomial checks use Python integers and Fraction. There is no network dependency for validation after setup.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
.venv/bin/python -m pytest -q
.venv/bin/python mqv/certificates/check.py
.venv/bin/python mqv/certificates/fock.py
.venv/bin/python -m scripts.benchmark > my-run.json
```

Compare mathematical outputs with [benchmark.json](benchmark.json). The suite exercises both contraction conventions, complex conjugation, rotations, exact witnesses, malformed data, import size and pickle guards, mixed marginals, research status, uploads, downloads and cancellation. The benchmark warms each input, takes the median of 12 validations, evaluates 64 random rays with seed 10841, then runs 12 iterations of two methods from one common start with seed 4081. Numerical results can vary with BLAS, optimizer version and degenerate eigenbases. No reproducibility claim depends on identical timings. The measured maximum Frobenius discrepancy of the two one-body routes was below 1.7×10⁻¹⁶. The process peak is in MiB. Memory, browser behavior and speed were tested on the current Mac only.

For the desktop smoke test, start MQV, install Chrome and run the following in a second terminal from the same directory.

```sh
MQV_SCREENSHOTS=local/ui .venv/bin/python scripts/smoke.py
```

The test starts an isolated temporary Chrome profile. It visits all eleven views at widths of 1420 and 390 pixels and checks for overflow, compares two inputs, imports CSV, runs the lab, downloads all five reports, checks the Pfaffian panel and its JSON export, and saves Candidate.lean. It does not publish or visit external links. To use a nondefault port, set MQV_URL including the trailing slash. The example report in this distribution uses the ten raw pair amplitudes.

## Additional evidence in 1.1

The [update log](../lean/updates.log) contains 13 distinct theorem types and axiom lists from MAAT-SO10-Lean at `7820c85b1991fb228fa893ec8edecbff2492886a`. A single theorem may support more than one catalogue entry. The first command checks internal agreement. The second reads the recorded Git objects directly and compares every extract to its upstream log and declaration name. It requires a local repository containing the revision.

```sh
python3 scripts/check_evidence.py
python3 scripts/check_evidence.py /path/to/MAAT-SO10-Lean
```

Neither command recompiles Lean. For a new proof build, use the referenced project's REPRODUCIBILITY.md at that revision, covering the transfers, tangent and channel development and the separate ProjectionCompatibility library. This validator's lightweight workflow runs the local extract check and the Python suite. It has no dependency on another checkout or network access to the proof repository. The web download combines the original query results with the update log.

## Original Lean core

The reference development pins Lean 4.24.0 and its Mathlib revision through lake-manifest.json. Install Git and Elan and make the `lake` command available. Get a local copy of [MAAT-SO10-Lean](https://github.com/Chris4081/MAAT-SO10-Lean) containing revision `f3c681c0a8154805ce28642311699495379a6666`. The default route creates an isolated temporary archive, retrieves the dependency cache, builds both libraries, then runs the 19 core queries. It can take substantial time and disk space. Only use a trusted source checkout and dependencies.

```sh
.venv/bin/python -m mqv.verification /path/to/MAAT-SO10-Lean > local-check.log
```

Two faster routes reuse an existing build. These trust the compiled objects. The second matches the text of the two library source trees, top-level Lean files and three configuration files against the pinned archive before querying.

```sh
.venv/bin/python -m mqv.verification /path/to/MAAT-SO10-Lean --reuse
.venv/bin/python -m mqv.verification /path/to/MAAT-SO10-Lean --cache-dir /path/to/built/workspace
```

The second route was tested in this round. The clean full-library rebuild option was prepared but not run here. Verify the printed types against [Check.lean](../lean/Check.lean) and [core.log](../lean/core.log). The checker rejects missing declarations or unexpected axioms. The newer conditional notes have separate source trees and appear in conditional.log with their original evidence. Their header text alone cannot recreate a proof.

For an exported vector run `lake env lean /absolute/path/to/Candidate.lean` inside a working Lean/Mathlib checkout. The sample ten-orbital search yielded a list of length 210. This file only represents its numerical data. Supplying a theorem connecting a candidate to purity and exact normalization is future work.

## Repository checks

A Git checkout supports `python3 scripts/check_repo.py`. This checks the tracked paths against the archive list, compares each source hash and resolves local documentation paths. The original source archive at the first commit remains separate from the repository edition. The repository adds bilingual navigation, automated tests on GitHub and packaging checks. The workflow runs the Python suite including the exact certificate checks. Browser tests and the optional full Lean rebuild are separate procedures.

## Packaging and privacy

Run `python3 scripts/package.py` from the project directory to generate a versioned archive and its SHA-256 digest in the ignored `dist/` directory. The explicit distribution list excludes virtual environments, credentials, local exports, unrelated research and repository history. Review this list and all metadata before releasing any public copy. A standalone mathematical wheel can be built with `python3 -m pip wheel --no-deps .`. It is intentionally smaller than the source distribution.

The server binds to IPv4 loopback, checks host and origin and accepts no Lean or shell execution over HTTP. It is designed for one trusted local user. It has no authentication or protection against other programs running on the same host. Keep it off shared networks and do not forward its port. Inputs and runs are held in memory. Saved files, reports, browser history and downloads may persist. In particular every report includes the original input.
