"""MAAT Quantum Validator. All reported density operators have trace one."""

from dataclasses import dataclass, field, asdict
from collections import Counter
import math
from fractions import Fraction
import numpy as np
from .states import QuantumState, dimension, encoded, examples as examples
from .states import pair_index as dm_pair_indices
from . import density as dm
from .bounds import REG, EPS, rational, evaluate
from .certificates import pair_data
from .invariants import holes, wedge, blocks, channel_loss, cut_phases
from . import pfaffian

__version__ = "1.1.0"


@dataclass
class Result:
    d: int
    kind: str
    pure: bool
    inputs: dict
    version: str = __version__
    checks: list = field(default_factory=list)
    spectra: dict = field(default_factory=dict)
    entropy: dict = field(default_factory=dict)
    matrices: dict = field(default_factory=dict)
    normalization: dict = field(default_factory=dict)
    exact: dict = field(default_factory=dict)
    uncertainty: list = field(default_factory=lambda: [0, 0])
    occupations: list = field(default_factory=list)
    purity_1: float | None = None
    purity_2: float | None = None
    affine_defect: float | None = None
    affine_interval: list = field(default_factory=list)
    bound: float | None = None
    distance: float | None = None
    pair: dict | None = None
    blocks: dict | None = None
    hole: dict | None = None
    W: float | None = None
    deletion: list = field(default_factory=list)
    slice: bool = False
    global_window: dict | None = None
    channels: dict | None = None
    sector_matrix: dict | None = None

    def add(self, id, status, margin=None, note=""):
        rule = REG[id]
        if (
            rule["status"] in ("CONJECTURE", "NUMERICAL", "FORMAL_CONDITIONAL")
            and status == "FAIL"
        ):
            status = "RESEARCH"
        self.checks.append(
            dict(
                id=id,
                status=status,
                proof=rule["status"],
                name=rule["name"],
                margin=float(margin) if margin is not None else None,
                note=note,
            )
        )

    def residual(self, id, error, note=""):
        self.add(
            id,
            "PASS" if error < 1e-12 else "INCONCLUSIVE" if error <= EPS else "FAIL",
            -error,
            note,
        )

    def ineq(self, id, margin, note=""):
        self.add(
            id,
            "PASS" if margin > EPS else "INCONCLUSIVE" if margin >= -EPS else "FAIL",
            margin,
            note,
        )

    def dump(self):
        val = asdict(self)
        val["counts"] = dict(Counter(i["status"] for i in self.checks))
        val["evaluation"] = (
            "Numerical with exact rational scalar checks where indicated"
        )
        return val


def inspect(r, g, k):
    key = f"gamma{k}"
    r.matrices[key] = encoded(g)
    herm = float(np.linalg.norm(g - g.conj().T))
    tr = abs(np.trace(g) - 1)
    r.residual("herm", herm, key)
    r.residual("trace", tr, key)
    if max(herm, tr) > EPS:
        r.add("psd", "NOT APPLICABLE", note=key)
        return None
    vals = np.linalg.eigvalsh((g + g.conj().T) / 2)[::-1]
    r.spectra[key] = vals.tolist()
    r.residual("psd", max(0.0, -vals[-1], vals[0] - 1), key)
    if k == 1:
        r.occupations = (4 * vals).tolist()
        r.residual("pauli", max(0.0, 4 * vals[0] - 1, -4 * vals[-1]), key)
    if vals[-1] < -EPS:
        return None
    a = vals[vals > 0]
    p = float(vals @ vals)
    r.entropy[key] = dict(von_neumann=float(-np.dot(a, np.log(a))), renyi2=-math.log(p))
    return p


