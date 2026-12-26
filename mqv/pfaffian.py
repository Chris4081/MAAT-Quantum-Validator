"""Numerical evaluation of the FullPf profile, separate from purity tests."""

import math
import numpy as np
from .states import array, basis, encoded

TOL = 1e-10


def _matrix(values):
    z = array(values)
    if z.ndim != 2 or not (1 <= z.shape[1] <= 32):
        raise ValueError("Expected a matrix with 1 to 32 columns")
    return z


def _skew(d):
    if d.shape[0] != d.shape[1] or not np.array_equal(d.T, -d):
        raise ValueError("Use a square skew-symmetric matrix D with D.T = -D")


def pfaffian(matrix):
    """Signed complex Pfaffian in input order by pivoted alternating elimination."""
    h = _matrix(matrix).copy()
    _skew(h)
    n = len(h)
    if n % 2:
        return 0j
    scale = float(np.max(np.abs(h)))
    if scale == 0:
        return 0j
    h /= scale
    value = 1 + 0j
    for i in range(0, n, 2):
        j = i + 1
        k = j + int(np.argmax(abs(h[i, j:])))
        if h[i, k] == 0:
            return 0j
        if k != j:
            h[[k, j]] = h[[j, k]]
            h[:, [k, j]] = h[:, [j, k]]
            value = -value
        value *= h[i, j]
        a, b = h[i, j + 1 :] / h[i, j], h[j, j + 1 :]
        h[j + 1 :, j + 1 :] -= np.outer(a, b) - np.outer(b, a)
    try:
        result = complex(value * scale ** (n // 2))
    except OverflowError as e:
        raise ValueError("Rescale the Pfaffian input") from e
    if not np.isfinite(result):
        raise ValueError("Rescale the Pfaffian input")
    return result


def _angle(fraction, n):
    """Small root u in [0,1/n], scaled by the top value to avoid overflow."""
    if fraction <= 0:
        return 0.0
    if fraction >= 1:
        return math.asin(math.sqrt(1 / n))
    lo, hi = 0.0, 1 / n
    for _ in range(70):
        u = (lo + hi) / 2
        if n * u * ((1 - u) / (1 - 1 / n)) ** (n - 1) < fraction**2:
            lo = u
        else:
            hi = u
    return math.asin(math.sqrt((lo + hi) / 2))


def profile(F, D, *, normalize=False, target=1.0):
    """Unit Frobenius sphere. Target is a fraction of the highest level."""
    f, d = _matrix(F), _matrix(D)
    _skew(d)
    n, m = f.shape
    if not (2 <= n <= 10 and n % 2 == 0 and len(d) == m):
        raise ValueError("F needs 2, 4, 6, 8 or 10 rows and one column per D axis")
    if (
        type(normalize) is not bool
        or isinstance(target, bool)
        or not 0 <= float(target) <= 1
    ):
        raise ValueError("Expected boolean normalize and target in [0,1]")
    norm = float(np.linalg.norm(f))
    if not norm or (not normalize and abs(norm - 1) > TOL):
        raise ValueError("F must have unit Frobenius norm or request normalization")
    f = f / norm
    r = n // 2
    # Compute in scaled coordinates. Tiny singular values are numerical evidence only.
    scale = float(np.max(np.abs(d))) or 1.0
    if not 1e-20 <= scale <= 1e20:
        raise ValueError("Rescale D to keep the largest absolute entry in [1e-20,1e20]")
    d = d / scale
    sv = np.linalg.svd(d, compute_uv=False)
    strengths = (sv[: m // 2 * 2 : 2] + sv[1::2]) / 2
    tol = TOL * sv[0]
    rank = 2 * int(np.sum(strengths > tol))
    mat = 2 * (f @ d @ f.T)  # bilinear transpose, even for complex inputs
    mat = (mat - mat.T) / 2
    z = pfaffian(mat)
    s = scale**r
    err = float(abs(z**2 - np.linalg.det(mat)) / max(1.0, abs(z) ** 2))
    result = dict(
        shape=[n, m],
        input_norm=norm,
        normalize=normalize,
        target=float(target),
        rank=rank,
        rank_tolerance=float(tol * scale),
        strengths=(strengths * scale).tolist(),
        pfaffian=encoded(z * s),
        level=abs(z) * s,
        determinant_residual=err,
        evaluation="NUMERICAL",
        gradient_sq=None,
        gradient_cap_sq=None,
        min_angle=None,
        zero_slope_max=None,
        detector_coordinates=None,
        maximum=None,
        fraction=None,
    )
    if rank < n:
        # Distinguish certain zeros from a numerical rank cut.
        exact_zero = m < n or not sv[0]
        result.update(
            status="ZERO_MAP" if exact_zero else "LOW_NUMERICAL_RANK",
            maximum=0.0 if exact_zero else None,
        )
        return result
    product = math.prod(strengths[:r])
    top = product / r**r
    amplitude = product * 2**r / (n - 1) ** ((n - 1) / 2)
    fraction = abs(z) / top
    result.update(
        maximum=top * s,
        fraction=fraction,
        zero_slope_max=amplitude * s,
        detector_coordinates=n * rank,
    )
    if fraction > 1 + TOL or err > TOL:
        return dict(result, status="INCONCLUSIVE")
    angle = _angle(1 if fraction >= 1 - 1e-14 else fraction, n)
    result.update(min_angle=abs(angle - _angle(float(target), n)))
    if fraction <= TOL:
        return dict(result, status="ZERO_OR_NEAR")
    u = math.sin(angle) ** 2
    cap = amplitude**2 * (1 - u) ** (n - 2) * (1 - n * u) ** 2
    result.update(gradient_cap_sq=cap * s * s)
    if np.linalg.cond(mat) > 1 / TOL:
        return dict(result, status="INCONCLUSIVE")
    c = np.linalg.solve(mat, 2 * f @ d)
    grad = abs(z) * (c.conj() - n * f)
    squared = float(np.vdot(grad, grad).real)
    result.update(
        gradient_sq=squared * s * s,
        status="CONSISTENT" if squared <= cap + TOL * amplitude**2 else "INCONCLUSIVE",
    )
    return result


def sector(x):
    """One of the first four orbitals and three of the last six, in the input basis."""
    f = x[[sum(j < 4 for j in a) == 1 for a in basis(10)]].reshape(4, 20)
    mass = float(np.vdot(f, f).real)
    if mass <= 1e-16:
        return None
    d = np.diag([(-1) ** sum(t) for t in basis(6, 3)])[:, ::-1]
    return dict(F=encoded(f), D=encoded(d), normalize=True, target=1.0, mass=mass)


def samples():
    d = np.kron(np.diag([2, 1, 0.5]), [[0, 1], [-1, 0]])
    f = np.eye(4, 6)

    def item(f, d):
        return dict(F=encoded(f), D=encoded(d), normalize=True, target=1.0)

    return {
        "arc": item(np.diag([1, 2, 2, 2]) @ f, d),
        "top": item(f, d),
        "zero": item(np.eye(6)[[0, 1, 2, 4]], d),
        "complex": item(np.diag([1j, 1, 1, 1]) @ f, d),
        "low": item(f, np.kron(np.diag([2, 0, 0]), [[0, 1], [-1, 0]])),
    }
