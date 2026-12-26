"""Coordinates in orthonormal, increasing Slater blades, starting at 0."""

from functools import lru_cache
from itertools import combinations, permutations
from math import comb
from fractions import Fraction
import numpy as np


def dimension(d):
    if isinstance(d, bool) or d not in range(4, 11):
        raise ValueError("d must be an integer in [4,10]")
    return int(d)


@lru_cache(None)
def basis(d, k=4):
    return tuple(combinations(range(d), k))


def sign(a, b):
    return (-1) ** sum(x > y for x in a for y in b)


def number(x):
    if isinstance(x, str):
        x = x.strip().replace("i", "j")
        if "/" in x:
            if len(x) > 90 or "e" in x.lower():
                raise ValueError("Use simple integer fractions")
            x = Fraction(x)
    return complex(x)


def array(values):
    z = np.asarray(values)
    if z.dtype.kind in "USO":
        z = np.vectorize(number, otypes=[complex])(z)
    if (
        z.dtype.kind not in "iufc"
        or not np.isfinite(z).all()
        or not z.size
        or np.max(np.abs(z)) > 1e50
    ):
        raise ValueError("Expected finite numeric data with magnitude ≤ 1e50")
    return z.astype(complex)


def encoded(z):
    def entry(a):
        if not a.imag:
            return float(a.real)
        return str(complex(a)).strip("()")

    if isinstance(z, np.ndarray):
        return encoded(z.tolist())
    if isinstance(z, (list, tuple)):
        return [encoded(x) for x in z]
    return entry(z)


@lru_cache(None)
def pair_index():
    return [
        basis(10).index((2 * i, 2 * i + 1, 2 * j, 2 * j + 1)) for i, j in basis(5, 2)
    ]


def rotate(x, d, U):
    U = array(U)
    if U.shape != (d, d) or not np.allclose(
        U.conj().T @ U, np.eye(d), rtol=0, atol=1e-10
    ):
        raise ValueError("U must be unitary")
    ids = np.asarray(basis(d))
    minors = U[ids[:, None, :, None], ids[None, :, None, :]]
    return np.linalg.det(minors) @ x


class QuantumState:
    def __init__(self, amplitudes, d=None, normalize=False, *, pairs=False):
        z = array(amplitudes)
        self.anti_error = 0.0
        if pairs:
            if z.shape != (10,) or d not in (None, 10):
                raise ValueError("Five pairs require ten coefficients and d=10")
            d = 10
            a = np.zeros(210, complex)
            a[pair_index()] = z
            z = a
        if z.ndim == 4:
            d = dimension(d if d is not None else len(z))
            if z.shape != (d,) * 4:
                raise ValueError("Tensor must have shape (d,d,d,d)")
            ids = np.array(basis(d))
            a = z[tuple(ids.T)]
            ref = np.zeros_like(z)
            for p in permutations(range(4)):
                ref[tuple(ids[:, p].T)] = a * (-1) ** sum(
                    i > j for k, i in enumerate(p) for j in p[k + 1 :]
                )
            self.anti_error = float(np.max(abs(z - ref))) / max(
                float(np.max(abs(z))), 1e-300
            )
            self.tensor = z.copy()
            z = a
        if d is None:
            d = next((k for k in range(4, 11) if z.shape == (comb(k, 4),)), None)
        self.d = dimension(d)
        if z.shape != (comb(self.d, 4),):
            raise ValueError(f"Expected C({self.d},4)={comb(self.d, 4)} amplitudes")
        self.original = z.copy()
        self.original_norm = float(np.linalg.norm(z))
        self.normalized = normalize
        if normalize and self.original_norm == 0:
            raise ValueError("Zero vector cannot be normalized")
        self.vector = z / self.original_norm if normalize else z.copy()

    @property
    def pairs(self):
        if self.d != 10 or np.count_nonzero(np.delete(self.vector, pair_index())):
            return None
        return self.vector[pair_index()]

    @classmethod
    def five_pair_extremal(cls):
        return cls([3] + [1] * 9, 10, True, pairs=True)

    def rotated(self, U):
        if self.anti_error:
            raise ValueError("Invalid tensor")
        return QuantumState(rotate(self.vector, self.d, U), self.d)

    def payload(self):
        return dict(
            kind="state",
            d=self.d,
            N=4,
            amplitudes=encoded(getattr(self, "tensor", self.original)),
            normalize=self.normalized,
        )


def examples():
    def state(z, d=10, pair=False):
        return dict(
            kind="pairs" if pair else "state",
            N=4,
            d=d,
            amplitudes=encoded(z),
            normalize=True,
        )

    def measured(p, q):
        return dict(kind="measure", N=4, d=10, pure=True, p1=p, p2=q)

    g = np.random.default_rng(4081)
    return {
        "extremal": state([3] + [1] * 9, pair=True),
        "slater": state([1] + [0] * 209),
        "yang": state([1] * 10, pair=True),
        "comparison": state([-3] + [1] * 9, pair=True),
        "phases": state([np.sqrt(197 / 13), 1, 1, 3, -1, 3, 1, 1, -1, 1], pair=True),
        "limit": measured("7/54", "90.69808/972"),
        "random": state(g.normal(size=210) + 1j * g.normal(size=210)),
        "invalid": dict(
            kind="density",
            N=4,
            d=5,
            pure=False,
            gamma1=encoded(np.diag([0.4, 0.3, 0.2, 0.2, -0.1])),
        ),
        "violation": measured("1/10", "1/8"),
        "scalar": measured("7/54", "90/972"),
        "uncertain": dict(measured("7/54", "97/972"), u1="0.001", u2="0.001"),
        "mixed": dict(
            kind="density",
            N=4,
            d=8,
            pure=False,
            gamma1=encoded(np.eye(8) / 8),
            gamma2=encoded(
                np.diag([1 / 12 if a // 4 == b // 4 else 0 for a, b in basis(8, 2)])
            ),
        ),
    }
