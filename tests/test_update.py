"""Numerical cross-checks independent of the recorded theorem types."""

from fractions import Fraction
from itertools import combinations
import math
import numpy as np
import pytest
from fastapi.testclient import TestClient
from backend.app import app
from mqv import QuantumState, Validator, examples
from mqv.density import marginal, purity
from mqv.invariants import wedge
from mqv.pfaffian import pfaffian, profile, samples
from mqv.states import array, basis

client = TestClient(app)
validate = Validator().validate


def check(r, key):
    return next(row for row in r.checks if row["id"] == key)


@pytest.mark.parametrize(
    ("q", "error", "status"),
    [
        ("89", "0", "PASS"),
        ("90", "0", "PASS"),
        ("90.698079999999", "0", "PASS"),
        ("90.69808", "0", "FAIL"),
        ("90.698080000001", "0", "FAIL"),
        ("90.69807", ".00001", "INCONCLUSIVE"),
        ("90.69809", ".00001", "FAIL"),
        ("90.69808", ".00001", "INCONCLUSIVE"),
        ("92", "0", "FAIL"),
    ],
)
def test_strict(q, error, status):
    r = validate(dict(examples()["scalar"], p2=q + "/972", u2=error + "/972"))
    assert r.global_window["status"] == status == check(r, "global")["status"]
    assert check(r, "global")["proof"] == "FORMAL_VERIFIED"
    assert check(r, "conjecture")["status"] == "RESEARCH"
    assert check(r, "pair")["status"] == "NOT APPLICABLE"
    assert r.global_window["margin"] == pytest.approx(
        float(Fraction("90.69808") - Fraction(q))
    )


@pytest.mark.parametrize(
    "changes",
    [
        dict(pure=False),
        dict(p1=7 / 54),
        dict(u1="1/1000"),
        dict(p1="1/8"),
        dict(d=9),
        dict(p2=None),
    ],
)
def test_no_slice(changes):
    r = validate(dict(examples()["limit"], **changes))
    assert r.global_window is None
    assert not any(
        c["id"] == "global" and c["status"] in ("PASS", "FAIL") for c in r.checks
    )


def test_seven_and_pair_status():
    r = validate(examples()["extremal"])
    assert r.global_window["score"] == pytest.approx(89)
    assert check(r, "target")["status"] == "PASS"
    assert check(r, "pair")["status"] == "PASS"
    assert not r.sector_matrix
    assert not validate(dict(d=10, kind="density", pure=True, **r.matrices)).slice


def test_phases_against_contraction():
    data = examples()["phases"]
    r = validate(data)
    # The binary64 approximation of the irrational coefficient is off the exact slice.
    assert not r.slice and r.global_window is None
    p = r.pair["cut_phases"]
    assert p["unchanged"] == 90
    assert p["first"] < p["start"] < p["joint"] < 89
    assert p["second"] < p["start"]
    assert p["best_single"] == pytest.approx(p["start"])
    x = QuantumState(data["amplitudes"], 10, True, pairs=True).vector

    def mask(cut):
        return np.array([len(cut.intersection(i)) % 2 == 0 for i in basis(10)])

    first = np.where(mask({0, 4, 5, 6}), 1j, 1)
    second = np.where(mask({2, 4, 5, 8}), -1j, 1)
    for label, phases in [
        ("start", 1),
        ("first", first),
        ("second", second),
        ("joint", first * second),
    ]:
        assert purity(marginal(x * phases, 10, 2)) * 972 == pytest.approx(
            p[label], abs=1e-11
        )
        assert np.allclose(marginal(x * phases, 10, 1), marginal(x, 10, 1), atol=1e-14)


def test_loss_on_dense_complex_form():
    r = validate(examples()["random"])
    x = array(r.inputs["amplitudes"])
    x /= np.linalg.norm(x)
    even = np.array([sum(j < 4 for j in c) % 2 == 0 for c in basis(10)])
    a, b = [wedge(x * k, x * k) for k in (even, ~even)]
    total = sum(
        abs(a[i] * b[j] - b[i] * a[j]) ** 2 for i, j in combinations(range(45), 2)
    )
    t = r.channels
    assert t["counts"] == [15, 105, 90]
    assert 0 < t["lower"] <= t["squares"][2] <= total
    assert total == pytest.approx(t["loss"], abs=1e-14)
    assert min(t["squares"]) > 0 and t["residual"] < 1e-14
    assert check(r, "cauchy")["status"] == check(r, "mismatch")["status"] == "PASS"
    s = r.sector_matrix
    f = array(s["F"])
    assert f.shape == (4, 20)
    assert s["mass"] == pytest.approx(np.linalg.norm(f) ** 2)
    assert np.array_equal(array(s["D"]).T, -array(s["D"]))
    result = profile(f, s["D"], normalize=True)
    assert result["maximum"] == pytest.approx(0.25)
    assert result["status"] == "CONSISTENT"


