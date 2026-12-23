import itertools, math
import numpy as np
import pytest
from mqv import QuantumState, Validator, examples
from mqv.states import array, basis
from mqv.density import marginal, purity
from mqv.invariants import wedge, polar
from mqv.optimization import unit, value_grad

validate = Validator().validate
ex = examples()


def status(r, i):
    return next(t["status"] for t in r.checks if t["id"] == i)


def independent(x, d):
    # First-quantized tensor, independent of routing(), flatten(), sign(), E.
    A = np.zeros((d,) * 4, complex)
    for indices, val in zip(itertools.combinations(range(d), 4), x):
        for perm in itertools.permutations(indices):
            parity = sum(a > b for a, b in itertools.combinations(perm, 2))
            A[perm] = val * (-1) ** parity / math.sqrt(24)
    one = A.reshape(d, -1)
    two = A.reshape(d * d, -1)
    return A, one @ one.conj().T, two @ two.conj().T


@pytest.mark.parametrize(
    "name,p1,p2",
    [
        ("slater", "1/4", "1/6"),
        ("yang", "1/10", "1/12"),
        ("extremal", "7/54", "89/972"),
        ("comparison", "7/54", "65/972"),
        ("random", None, None),
    ],
)
def test_reference(name, p1, p2):
    data = ex[name]
    r = validate(data)
    if p1:
        assert r.exact == {"p1": p1, "p2": p2}
    state = QuantumState(data["amplitudes"], 10, True, pairs=data["kind"] == "pairs")
    A, g, h = independent(state.vector, 10)
    np.testing.assert_allclose(array(r.matrices["gamma1"]), g, atol=1e-14)
    # Unordered entries are twice the increasing ordered entries.
    ids = [10 * i + j for i in range(10) for j in range(i + 1, 10)]
    np.testing.assert_allclose(
        array(r.matrices["gamma2"]), 2 * h[np.ix_(ids, ids)], atol=1e-14
    )
    assert purity(h) == pytest.approx(r.purity_2)
    assert "FAIL" not in r.dump()["counts"]
    if name == "extremal":
        assert status(r, "pair") == status(r, "gap") == status(r, "spec") == "PASS"
        assert r.W == pytest.approx(31 / 27)


@pytest.mark.parametrize("d", range(4, 11))
@pytest.mark.parametrize("cx", [False, True])
def test_rotations_holes_partial(d, cx):
    rng = np.random.default_rng(98 + d)
    draw = lambda n: rng.normal(size=n) + 1j * rng.normal(size=n) * cx
    s = QuantumState(draw(math.comb(d, 4)), d, True)
    U, _ = np.linalg.qr(draw((d, d)))
    a, b = validate(s), validate(s.rotated(U))
    assert abs(a.purity_1 - b.purity_1) < 3e-14 and abs(a.purity_2 - b.purity_2) < 3e-14
    np.testing.assert_allclose(
        U @ array(a.matrices["gamma1"]) @ U.conj().T,
        array(b.matrices["gamma1"]),
        atol=1e-13,
    )
    for z in [a, b]:
        assert "FAIL" not in z.dump()["counts"]
        assert status(z, "partial") == "PASS"
        if d >= 6:
            assert status(z, "hole") == "PASS"
        if d < 8:
            assert abs(z.distance) < 1e-14


@pytest.mark.parametrize("t", [0, 0.12, 0.3, 4 / 9])
def test_ninth_branch(t):
    x = np.zeros(126)
    for I in [(0, 2, 4, 6), (1, 3, 5, 7)]:
        x[basis(9).index(I)] = math.sqrt((1 - t) / 2)
    for i in range(8):
        I = tuple(sorted([i, (i + 1) % 8, (i + 3) % 8, 8]))
        x[basis(9).index(I)] = math.sqrt(t / 8)
    r = validate(QuantumState(x, 9))
    assert abs(r.distance) < 1e-12
    if t == 4 / 9:
        assert r.purity_2 == pytest.approx(151 / 2916)
    assert "FAIL" not in r.dump()["counts"]


@pytest.mark.parametrize("d", [8, 9])
def test_straight(d):
    x = np.zeros(math.comb(d, 4))
    x[0] = 1
    x[basis(d).index((4, 5, 6, 7))] = 2
    r = validate(QuantumState(x, d, True))
    assert r.purity_2 == pytest.approx(2 * r.purity_1 / 3)
    assert (
        status(validate(dict(d=d, p1="7/54", p2="89/972", pure=True)), "eight")
        == "FAIL"
    )


