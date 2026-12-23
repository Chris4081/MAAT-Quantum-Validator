"""Independent integer check. No fitting, tolerance, third-party code or Lean imports."""

from collections import Counter
from itertools import permutations, combinations, combinations_with_replacement
from fractions import Fraction
from pathlib import Path
import math
import json

if not __debug__:
    raise SystemExit("Run with Python assertions enabled.")
P = Path(__file__).resolve().parent
terms, mult = json.loads((P / "sharp.json").read_text())
edges = list(combinations(range(5), 2))


def edge(i, j):
    return edges.index(tuple(sorted((i, j))))


def product(a, b):
    z = Counter()
    for i, c in a.items():
        for j, d in b.items():
            z[tuple(sorted(i + j))] += c * d
    return z


def combine(*terms):
    z = Counter()
    for factor, f in terms:
        for i, c in f.items():
            z[i] += factor * c
    return {i: c for i, c in z.items() if c}


def sq(a):
    return product(a, a)


def add(*a):
    return combine(*[(1, f) for f in a])


def mono(i):
    return {(i,): 1}


y = [sq(mono(i)) for i in range(10)]
N = add(*y)
D = add(*(sq(add(*(y[i] for i, v in enumerate(edges) if j in v))) for j in range(5)))
H = []
for omit in range(5):
    a, b, c, d = sorted(set(range(5)) - {omit})
    H.append(
        add(
            *(
                product(mono(edge(a, j)), mono(edge(k, last)))
                for j, k, last in [(b, c, d), (c, d, b), (d, b, c)]
            )
        )
    )
W = combine(*[(4, sq(h)) for h in H])


def parity(q):
    return sum(1 << j for j in range(5) if sum(j in edges[i] for i in q) % 2)


qs = [
    list(q for q in combinations_with_replacement(range(10), 4) if parity(q) == m)
    for m in [0, 3, 15]
]


def kind(x):
    if len(set(x)) == 1:
        return 0
    if len(set(x)) == 4:
        return 3
    assert len(set(x)) == 2
    return 1 if set(edges[x[0]]) & set(edges[x[2]]) else 2


assert len(mult) == 4 and all(block in (0, 1, 2) for block, _, _ in terms)
weights = [Fraction(w) for _, _, w in terms]
assert len(weights) == 28 and all(w > 0 for w in weights) and weights[0] == 1
mu = list(map(Fraction, mult))
q = math.lcm(*(w.denominator for w in weights + mu))
T = {x: int(q * mu[kind(x)]) for x in qs[0]}
left = combine(
    (q, product(combine((31, sq(N)), (-27, W)), sq(N))),
    (-1, product(combine((27, D), (-28, sq(N))), T)),
)
right = Counter()
for j, ((m, c, _), w) in enumerate(zip(terms, weights)):
    assert len(c) == len(qs[m])
    R = {i: z for i, z in zip(qs[m], c) if z}
    if j == 0:
        assert R == product(combine((18, y[0]), (-1, N)), combine((2, y[0]), (-1, N)))
    assert all(sum(a * 3 ** i.count(k) for i, a in R.items()) == 0 for k in range(10))
    for i, z in sq(R).items():
        right[i] += z * int(w * q)
# Average the actual squared forms over the 120 labelings, coefficient by coefficient.
expanded = Counter()
for perm in permutations(range(5)):
    g = [edge(perm[i], perm[j]) for i, j in edges]
    for term, a in right.items():
        expanded[tuple(sorted(g[i] for i in term))] += a
assert all(expanded[t] == 120 * left.get(t, 0) for t in set(expanded) | set(left))
assert (
    len([t for t in combinations_with_replacement(range(10), 8) if parity(t) == 0])
    == 1690
)
print(
    "OK: 120 permutations, 28 positive rational weights, 1690 admissible monomials, zero residual."
)
print("Integer denominator", q, "multipliers", *(int(c * q) for c in mu))
print("All squares vanish on every one of the ten heavy-edge witnesses.")
# Independent enumeration by degrees, direct three-step walk matrix and connectedness.
counts = Counter()
for g in range(1024):
    A = [[0 if i == j else (g >> edge(i, j)) & 1 for j in range(5)] for i in range(5)]
    ds = tuple(sorted(map(sum, A)))
    if any(
        not A[i][j]
        and sum(A[i][u] * A[u][v] * A[v][j] for u in range(5) for v in range(5))
        for i, j in edges
    ):
        counts["path"] += 1
    elif ds[0] == 0:
        counts["isolated"] += 1
    else:
        reached = {0}
        for _ in range(4):
            reached |= {j for i in reached for j in range(5) if A[i][j]}
        if len(reached) < 5:
            counts["disconnected"] += 1
        else:
            counts[
                {
                    (1, 1, 1, 1, 4): "star",
                    (2, 2, 2, 3, 3): "2x3",
                    (4, 4, 4, 4, 4): "complete",
                }[ds]
            ] += 1
assert counts == dict(
    path=862, isolated=106, disconnected=40, star=5, **{"2x3": 10}, complete=1
)
print("Independent graph count:", dict(counts))
