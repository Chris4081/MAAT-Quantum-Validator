"""Independent, exact Fock-space check for the ten complex pair coefficients.
A monomial is a sorted tuple; ids 10..19 mean conjugates of ids 0..9.
"""

from collections import Counter
from itertools import combinations as choose

if not __debug__:
    raise SystemExit("Run with Python assertions enabled.")


def add(*xs):
    out = Counter()
    for a in xs:
        out.update(a)
    return {k: v for k, v in out.items() if v}


def mul(x, y):
    out = Counter()
    for a, v in x.items():
        for b, w in y.items():
            out[tuple(sorted(a + b))] += v * w
    return {k: v for k, v in out.items() if v}


def cc(x):
    return {tuple(sorted((i + 10) % 20 for i in a)): v for a, v in x.items()}


def abs2(x):
    return mul(x, cc(x))


def scale(a, x):
    return {k: a * v for k, v in x.items()}


def inv(u, v):
    return (-1) ** sum(i > j for i in u for j in v)


E = list(choose(range(5), 2))
X = {(2 * i, 2 * i + 1, 2 * j, 2 * j + 1): {(k,): 1} for k, (i, j) in enumerate(E)}
assert len(X) == 10 and len(list(choose(range(10), 4))) == 210
N = add(*(abs2(c) for c in X.values()))


def contractions(k):
    rows = {}
    for u in choose(range(10), k):
        row = {}
        for det, z in X.items():
            if set(u) <= set(det):
                v = tuple(i for i in det if i not in u)
                row[v] = scale(inv(u, v), z)
        rows[u] = row
    return {
        (i, j): add(*(mul(a[t], cc(b[t])) for t in a.keys() & b.keys()))
        for i, a in rows.items()
        for j, b in rows.items()
    }


def trace(M):
    return add(*(v for (i, j), v in M.items() if i == j))


def tsq(M):
    assert all(cc(x) == M[j, i] for (i, j), x in M.items())
    return add(*(abs2(x) for x in M.values()))


T = contractions(1)
Q = contractions(2)
assert trace(T) == scale(4, N) and trace(Q) == scale(6, N)
for (i, j), v in T.items():
    assert v == (
        add(*(abs2(z) for det, z in X.items() if i[0] in det)) if i == j else {}
    )
d = [add(*(abs2(z) for k, z in enumerate(X.values()) if i in E[k])) for i in range(5)]
assert tsq(T) == scale(2, add(*(mul(y, y) for y in d)))
ext = {}
for u, a in X.items():
    for v, b in X.items():
        if set(u).isdisjoint(v):
            w = tuple(sorted(u + v))
            ext[w] = add(ext.get(w, {}), scale(inv(u, v), mul(a, b)))
W = add(*(abs2(x) for x in ext.values()))
z = list(X.values())


def pair(i, j):
    return z[E.index((i, j))]


Wpair = scale(
    4,
    add(
        *(
            abs2(
                add(
                    mul(pair(a, b), pair(c, d)),
                    mul(pair(a, c), pair(b, d)),
                    mul(pair(a, d), pair(b, c)),
                )
            )
            for a, b, c, d in choose(range(5), 4)
        )
    ),
)
assert Wpair == W
assert tsq(Q) == add(W, scale(2, tsq(T)), scale(-2, mul(N, N)))
print("Exact complex polynomial check: 10 pair coordinates in 210 determinants.")
print("One- and two-particle Gram matrices of sizes 10 and 45, traces 4N and 6N.")
print("tr(T^2) = 2 sum d_i^2; exterior norm equals 4 sum |haf|^2.")
print("tr(Gamma_2^2) = W + 2 tr(T^2) - 2 N^2. All coefficients agree.")
