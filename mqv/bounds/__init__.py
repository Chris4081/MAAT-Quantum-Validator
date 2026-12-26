from fractions import Fraction as Q
import math, json
from importlib.resources import files

REG = {
    x["id"]: x
    for x in json.loads(
        files(__package__).joinpath("registry.json").read_text(encoding="utf-8")
    )
}
TARGET = Q(7, 54)
PAIR = Q(89, 972)
EPS = 1e-10
LOW = {
    4: Q(1, 4),
    5: Q(1, 4),
    6: Q(1, 6),
    7: Q(1, 7),
    8: Q(1, 8),
    9: Q(1, 9),
    10: Q(1, 10),
}


def ceiling(d, p):
    if d < 8:
        return (32 * p - 2) / 36
    if d == 9 and p < 1 / 8:
        return (32 * p - 2 + (5 + math.sqrt(max(0, 1152 * p - 128))) ** 2 / 81) / 36
    if d < 10:
        return 2 * p / 3
    return (1 + 20 * p) / 36


def ratio(a):
    if "/" in a:
        x, y = a.split("/")
        return Q(x) / Q(y)
    return Q(a)


def rational(v):
    if isinstance(v, bool) or len(str(v)) > 80:
        raise ValueError("Invalid scalar")
    import re

    if any(abs(int(i)) > 300 for i in re.findall(r"[Ee]([+-]?\d+)", str(v))):
        raise ValueError("Exponent too large")
    q = ratio(str(v))
    if abs(q) > 1000:
        raise ValueError("Measurement out of range")
    return q