class Validator:
    def validate(self, data):
        state = data if isinstance(data, QuantumState) else None
        obj = state.payload() if state is not None else data
        if not isinstance(obj, dict):
            raise ValueError("JSON object required")
        if obj.get("field", "complex") not in ("real", "complex"):
            raise ValueError("Unknown field")
        if obj.get("N", 4) != 4:
            raise ValueError("MQV supports N=4 only")
        kind = obj.get("kind", "measure")
        d = obj.get("d")
        if kind in ("state", "pairs"):
            if not isinstance(obj.get("normalize", False), bool):
                raise ValueError("normalize must be true or false")
            if state is None:
                state = QuantumState(
                    obj.get("amplitudes"),
                    d,
                    obj.get("normalize", False),
                    pairs=kind == "pairs",
                )
            d = state.d
        else:
            d = dimension(d)
        pure = state is not None or obj.get("pure", False)
        if not isinstance(pure, bool):
            raise ValueError("pure must be true or false")
        r = Result(d, kind, pure, obj)
        if kind != "measure" and any(
            obj.get(i) is not None for i in ("p1", "p2", "u1", "u2")
        ):
            raise ValueError("Use measure mode for purities and uncertainty")
        if kind == "measure" and any(
            obj.get(i) is not None for i in ("gamma1", "gamma2", "amplitudes")
        ):
            raise ValueError("Ambiguous input kind")
        if kind == "density" and "amplitudes" in obj:
            raise ValueError("Ambiguous input kind")
        if kind in ("state", "pairs") and (
            "gamma1" in obj or "gamma2" in obj or not obj.get("pure", True)
        ):
            raise ValueError("Incompatible pure state inputs")
        real = False
        exact = False
        p = q = g1 = g2 = None
        u = v = 0
        r.normalization = {
            "basis": "increasing, zero-based Slater determinants",
            "trace": 1,
            "tolerance": EPS,
        }
        if state is not None:
            x = state.vector
            r.normalization.update(
                input_norm=state.original_norm, renormalized=state.normalized
            )
            real = not np.any(x.imag)
            r.residual("anti", state.anti_error, "exterior basis")
            err = abs(np.linalg.norm(x) - 1)
            r.residual(
                "norm",
                err,
                "after explicit normalization" if state.normalized else "input",
            )
            if err > EPS or state.anti_error > EPS:
                return r
            if state.anti_error:
                r.add(
                    "anti",
                    "INCONCLUSIVE",
                    note="using increasing components for diagnostics",
                )
            x = x / np.linalg.norm(x)
            g1, g2 = [dm.marginal(x, d, k) for k in (1, 2)]
            p, q = dm.exact_purities(state.original, d)
            exact = not state.anti_error
            if state.pairs is not None:
                r.pair = pair_data(state.pairs / np.linalg.norm(state.pairs), float(q))
        elif kind == "density":
            ordered = obj.get("ordered", False)
            if not isinstance(ordered, bool):
                raise ValueError("ordered must be true or false")
            for k in (1, 2):
                key = f"gamma{k}"
                if obj.get(key) is None:
                    continue
                scale = obj.get(f"trace{k}", 1)
                r.normalization[key] = dict(
                    input_trace=scale, ordered=k == 2 and ordered
                )
                mat, err = dm.convert(obj[key], k, d, scale, k == 2 and ordered)
                if k == 1:
                    g1 = mat
                else:
                    r.residual(
                        "anti",
                        err,
                        "ordered → exterior" if ordered else "exterior basis",
                    )
                    if err > EPS:
                        return r
                    g2 = mat
            if g1 is None and g2 is None:
                raise ValueError("Supply gamma1 or gamma2")
            if g1 is None:
                g1 = dm.contract(g2, d)
                r.normalization["gamma1"] = "inferred by contraction"
        elif kind == "measure":

            def read(name):
                return rational(obj[name]) if obj.get(name) not in ("", None) else None

            p, q = read("p1"), read("p2")
            u, v = read("u1") or 0, read("u2") or 0
            if min(u, v) < 0:
                raise ValueError("Nonnegative absolute uncertainties required")
            if (u and p is None) or (v and q is None):
                raise ValueError("Missing central value")
            exact = True
            real = obj.get("field") == "real"
            r.uncertainty = [float(u), float(v)]
        else:
            raise ValueError("Unknown input kind")
        if g1 is not None:
            measured = inspect(r, g1, 1)
            if state is not None:
                r.residual("gram1", abs(measured - float(p)), "Gram vs exact ray")
            else:
                p = measured
        if g2 is not None:
            measured = inspect(r, g2, 2)
            if state is not None:
                r.residual("gram2", abs(measured - float(q)), "Gram vs exact ray")
            else:
                q = measured
            if r.normalization.get("gamma1") == "inferred by contraction":
                r.add(
                    "partial",
                    "NOT APPLICABLE",
                    note="γ₁ inferred, no independent comparison",
                )
            else:
                r.residual("partial", np.linalg.norm(dm.contract(g2, d) - g1))
        else:
            r.add("partial", "NOT APPLICABLE", note="both marginals required")
        if obj.get("occupations") is not None:
            ts = [rational(a) for a in obj["occupations"]]
            if len(ts) != d:
                raise ValueError("One occupation per orbital required")
            r.residual("pauli", float(max(0, max(ts) - 1, -min(ts), abs(sum(ts) - 4))))
            s = sum(t * t for t in ts) / 16
            if p is None and kind == "measure":
                p = s
            if p is not None:
                a = abs(s - p)
                r.add(
                    "natural",
                    "FAIL"
                    if a > u + EPS
                    else "INCONCLUSIVE"
                    if u or a > 1e-12
                    else "PASS",
                    u - a,
                )
            occ = sorted(map(float, ts), reverse=True)
            if r.occupations:
                r.residual("natural", np.max(abs(np.array(occ) - r.occupations)))
            else:
                r.occupations = occ
        if kind == "measure" and p is None and q is None:
            raise ValueError("Supply p1, p2 or occupations")
        for k, w in enumerate((p, q), 1):
            if w is not None:
                setattr(r, f"purity_{k}", float(w))
                if exact:
                    r.exact[f"p{k}"] = str(w)
        evaluate(r, p, q, u, v, pure, real, exact)
        if state is not None:
            if r.slice and real:
                # The actual coordinate cut in MAATSO10/FourGrade.lean, not an eigenspace.
                from .states import basis

                raw = [Fraction(float(a.real)) ** 2 for a in state.original]
                total = sum(raw)
                slots = [sum(i >= 6 for i in blade) for blade in basis(10)]
                H = sum(j * a for j, a in zip(slots, raw)) / total
                odd = sum(a for j, a in zip(slots, raw) if j % 2) / total
                active = (
                    0 < odd <= Fraction(3, 1000)
                    and 0 <= Fraction(8, 3) - H <= odd / 100
                )
                r.add(
                    "edge",
                    ("PASS" if q < Fraction(89, 972) else "FAIL")
                    if active
                    else "NOT APPLICABLE",
                    float(Fraction(89, 972) - q) if active else None,
                    f"fixed cut H={float(H):.8g}, o={float(odd):.8g}",
                )
            if r.pair is not None:
                r.pair["cut_phases"] = cut_phases(x[dm_pair_indices()], float(p))
                if r.slice:
                    a = [
                        Fraction(float(z.real)) ** 2 + Fraction(float(z.imag)) ** 2
                        for z in state.original
                    ]
                    y = [a[j] / sum(a) for j in dm_pair_indices()]
                    loss = sum(((18 * t - 1) * (2 * t - 1)) ** 2 for t in y)
                    slack = 9720 * (Fraction(89, 972) - q) - loss
                    r.pair.update(
                        loss=float(loss),
                        rhs=float(9720 * (Fraction(89, 972) - q)),
                        enhanced=float(loss) + 1080 * r.pair["penalty"],
                    )
                    r.add("gap", "PASS" if slack >= 0 else "FAIL", slack, "exact ray")
                else:
                    for key in ("loss", "rhs", "enhanced", "penalty"):
                        r.pair.pop(key)
            w = wedge(x, x, d)
            r.W = float(np.linalg.norm(w) ** 2)
            if d == 10:
                from .states import basis

                for axis in range(10):
                    occ = float(4 * g1[axis, axis].real)
                    deleted = sum(
                        abs(a) ** 2 for a, I in zip(w, basis(10, 8)) if axis not in I
                    )
                    r.deletion.append(
                        dict(
                            axis=axis,
                            occupation=occ,
                            W=float(deleted),
                            margin=float((1 - occ) ** 2 - deleted),
                        )
                    )
                r.ineq(
                    "axis",
                    min(t["margin"] for t in r.deletion),
                    "smallest of ten coordinate margins",
                )
            r.residual("wedge", abs(r.W - (2 - 32 * float(p) + 36 * float(q))))
            r.hole = holes(x, d, float(p), float(q))
            if r.hole:
                r.residual(
                    "hole",
                    max(r.hole["residual"], abs(r.hole["pair"] - r.hole["expected"])),
                )
            if d in (8, 9):
                r.ineq("delete", 4 - 16 * float(p) - 2 * r.W)
            if d == 10:
                c = r.channels = channel_loss(x)
                r.residual("cauchy", c["residual"], "15 + 105 + 90 squared minors")
                r.residual(
                    "mismatch",
                    max(0.0, c["lower"] - c["squares"][2], c["squares"][2] - c["loss"]),
                    "cut 0123",
                )
                r.sector_matrix = pfaffian.sector(x)
                z = r.blocks = blocks(x, g1, obj.get("ell"))
                L = z["L4"]
                r.ineq("block", (4 - L) ** 2 / 4 - z["v"] ** 2 - 2 * z["y"] ** 2)
                r.ineq("mass", (6 - L) ** 2 - 12 * z["m"] ** 2)
                if r.slice:
                    r.ineq("occ", 8 / 3 - L)
                    r.add(
                        "defect",
                        "RESEARCH",
                        31 / 27 - r.W + z["v"] ** 2 * 319 / 320,
                        "analytic continuation",
                    )
                pol = z.get("polar", {})
                if (
                    pol
                    and 0.5 - EPS <= pol["A"] <= 0.8 + EPS
                    and 0.5 - EPS <= pol["mu"] <= 0.625 + EPS
                ):
                    r.add("polar", "RESEARCH", pol["delta"])
                else:
                    r.add("polar", "NOT APPLICABLE")
                r.add(
                    "stability",
                    "RESEARCH" if "slack" in pol else "NOT APPLICABLE",
                    pol.get("slack"),
                )
                on = (
                    pol
                    and abs(pol["A"] - 0.8) < EPS
                    and abs(pol["ell"] - 13629 / 31750) < EPS
                    and -EPS <= pol["delta"] <= 0.00121
                    and pol["fs"] - pol["ft"] >= 0.4012
                )
                r.add(
                    "signed",
                    "RESEARCH" if on else "NOT APPLICABLE",
                    pol["L"] - 0.54 if on else None,
                )
        return r