def test_matrix_controls():
    data = samples()
    for name, value in [("top", 0.5), ("complex", 0.5j), ("zero", 0)]:
        r = profile(**data[name])
        assert complex(r["pfaffian"]) == pytest.approx(value)
        assert r["maximum"] == pytest.approx(0.5)
        assert r["rank"] == 6 and r["detector_coordinates"] == 24
        assert r["min_angle"] == pytest.approx(math.pi / 6 if name == "zero" else 0)
    zero = profile(**data["zero"])
    assert zero["zero_slope_max"] == pytest.approx(8 / math.sqrt(27))
    assert zero["gradient_sq"] is None
    assert profile(**data["low"])["status"] == "LOW_NUMERICAL_RANK"
    assert profile(**data["low"])["maximum"] is None
    assert profile(np.eye(4) / 2, np.zeros((4, 4)))["status"] == "ZERO_MAP"
    arc = profile(**data["arc"])
    assert arc["gradient_sq"] == pytest.approx(arc["gradient_cap_sq"], abs=2e-14)
    m = np.array(
        [[0, 1 + 2j, 3, 7], [-1 - 2j, 0, 1, 5], [-3, -1, 0, 4], [-7, -5, -4, 0]]
    )
    assert pfaffian(m) == pytest.approx((1 + 2j) * 4 - 15 + 7)
    assert pfaffian(m[[1, 0, 2, 3]][:, [1, 0, 2, 3]]) == pytest.approx(-pfaffian(m))


@pytest.mark.parametrize("n", [2, 4, 6, 8, 10])
@pytest.mark.parametrize("complex_values", [False, True])
def test_rectangular(n, complex_values):
    rng = np.random.default_rng(10841 + n)
    m = n + 3

    def rand(size):
        return rng.normal(size=size) + (
            1j * rng.normal(size=size) if complex_values else 0
        )

    f = rand((n, m))
    f /= np.linalg.norm(f)
    d = rand((m, m))
    d -= d.T.copy()
    a = profile(f, d, target=0)
    assert a["status"] == "CONSISTENT"
    assert a["rank"] == m - 1
    assert complex(a["pfaffian"]) ** 2 == pytest.approx(
        np.linalg.det(2 * f @ d @ f.T), rel=1e-9, abs=1e-14
    )
    assert a["gradient_sq"] <= a["gradient_cap_sq"] + 1e-12

    # Finite differences of a determinant, independent of the Pfaffian derivative.
    def value(x):
        x = x / np.linalg.norm(x)
        return math.sqrt(abs(np.linalg.det(2 * x @ d @ x.T)))

    sq = 0
    for i, j in np.ndindex(f.shape):
        for phase in (1, 1j) if complex_values else (1,):
            h = np.zeros_like(f)
            h[i, j] = phase * 1e-6
            sq += ((value(f + h) - value(f - h)) / 2e-6) ** 2
    assert a["gradient_sq"] == pytest.approx(sq, rel=1e-6, abs=1e-10)


@pytest.mark.parametrize(
    "update",
    [
        {"F": [[1, 2]]},
        {"D": [[1, 2], [2, 1]]},
        {"D": [[0, 1], [1, 0]]},
        {"normalize": False},
        {"target": 1.1},
        {"F": np.zeros((4, 6)).tolist()},
        {"D": np.zeros((33, 33)).tolist()},
        {"D": [[0, "1j"], ["1j", 0]]},
        {"p1": 0.1},
    ],
)
def test_reject_matrix(update):
    r = client.post("/api/pfaffian", json=dict(samples()["top"], **update))
    assert r.status_code == 422


def test_profile_api():
    data = samples()["complex"]
    out = client.post("/api/pfaffian", json=data).json()
    assert out["inputs"] == data
    assert out["result"]["evaluation"] == "NUMERICAL"
    assert out["theorems"]["pfProfile"]["theorem"] == "FullPf.full_profile"
    assert out["result"]["pfaffian"] == "0.5j"


def test_third_pair_can_change_detector_dimension_without_changing_profile():
    data = samples()["top"]
    before = profile(**data)
    d = array(data["D"])
    d[4:, 4:] = 0
    after = profile(**dict(data, D=d))
    assert before["detector_coordinates"] == 24 and after["detector_coordinates"] == 16
    assert before["maximum"] == after["maximum"] == 0.5
    assert before["zero_slope_max"] == after["zero_slope_max"]


def test_complex_bilinear_and_rank_threshold():
    d = np.array([[0, 1j], [-1j, 0]])
    r = profile([[1j, 0], [0, 1]], d, normalize=True)
    assert complex(r["pfaffian"]) == pytest.approx(-1)
    tiny = np.kron(np.diag([1, 1e-14]), [[0, 1], [-1, 0]])
    r = profile(np.eye(4) / 2, tiny)
    assert r["level"] > 0 and r["maximum"] is None
    assert r["status"] == "LOW_NUMERICAL_RANK"