def evaluate(result, p, q, u, v, pure, real, exact):
    check = result.add
    d = result.d
    low = LOW[d] if pure else Q(1, d)
    hi = Q(1, 4)
    if p is None:
        check("one", "NOT APPLICABLE")
    else:
        delta = min(p - low, hi - p)
        if p + u < low - EPS or p - u > hi + EPS:
            state = "FAIL"
        elif p - u < low or p + u > hi:
            state = "INCONCLUSIVE"
        else:
            state = "PASS"
        check("one", state, delta, f"{low} ≤ p₁ ≤ 1/4")
    if q is None:
        check("two", "NOT APPLICABLE")
    else:
        lo = Q(1, math.comb(d, 2))
        decision = (
            "FAIL"
            if q + v < lo - EPS or q - v > Q(1, 6) + EPS
            else "INCONCLUSIVE"
            if q - v < lo or q + v > Q(1, 6)
            else "PASS"
        )
        check("two", decision, min(q - lo, Q(1, 6) - q))
    if not pure or p is None or q is None or p + u < low - EPS or p - u > hi + EPS:
        for i in ["aff", "pair", "global", "target", "fresh", "conjecture"]:
            check(i, "NOT APPLICABLE", note="pure + p₁ + p₂ required in domain")
        return
    l, h = max(low, min(hi, p - u)), min(hi, max(low, p + u))
    result.bound = ceiling(d, max(float(low), min(float(hi), float(p))))
    result.distance = result.bound - float(q)

    def decide(a, b, eq=False):
        if b < -EPS or (eq and a > EPS):
            return "FAIL"
        if a < 0 or (eq and b > 0):
            return "INCONCLUSIVE"
        if not exact and (abs(a) < EPS or abs(b) < EPS):
            return "INCONCLUSIVE"
        return "PASS"

    if d >= 8:
        check(
            "wpos",
            decide(36 * (q - v) - 32 * h + 2, 36 * (q + v) - 32 * l + 2),
            36 * q - 32 * p + 2,
        )
    if d == 10:
        val = 1 + 20 * p - 36 * q
        result.affine_defect = float(val)
        result.affine_interval = [
            float(1 + 20 * l - 36 * (q + v)),
            float(1 + 20 * h - 36 * (q - v)),
        ]
        check(
            "affR" if real else "aff",
            decide(1 + 20 * l - 36 * (q + v), 1 + 20 * h - 36 * (q - v)),
            val,
            "D = 1+20p₁−36p₂",
        )
        if exact and not u and not v and val == 0:
            end = p in (Q(1, 10), Q(1, 4))
            check(
                "eq" if real else "eqC",
                "PASS" if end else "FAIL",
                note=("Slater" if p == hi else "Yang") + " endpoint only"
                if end
                else "interior equality impossible",
            )
        elif result.affine_interval[0] <= EPS and result.affine_interval[1] >= -EPS:
            check(
                "eq" if real else "eqC", "INCONCLUSIVE", note="exact equality required"
            )
    else:
        key = "small" if d < 8 else "nine" if d == 9 and l < Q(1, 8) else "eight"
        a, b = ceiling(d, l) - (q + v), ceiling(d, h) - (q - v)
        decision = decide(a, b, d < 8)
        if d == 9 and l < Q(1, 8):
            # At the square-root endpoint a small p₁ error is amplified.
            if decision == "FAIL" and ceiling(d, min(hi, h + EPS)) - (q - v) >= -EPS:
                decision = "INCONCLUSIVE"
            if decision == "PASS" and abs(a) < EPS and isinstance(a, float):
                decision = "INCONCLUSIVE"
            if h > Q(1, 8):
                check("eight", decision, result.distance, "joint envelope across 1/8")
        check(
            key,
            decision,
            result.distance,
            "joint envelope across 1/8"
            if d == 9 and l < Q(1, 8) < h
            else "piecewise envelope"
            if d >= 8
            else "equality required",
        )
        check("aff", "NOT APPLICABLE", note="using dimension-specific theorem")
        return
    locked = exact and p == TARGET and not u
    near = abs(float(p - TARGET)) <= float(u) + EPS
    if not locked:
        for i in ["pair", "global", "target", "fresh", "conjecture"]:
            check(
                i,
                "INCONCLUSIVE" if near else "NOT APPLICABLE",
                note="exact p₁ = 7/54 required",
            )
        return
    result.slice = True
    for i, r in REG.items():
        if "cap" not in r:
            continue
        if r["field"] == "ℝ" and not real:
            check(i, "NOT APPLICABLE", note="real coordinates required")
            continue
        a = ratio(r["cap"]) - q
        if r["status"] == "FORMAL_CONDITIONAL":
            check(i, "RESEARCH", a, "additional geometric inputs required")
        else:
            # Here p and q are rational. The endpoint is excluded, even when
            # it is the lower end of an uncertainty interval.
            state = "PASS" if a > v else "FAIL" if a + v <= 0 else "INCONCLUSIVE"
            check(i, state, a, "strict")
            if i == "global":
                result.global_window = dict(
                    score=float(972 * q),
                    interval=[float(972 * (q - v)), float(972 * (q + v))],
                    upper=float(972 * ratio(r["cap"])),
                    margin=float(972 * a),
                    strict=True,
                    status=state,
                    theorem=r["theorem"],
                )
    check("conjecture", "RESEARCH", PAIR - q, "open in the unrestricted space")
    if result.pair is None:
        check("pair", "NOT APPLICABLE", note="requires ten explicit paired amplitudes")
        check("gap", "NOT APPLICABLE")
    else:
        check("pair", decide(PAIR - q - v, PAIR - q + v), PAIR - q)
        result.ineq("phase", result.pair["rhs"] - result.pair["enhanced"])
        if q == PAIR:
            from ..certificates import orbit_phase_error

            result.residual(
                "phases",
                orbit_phase_error(result.pair["amplitudes"]),
                "phase and weight residual",
            )
            spectrum = sorted([25] + [9] * 5 + [1] * 38 + [0], reverse=True)
            error = max(
                abs(108 * a - b) for a, b in zip(result.spectra["gamma2"], spectrum)
            )
            result.residual("spec", error)
        else:
            check("spec", "NOT APPLICABLE")
            check("phases", "NOT APPLICABLE")