def test_ordered_anti():
    x = QuantumState.five_pair_extremal()
    A, g, h = independent(x.vector, 10)
    assert abs(validate(QuantumState(A, 10, True)).purity_2 - 89 / 972) < 1e-14
    A[0, 0, 0, 0] = 1
    assert status(validate(QuantumState(A * 1e-14, 10, True)), "anti") == "FAIL"
    for k in (1, 6, 12):
        data = dict(
            kind="density",
            d=10,
            gamma1=g * 4,
            trace1=4,
            gamma2=k * h,
            trace2=k,
            ordered=True,
            pure=True,
        )
        a = validate(data)
        assert abs(a.purity_2 - 89 / 972) < 1e-14
        assert status(a, "partial") == "PASS"
        assert not a.slice
        bad = validate(dict(data, trace2=12 if k == 1 else 1))
        assert status(bad, "trace") == "PASS" and bad.dump()["counts"]["FAIL"] > 0
    h[0, 0] = 0.01
    assert status(validate(dict(data, gamma2=h)), "anti") == "FAIL"


def test_contraction_independent_inputs():
    a, b = validate(ex["yang"]), validate(ex["slater"])
    r = validate(
        dict(
            kind="density",
            d=10,
            gamma1=a.matrices["gamma1"],
            gamma2=b.matrices["gamma2"],
        )
    )
    assert status(r, "partial") == "FAIL"
    r = validate(dict(kind="density", d=10, gamma2=a.matrices["gamma2"]))
    assert status(r, "partial") == "NOT APPLICABLE"
    assert r.purity_1 == pytest.approx(0.1)


def test_mixed():
    r = validate(ex["mixed"])
    assert r.purity_1 == pytest.approx(1 / 8) and r.purity_2 == pytest.approx(1 / 12)
    assert status(r, "partial") == "PASS" and status(r, "aff") == "NOT APPLICABLE"
    assert r.entropy["gamma2"]["von_neumann"] == pytest.approx(math.log(12))
    assert r.entropy["gamma1"]["renyi2"] == pytest.approx(math.log(8))
    # Mixture of two disjoint determinants on 8 orbitals, with two more empty.
    assert (
        status(validate(dict(ex["violation"], pure=False)), "aff") == "NOT APPLICABLE"
    )


def test_flags():
    r = validate(ex["invalid"])
    assert status(r, "psd") == status(r, "pauli") == "FAIL"
    assert r.purity_1 is None
    assert status(validate(ex["violation"]), "aff") == "FAIL"
    assert status(validate(ex["uncertain"]), "aff") == "INCONCLUSIVE"
    assert status(validate(ex["scalar"]), "conjecture") == "RESEARCH"
    r = validate(dict(ex["scalar"], p2="92/972"))
    assert status(r, "fresh") == "RESEARCH" and status(r, "pair") == "NOT APPLICABLE"
    assert "FAIL" not in r.dump()["counts"]
    assert status(validate(dict(ex["scalar"], p2="143/1458")), "upperC") == "FAIL"
    assert status(validate(dict(ex["scalar"], p1=7 / 54)), "fresh") == "INCONCLUSIVE"
    assert (
        status(validate(dict(ex["scalar"], p2=97 / 972 + 1e-14)), "aff")
        == "INCONCLUSIVE"
    )
    assert status(validate(dict(ex["violation"], u2="1/20")), "aff") == "INCONCLUSIVE"
    assert status(validate(dict(ex["scalar"], u1="1/1000")), "pair") == "INCONCLUSIVE"
    assert (
        status(validate(dict(d=10, occupations=[0.4] * 10, p1="1/4")), "natural")
        == "FAIL"
    )
    assert status(validate(dict(d=6, p2="1/5")), "two") == "FAIL"


def test_projection_and_phase():
    a, b = validate(ex["extremal"]), validate(ex["comparison"])
    assert a.matrices["gamma1"] == b.matrices["gamma1"]
    assert a.purity_2 - b.purity_2 == pytest.approx(2 / 81)
    z = [3j] + [1] * 9
    r = validate(QuantumState(z, 10, True, pairs=True))
    assert (
        r.slice
        and r.pair["penalty"] > 0
        and r.pair["enhanced"] <= r.pair["rhs"] + 1e-12
    )
    assert r.pair["W"] == pytest.approx(r.W)
    assert status(r, "pair") == "PASS"
    assert "enhanced" not in validate(ex["yang"]).pair
    a = validate(
        QuantumState.five_pair_extremal().rotated(
            np.linalg.qr(np.random.default_rng(3).normal(size=(10, 10)))[0]
        )
    )
    assert a.pair is None and not a.slice


@pytest.mark.parametrize("k", [1, 2])
def test_gradient(k):
    rng = np.random.default_rng(330)
    x, h = map(unit, rng.normal(size=(2, 210)) + 1j * rng.normal(size=(2, 210)))
    value, grad = value_grad(x, 10, k)
    step = 1e-5
    diff = (
        purity(marginal(x + step * h, 10, k)) - purity(marginal(x - step * h, 10, k))
    ) / (2 * step)
    assert abs(diff - np.vdot(grad, h).real) < 1e-8


