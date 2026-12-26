from functools import lru_cache
import numpy as np
from ..states import basis, sign, rotate
from ..density import marginal, purity


@lru_cache(None)
def route(d, k, n):
    targets = {t: i for i, t in enumerate(basis(d, k + n))}
    out = [
        (targets[tuple(sorted(a + b))], i, j, sign(a, b))
        for i, a in enumerate(basis(d, k))
        for j, b in enumerate(basis(d, n))
        if set(a).isdisjoint(b)
    ]
    return np.array(out, dtype=int).reshape(-1, 4).T


def wedge(x, y, d=10, k=4, n=4):
    i, a, b, s = route(d, k, n)
    out = np.zeros(len(basis(d, k + n)), complex)
    np.add.at(out, i, s * x[a] * y[b])
    return out


def star(x, d, k):
    parts = basis(d, k)
    return np.array(
        [
            sign(a, tuple(j for j in range(d) if j not in a)) * v.conjugate()
            for a, v in zip(parts, x)
        ]
    )[::-1]


def holes(x, d, p1, p2):
    h = d - 4
    if h < 2:
        return {}
    hole = star(x, d, 4)
    t = 4 * marginal(x, d, 1)
    g = h * marginal(hole, d, 1, h)
    ch = h * (h - 1) // 2
    P = ch**2 * purity(marginal(hole, d, 2, h))
    return dict(
        h=h,
        pair=P,
        expected=36 * p2 + ch - 6 + (4 - h) * (4 - 16 * p1),
        residual=float(np.linalg.norm(t + g - np.eye(d))),
    )


def polar(J, F, ell=None):
    """J is the 4x6 inner/outer matrix, F the 4x20 array of triples."""
    if np.shape(J) != (4, 6) or np.shape(F) != (4, 20):
        raise ValueError("Expected J(4,6), F(4,20)")
    if any(abs(np.linalg.norm(a) - 1) > 1e-10 for a in (J, F)):
        raise ValueError("Unit inputs required")
    ja = np.zeros(45, complex)
    fa = np.zeros(210, complex)
    for i, idx in enumerate(basis(10, 2)):
        if idx[0] < 4 <= idx[1]:
            ja[i] = J[idx[0], idx[1] - 4]
    fa[[sum(t < 4 for t in a) == 1 for a in basis(10)]] = np.ravel(F)
    j = float(np.linalg.norm(wedge(ja, fa, 10, 2, 4)) ** 2)
    A = float(sum(np.linalg.svd(J, compute_uv=False)[:2] ** 2))
    ts = np.array(basis(6, 3))
    Q = 2 * (F * ((-1) ** ts.sum(axis=1))) @ F[:, ::-1].T
    V, s, _ = np.linalg.svd(Q)
    fs, ft = map(float, s[[0, 3]])
    L = float(np.linalg.norm(V[:, :2].conj().T @ J) ** 2)
    B = max(0, 1 - A)
    ell = float(ell if ell is not None else 13629 / 31750)
    if ell < 0 or ell > 100 or not np.isfinite(ell):
        raise ValueError("Invalid slope")
    mu = float(np.sqrt(A * B + ell**2))
    gap = 1 + mu - j - ell * (fs + ft)
    ans = dict(j=j, L=L, A=A, ell=ell, mu=mu, fs=fs, ft=ft, delta=gap)
    if (
        0.79 - 1e-12 <= A <= 0.8 + 1e-12
        and 0.58 <= mu <= 0.595
        and -1e-12 <= gap <= 0.000016
    ):

        def center(K):
            return K * ell * (mu + 1 - K) / (mu * (mu + 2 * A * B))

        ans.update(
            centerA=center(A),
            centerB=center(B),
            slack=min(
                11 * np.sqrt(max(0, gap)) - abs(fs - center(A)),
                8.83 * np.sqrt(max(0, gap)) - abs(ft - center(B)),
            ),
        )
    return ans


