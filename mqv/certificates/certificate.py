"""Write the short readable version of the sum of squares in sharp.json."""

import json
from itertools import combinations as choose, combinations_with_replacement as power
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with Python assertions enabled.")
terms, mu = json.loads(Path(__file__).with_name("sharp.json").read_text())
edges = list(choose(range(5), 2))


def parity(q):
    a = 0
    for i in q:
        for j in edges[i]:
            a ^= 1 << j
    return a


def expr(mask, v):
    words = [t for t in power(range(10), 4) if parity(t) == mask]
    assert len(v) == len(words)
    s = ""
    for coeff, word in zip(v, words):
        if not coeff:
            continue
        prefix = (" - " if coeff < 0 else " + ") if s else ("-" if coeff < 0 else "")
        s += (
            prefix
            + ("" if abs(coeff) == 1 else str(abs(coeff)) + "*")
            + "m"
            + "".join(str(i) for i in word)
        )
    return s


print("mABCD = x_A x_B x_C x_D. Edge order:", " ".join(f"{a}{b}" for a, b in edges))
print(
    "T on each orbit (monomial summed once): x_i^4, adjacent x_i^2 x_j^2, disjoint x_i^2 x_j^2, cycles"
)
for a in mu:
    print(a)
for i, (k, v, c) in enumerate(terms):
    print(f"\nweight[{i}] = {c}")
    print(
        f"R[{i}] = " + (expr([0, 3, 15][k], v) if i else "(18*x_0^2 - N)*(2*x_0^2 - N)")
    )