def test_polar():
    rng = np.random.default_rng(109)
    for _ in range(16):
        J = unit(rng.normal(size=(4, 6)) + 1j * rng.normal(size=(4, 6)))
        F = unit(rng.normal(size=(4, 20)) + 1j * rng.normal(size=(4, 20)))
        a = polar(J, F)
        assert (
            a["delta"] >= -1e-12
            and 0 <= a["ft"] <= a["fs"]
            and a["fs"] + a["ft"] <= 1 + 1e-12
        )
        z = np.zeros(210, complex)
        z[[sum(t < 4 for t in b) == 1 for b in basis(10)]] = F.ravel()
        assert a["fs"] ** 2 + a["ft"] ** 2 == pytest.approx(
            np.linalg.norm(wedge(z, z)) ** 2
        )
        U = np.linalg.qr(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))[0]
        b = polar(U @ J, U @ F)
        for k in ("A", "L", "j", "fs", "ft", "delta"):
            assert abs(a[k] - b[k]) < 1e-12


@pytest.mark.parametrize(
    "bad",
    [
        dict(N=3, d=4, p1=1),
        dict(d=11, p1=0.2),
        dict(d=10, u1=-1, p1=0.25),
        dict(d=10, p1="NaN"),
        dict(d=10, p1="1e9999"),
        dict(d=9, pure="true", p1=".124"),
        dict(kind="density", d=6, gamma2=[[1]]),
        dict(kind="pairs", amplitudes=[0] * 10, normalize=True),
        dict(kind="state", d=10, amplitudes=[1]),
        dict(kind="state", amplitudes=[np.nan]),
    ],
)
def test_invalid(bad):
    with pytest.raises(ValueError):
        validate(bad)


def test_norm_and_nonhermitian():
    assert status(validate(dict(ex["yang"], normalize=False)), "norm") == "FAIL"
    g = np.eye(5) / 5 + 0j
    g[1, 2] = 0.04j
    assert status(validate(dict(kind="density", gamma1=g, d=5)), "herm") == "FAIL"


def test_affine_interior():
    bad = validate(dict(d=10, pure=True, p1="3/20", p2="1/9"))
    assert status(bad, "aff") == "PASS" and status(bad, "eqC") == "FAIL"
    limit = validate(dict(d=10, pure=True, p1="3/20", p2="1/9", u2="1/1000"))
    assert status(limit, "eqC") == "INCONCLUSIVE"
    assert status(validate(ex["yang"]), "eq") == "PASS"
    assert status(validate(ex["slater"]), "eq") == "PASS"


def test_exact_vertex_phases():
    u = np.array([1, 1j, -1j, -1, 1j])
    s = QuantumState(
        [u[i] * u[j] * (3 if (i, j) == (0, 1) else 1) for i, j in basis(5, 2)],
        10,
        True,
        pairs=True,
    )
    r = validate(s)
    assert status(r, "phases") == "PASS" and r.exact["p2"] == "89/972"
    assert status(r, "full13592") == "NOT APPLICABLE"
    assert "FAIL" not in r.dump()["counts"]


def test_axis_deletion():
    z = ex["random"]
    x = QuantumState(z["amplitudes"], 10, True)
    result = validate(x)
    for rec in result.deletion:
        y = x.vector.copy()
        y[[rec["axis"] in I for I in basis(10)]] = 0
        assert np.linalg.norm(wedge(y, y)) ** 2 == pytest.approx(rec["W"])
        assert rec["margin"] >= -1e-12
    assert sum(o["W"] for o in result.deletion) == pytest.approx(2 * result.W)


def test_interval_crossing():
    test = dict(p1="1/8", u1=".001", p2="1/12", d=9, pure=True)
    a = validate(test)
    assert status(a, "eight") == status(a, "nine") == "INCONCLUSIVE"
    assert status(validate(dict(test, p2="1/8")), "nine") == "FAIL"
    x = validate(dict(p1="1/9", p2="151/2916", d=9, pure=True))
    assert abs(x.distance) < 1e-12 and "FAIL" not in x.dump()["counts"]


def test_exclusion_logic():
    for name in ("scalar", "uncertain", "extremal", "invalid"):
        y = validate(ex[name])
        assert all(
            t["status"] != "FAIL"
            for t in y.checks
            if t["proof"] == "FORMAL_CONDITIONAL"
        )
    with pytest.raises(ValueError):
        validate(dict(ex["slater"], u2=1))
    with pytest.raises(ValueError):
        validate(dict(ex["mixed"], amplitudes=[1]))
