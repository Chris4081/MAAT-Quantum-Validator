"""Unit trace k-body matrices. Row basis acts on k unordered orbitals."""

from functools import lru_cache
from fractions import Fraction
from math import comb
import numpy as np
from ..states import basis, sign, array


@lru_cache(None)
def routing(d, n, k):
    src = basis(d, n)
    rows = {x: i for i, x in enumerate(basis(d, k))}
    cols = {x: i for i, x in enumerate(basis(d, n - k))}
    routes = []
    for i, full in enumerate(src):
        from itertools import combinations

        for a in combinations(full, k):
            b = tuple(j for j in full if j not in a)
            routes.append((rows[a], cols[b], i, sign(a, b)))
    return np.array(routes).T


def flatten(x, d, k, n=4):
    r, c, i, s = routing(d, n, k)
    F = np.zeros((comb(d, k), comb(d, n - k)), complex)
    F[r, c] = s * x[i]
    return F


def marginal(x, d, k, n=4):
    F = flatten(x, d, k, n)
    return (F @ F.conj().T) / comb(n, k)


def embedding(d):
    E = np.zeros((d, d, comb(d, 2)))
    for i, (a, b) in enumerate(basis(d, 2)):
        E[a, b, i] = 1
        E[b, a, i] = -1
    return E.reshape(d * d, -1) / np.sqrt(2)


def contract(g, d):
    E = embedding(d)
    return np.trace((E @ g @ E.T).reshape(d, d, d, d), axis1=1, axis2=3)


def convert(data, k, d, trace, ordered=False):
    g = array(data)
    if trace not in ((1, 4) if k == 1 else (1, 6, 12)):
        raise ValueError("Unsupported trace convention")
    n = d if k == 1 else d * d if ordered else comb(d, 2)
    if g.shape != (n, n):
        raise ValueError(f"γ{k} expected {n} × {n} entries")
    g = g / trace
    if ordered:
        E = embedding(d)
        r = E.T @ g @ E
        return r, float(np.linalg.norm(g - E @ r @ E.T))
    return g, 0.0


def purity(g):
    return float(np.vdot(g, g).real)


def exact_purities(raw, d):
    """Exact rays of the supplied binary64 coefficients using a common integer scale."""
    den = max(
        v.as_integer_ratio()[1] for z in raw for v in (float(z.real), float(z.imag))
    )
    z = (
        [(int(float(a.real) * den), int(float(a.imag) * den)) for a in raw]
        if den.bit_length() < 840
        else [
            (int(Fraction(float(a.real)) * den), int(Fraction(float(a.imag)) * den))
            for a in raw
        ]
    )
    norm = sum(a * a + b * b for a, b in z)
    if not norm:
        raise ValueError("Zero state")

    def moment(k):
        cols = {}
        rows = {}
        for i, j, p, s in zip(*routing(d, 4, k).tolist()):
            a, b = z[p]
            if a or b:
                cols.setdefault(j, []).append((i, s * a, s * b))
        for col in cols.values():
            for i, a, b in col:
                for j, u, v in col:
                    x, y = rows.get((i, j), (0, 0))
                    rows[i, j] = (x + a * u + b * v, y + b * u - a * v)
        return Fraction(
            sum(a * a + b * b for a, b in rows.values()), (comb(4, k) * norm) ** 2
        )

    return moment(1), moment(2)