def blocks(x, g1, ell=None):
    eig, U = np.linalg.eigh(g1)
    v = rotate(x, 10, U[:, ::-1].conj().T)
    counts = lambda k: np.array([sum(i < 4 for i in a) for a in basis(10, k)])
    masses = [float(np.linalg.norm(v[counts(4) == i]) ** 2) for i in reversed(range(5))]
    w = wedge(v, v)
    m, b, y = [float(np.linalg.norm(w[counts(8) == i])) for i in (4, 3, 2)]
    result = dict(
        masses=masses,
        L4=float(4 * sum(eig[-4:])),
        m=m,
        v=b,
        y=y,
        odd=masses[1] + masses[3],
    )
    if b > 1e-9 and masses[3] > 1e-16:
        J = (
            star(np.where(counts(8) == 3, w, 0), 10, 8)[counts(2) == 1].reshape(4, 6)
            / b
        )
        F = v[counts(4) == 1].reshape(4, 20) / np.sqrt(masses[3])
        result["polar"] = polar(J, F, ell)
    return result


def channel_loss(x):
    """Fixed cut 0123 in the input basis. Independent Gram and minor routes."""
    even = np.array([sum(i < 4 for i in a) % 2 == 0 for a in basis(10)])
    even_part, odd_part = np.where(even, x, 0), np.where(even, 0, x)
    A, B = wedge(even_part, even_part), wedge(odd_part, odd_part)
    sectors = np.array([sum(i < 4 for i in a) for a in basis(10, 8)])
    two, four = sectors == 2, sectors == 4
    minors = np.abs(np.outer(A, B) - np.outer(B, A)) ** 2

    def inside(mask):
        return float(np.triu(minors[mask][:, mask], 1).sum())

    values = [inside(two), inside(four), float(minors[two][:, four].sum())]
    norm = np.linalg.norm
    bound = (norm(A[two]) * norm(B[four]) - norm(A[four]) * norm(B[two])) ** 2
    gram = norm(A) ** 2 * norm(B) ** 2 - abs(np.vdot(B, A)) ** 2
    omitted = max(norm(A[sectors == 3]), norm(B[sectors == 3]))
    return dict(
        cut="0123",
        loss=float(gram),
        squares=values,
        counts=[15, 105, 90],
        lower=float(bound),
        residual=float(max(omitted, abs(gram - sum(values)))),
    )


@lru_cache(1)
def _paired_masks():
    from ..states import pair_index

    occupied = [set(basis(10)[i]) for i in pair_index()]
    return np.array(
        [[len(blade.intersection(c)) % 2 == 0 for blade in occupied] for c in basis(10)]
    )


def cut_phases(z, p1):
    """Numerical phase probes for any normalized ten-edge input, including sparse ones."""
    masks = _paired_masks()
    a, b = [basis(10).index(c) for c in ((0, 4, 5, 6), (2, 4, 5, 8))]
    single = np.where(masks, 1j, 1)
    phases = np.vstack(
        [np.ones(10), single, single[b].conj(), single[a] * single[b].conj()]
    )
    w = np.zeros(len(phases))
    paths = np.zeros((5, 5, len(phases)), dtype=complex)
    for (i, j), v in zip(basis(5, 2), (phases * z).T, strict=True):
        paths[i, j] = v
    for i, j, k, last in basis(5, 4):
        w += (
            4
            * abs(
                paths[i, j] * paths[k, last]
                + paths[i, k] * paths[j, last]
                + paths[i, last] * paths[j, k]
            )
            ** 2
        )
    scores = 27 * (w - 2 + 32 * p1)
    return dict(
        start=float(scores[0]),
        first=float(scores[a + 1]),
        second=float(scores[-2]),
        joint=float(scores[-1]),
        best_single=float(max(scores[1:211])),
        unchanged=int(np.sum(abs(scores[1:211] - scores[0]) <= 1e-10)),
    )
