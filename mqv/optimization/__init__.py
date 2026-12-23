"""Constrained numerical search. This module never certifies a maximum."""

from math import comb
from decimal import Decimal, localcontext
from fractions import Fraction
import numpy as np
from scipy.optimize import minimize
from ..states import QuantumState, rotate, dimension
from ..density import routing, flatten, marginal, exact_purities, purity
from ..bounds import rational, TARGET, PAIR, LOW


class Halt(Exception):
    pass


def value_grad(x, d, k):
    n = comb(4, k)
    F = flatten(x, d, k)
    g = F @ F.conj().T / n
    r, c, i, s = routing(d, 4, k)
    grad = np.zeros(len(x), complex)
    np.add.at(grad, i, s * (g @ F)[r, c])
    return purity(g), 4 * grad / n


def unit(x):
    v = np.linalg.norm(x)
    if not np.isfinite(v) or v < 1e-14:
        raise ValueError("Degenerate optimization vector")
    return x / v


def refine(x, d, target):
    x = unit(x)
    for _ in range(24):
        p, v = value_grad(x, d, 1)
        if abs(p - target) < 3e-14:
            break
        v -= np.vdot(x, v).real * x
        if np.vdot(v, v).real < 1e-20:
            break
        x = unit(x + np.clip((target - p) / np.vdot(v, v).real, -10, 10) * v)
    return x


def decimal(q):
    with localcontext() as c:
        c.prec = 70
        return str(Decimal(q.numerator) / Decimal(q.denominator))


