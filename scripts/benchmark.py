"""Fixed-seed benchmark. Run with python -m scripts.benchmark."""

import os, time, sys, resource, statistics, platform, json
from importlib.metadata import version
import numpy as np
from mqv import QuantumState, Validator, examples, __version__
from mqv.optimization import search
from mqv.states import array
from mqv.density import contract

v = Validator()


def main():
    timings = {}
    examples_data = examples()
    for name in [
        "extremal",
        "comparison",
        "random",
        "mixed",
        "scalar",
        "invalid",
        "uncertain",
    ]:
        v.validate(examples_data[name])
        times = []
        for _ in range(12):
            start = time.perf_counter()
            r = v.validate(examples_data[name])
            times.append((time.perf_counter() - start) * 1000)
        timings[name] = dict(
            median_ms=round(statistics.median(times), 4),
            p1=r.purity_1,
            p2=r.purity_2,
            status=r.dump()["counts"],
        )
    residual = 0.0
    failures = 0
    rng = np.random.default_rng(10841)
    for i in range(64):
        z = rng.normal(size=210) + 1j * (i % 2) * rng.normal(size=210)
        r = v.validate(QuantumState(z, 10, normalize=True))
        residual = max(
            residual,
            float(
                np.linalg.norm(
                    contract(array(r.matrices["gamma2"]), 10)
                    - array(r.matrices["gamma1"])
                )
            ),
        )
        failures += r.dump()["counts"].get("FAIL", 0)
    cfg = dict(
        method="compare",
        seed=4081,
        d=10,
        target="7/54",
        steps=12,
        field="complex",
        start="outside",
    )
    runs = search(cfg)
    print(
        json.dumps(
            dict(
                mqv=__version__,
                python=platform.python_version(),
                system=platform.system(),
                machine=platform.machine(),
                packages={
                    n: version(n)
                    for n in (
                        "numpy",
                        "scipy",
                        "sympy",
                        "fastapi",
                        "uvicorn",
                        "reportlab",
                    )
                },
                limits={
                    k: os.environ.get(k)
                    for k in (
                        "OPENBLAS_NUM_THREADS",
                        "OMP_NUM_THREADS",
                        "VECLIB_MAXIMUM_THREADS",
                    )
                },
                cases=timings,
                random_vectors=64,
                seed=10841,
                failures=failures,
                max_partial_trace_residual=residual,
                search=cfg,
                results=[{k: v for k, v in a.items() if k != "state"} for a in runs],
                peak_mib=round(
                    resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                    / (1048576 if sys.platform == "darwin" else 1024),
                    1,
                ),
            ),
            indent=2,
        )
    )
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
