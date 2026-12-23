from itertools import combinations
import numpy as np
from ..states import basis, encoded


def pair_data(z, p2):
    q = np.zeros((5, 5), complex)
    for e, a in zip(basis(5, 2), z):
        q[e] = q[e[::-1]] = a
    phase = 0.0
    W = 0.0
    for i, j, k, l in combinations(range(5), 4):
        t = [q[i, j] * q[k, l], q[i, k] * q[j, l], q[i, l] * q[j, k]]
        W += 4 * abs(sum(t)) ** 2
        phase += sum(
            max(0, 2 * (abs(a) * abs(b) - (a * b.conjugate()).real))
            for a, b in combinations(t, 2)
        )
    weights = abs(z) ** 2
    degrees = (abs(q) ** 2).sum(axis=1)
    loss = float(sum(((18 * weights - 1) * (2 * weights - 1)) ** 2))
    rhs = 9720 * (89 / 972 - p2)
    return dict(
        amplitudes=encoded(z),
        weights=weights.tolist(),
        degrees=degrees.tolist(),
        p1=float(degrees @ degrees / 8),
        loss=loss,
        penalty=float(phase),
        rhs=rhs,
        enhanced=loss + 1080 * phase,
        W=W,
    )


def orbit_phase_error(values):
    """For a known equality candidate, recover five unit vertex phases."""
    from ..states import array

    z = array(values)
    if np.any(np.abs(z) == 0):
        return 1.0
    unit = z / np.abs(z)
    # First edges in lexicographic order are 01, 02, 03, 04, 12.
    root = np.sqrt(unit[0] * unit[1] / unit[4])
    v = np.r_[root, unit[:4] / root]
    phase = max(abs(u - v[i] * v[j]) for (i, j), u in zip(basis(5, 2), unit))
    weight = np.max(abs(np.sort(abs(z) ** 2) - np.array([1 / 18] * 9 + [0.5])))
    return float(max(phase, weight))