def search(cfg, report=lambda **data: None, cancel=lambda: False):
    seed = int(cfg.get("seed", 4081))
    d = dimension(cfg.get("d", 10))
    if d < 6:
        raise ValueError("Search requires 6–10 orbitals")
    goal = rational(cfg.get("target", "7/54"))
    if not LOW[d] <= goal <= Fraction(1, 4):
        raise ValueError("Target outside pure domain")
    iters = int(cfg.get("steps", 35))
    runs = int(cfg.get("runs", 1))
    if not 1 <= iters <= 500 or not 1 <= runs <= 16:
        raise ValueError("Expected 1–500 steps and 1–16 starts")
    method = cfg.get("method", "projected")
    methods = ["projected", "SLSQP"] if method == "compare" else [method]
    if not set(methods) <= {"projected", "SLSQP"}:
        raise ValueError("Unknown solver")
    cx = cfg.get("field", "complex") == "complex"
    rng = np.random.default_rng(seed)
    mode = cfg.get("start", "free")
    if mode not in ("free", "rotated", "random", "paired", "outside"):
        raise ValueError("Unknown start")
    if d != 10 and mode not in ("random", "free"):
        raise ValueError("Pair comparison requires ten orbitals")
    target = float(goal)
    n = comb(d, 4)
    results = []

    def random(shape):
        v = rng.normal(size=shape)
        return v + 1j * rng.normal(size=shape) if cx else v

    def guard():
        if cancel():
            raise Halt

    for run in range(runs):
        initial = unit(random(n)).astype(complex)
        if mode in ("rotated", "paired"):
            initial = QuantumState.five_pair_extremal().vector
            if mode == "rotated":
                U = np.linalg.qr(random((d, d)))[0]
                initial = rotate(initial, d, U)
        elif mode != "random" and purity(marginal(initial, d, 1)) < target:
            slater = np.zeros(n)
            slater[0] = 1
            lo, hi = 0.0, 1.0
            for _ in range(44):
                t = (lo + hi) / 2
                if purity(marginal(unit(initial + t * slater), d, 1)) < target:
                    lo = t
                else:
                    hi = t
                if hi == 1 and lo > 0.95:
                    break
            initial = unit(initial + hi * slater)
        initial = refine(initial, d, target)
        for mi, algorithm in enumerate(methods):
            x = initial.copy()
            base = (run * len(methods) + mi) * iters

            def emit(x, i):
                guard()
                report(
                    step=base + i,
                    total=runs * iters * len(methods),
                    method=algorithm,
                    p1=purity(marginal(x, d, 1)),
                    p2=purity(marginal(x, d, 2)),
                )

            emit(x, 0)
            if algorithm == "projected":
                message = "iteration budget"
                for it in range(iters):
                    guard()
                    _, u = value_grad(x, d, 1)
                    val, g = value_grad(x, d, 2)
                    u -= np.vdot(x, u).real * x
                    g -= np.vdot(x, g).real * x
                    g -= np.vdot(u, g).real / max(1e-24, np.vdot(u, u).real) * u
                    if not cx:
                        g = g.real
                    for rate in (5, 2, 1, 0.25, 0.05, 0.01):
                        guard()
                        trial = refine(unit(x + rate * g), d, target)
                        if purity(marginal(trial, d, 2)) > val + 1e-15:
                            x = trial
                            break
                    else:
                        message = "line search stopped"
                        break
                    emit(x, it + 1)
            else:

                def pack(a):
                    return np.r_[a.real, a.imag] if cx else a.real.copy()

                def vec(z):
                    return z[:n] + 1j * z[n:] if cx else z.astype(complex)

                def fun(z, k):
                    guard()
                    a, b = value_grad(vec(z), d, k)
                    return (a, pack(b)) if k == 1 else (-a, -pack(b))

                i = 0

                def callback(z):
                    nonlocal i
                    i += 1
                    emit(unit(vec(z)), min(iters, i))

                fit = minimize(
                    lambda z: fun(z, 2),
                    pack(x),
                    jac=True,
                    method="SLSQP",
                    constraints=[
                        dict(type="eq", fun=lambda z: z @ z - 1, jac=lambda z: 2 * z),
                        dict(
                            type="eq",
                            fun=lambda z: fun(z, 1)[0] - target,
                            jac=lambda z: fun(z, 1)[1],
                        ),
                    ],
                    callback=callback,
                    options={"maxiter": iters, "ftol": 1e-12},
                )
                message = str(fit.message)
                x = refine(vec(fit.x), d, target)
            guard()
            p, q = exact_purities(x, d)
            occ = np.linalg.eigvalsh(4 * marginal(x, d, 1))
            mismatch = float(np.max(abs(np.diff(occ)[::2]))) if d == 10 else None
            eligible = abs(p - goal) < Fraction(1, 10**10)
            outside = mismatch is not None and mismatch > 1e-7
            record = dict(
                method=algorithm,
                start=run,
                seed=seed,
                stop=message,
                p1=float(p),
                p2=float(q),
                p1_70=decimal(p),
                p2_70=decimal(q),
                residual=float(p - goal),
                exact_residual=str(p - goal),
                on_slice=p == goal,
                near_target=eligible,
                paired_spectrum_mismatch=mismatch,
                outside_evidence=outside,
                retained=eligible and (mode != "outside" or outside),
                above_reference=bool(goal == TARGET and q > PAIR and eligible),
                state=QuantumState(x, d, True).payload(),
            )
            results.append(record)
            emit(x, iters)
            report(results=list(results))
    return results


def lean_vector(payload):
    x = QuantumState(payload["amplitudes"], payload["d"], True)
    frac = lambda a: str(Fraction(float(a)))
    vals = ["(" + frac(a.real) + ", " + frac(a.imag) + ")" for a in x.original]
    lines = [
        "import Mathlib.Data.Rat.Defs",
        "-- Binary64 ray in increasing Slater order. Divide by the norm. No feasibility theorem.",
        f"def orbitals : ℕ := {x.d}",
    ]
    blocks = []
    for i in range(0, len(vals), 15):
        name = f"chunk{i}"
        lines.append(
            "private def "
            + name
            + " : List (ℚ × ℚ) := [\n  "
            + ",\n  ".join(vals[i : i + 15])
            + "]"
        )
        blocks.append(name)
    return "\n".join(
        lines
        + ["def raw : List (ℚ × ℚ) := " + " ++ ".join(blocks), "#eval raw.length", ""]
    )
