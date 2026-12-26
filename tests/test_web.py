import io, json, time, subprocess, sys
from pathlib import Path
import numpy as np
import pytest
from pypdf import PdfReader
from fastapi.testclient import TestClient
from backend.app import app
from mqv import examples, Validator
from mqv.bounds import REG
from mqv.optimization import search, Halt, lean_vector

base = Path(__file__).resolve().parents[1]
c = TestClient(app)
sample = examples()


@pytest.mark.parametrize("name", sample)
def test_builtin(name):
    data = json.loads((base / "examples" / (name + ".json")).read_text())
    assert data == sample[name]
    r = c.post("/api/validate", json=data)
    assert r.status_code == 200
    obj = r.json()
    assert (
        obj["counts"].get("FAIL", 0) > 0
        if name in ("invalid", "violation", "limit")
        else "FAIL" not in obj["counts"]
    )
    for row in obj["checks"]:
        assert row["proof"] == REG[row["id"]]["status"]
        if row["proof"] in ("FORMAL_CONDITIONAL", "CONJECTURE", "NUMERICAL"):
            assert row["status"] != "FAIL"


def upload(name, data, target="state"):
    return c.post(
        "/api/import",
        params=dict(name=name, target=target),
        content=data,
        headers={"content-type": "application/octet-stream"},
    )


def test_inputs():
    assert (
        upload("p.csv", b"3,1,1,1,1,1,1,1,1,1", "pairs").json()["amplitudes"]
        == [3] + [1] * 9
    )
    a = upload("v.csv", b"N,d,pure,p1,p2\n4,10,true,7/54,89/972", "measure").json()
    assert Validator().validate(a).slice
    assert upload("z.json", b'["1j","-3-1j"]').json()["amplitudes"] == ["1j", "-3-1j"]
    f = io.BytesIO()
    np.save(f, np.array([1, 1j, 3 + 1j]))
    assert upload("z.npy", f.getvalue()).json()["amplitudes"] == [1, "1j", "3+1j"]
    f = io.BytesIO()
    np.savez_compressed(f, gamma1=np.eye(4) / 4, gamma2=np.eye(6) / 6)
    d = upload("g.npz", f.getvalue(), "gamma1").json()
    assert Validator().validate(dict(d, d=4)).purity_2 == pytest.approx(1 / 6)
    for multi in (True, False):
        f = io.BytesIO()
        (np.savez if multi else np.save)(f, np.array([{}], dtype=object))
        assert upload("v.npz" if multi else "v.npy", f.getvalue()).status_code == 422
    assert upload("x.csv", b"0" * 4000001).status_code == 413
    assert upload("x.npz", b"junk").status_code == 422
    assert c.post("/api/validate", json={"d": 33}).status_code == 422
    assert (
        c.post(
            "/api/validate",
            json=sample["yang"],
            headers={"Origin": "https://example.org"},
        ).status_code
        == 403
    )


@pytest.mark.parametrize("fmt", ["pdf", "md", "tex", "csv", "json"])
def test_report(fmt):
    d = sample["extremal"]
    r = c.post("/api/report/" + fmt, json=d)
    assert r.status_code == 200 and fmt in r.headers["content-disposition"]
    if fmt == "pdf":
        content = "\n".join(
            i.extract_text() for i in PdfReader(io.BytesIO(r.content)).pages
        )
    else:
        content = r.text
    for s in [
        "1.1.0",
        "amplitudes",
        "7/54",
        "89/972",
        "PairBox.Free.complex_max",
        "FORMAL_VERIFIED",
        "tolerance",
    ]:
        assert s in content
    if fmt == "json":
        assert upload("report.json", r.content).json() == d


def test_local_info():
    assert c.get("/").status_code == 200
    for p in c.get("/api/info").json()["papers"]:
        assert c.get("/papers/" + p).content.startswith(b"%PDF")
    catalog = c.get("/api/registry").json()
    assert len(catalog) == len(REG)
    core = c.get("/api/core").text
    for t in catalog:
        if t["status"] == "FORMAL_VERIFIED":
            assert (
                "'"
                + t["theorem"]
                + "' depends on axioms: [propext, Classical.choice, Quot.sound]"
                in core
            )
            assert t["statement"] and t["commit"] and t["module"] and t["axioms"]
    assert "sorryAx" not in core
    vals = c.post(
        "/api/compare", json=dict(left=sample["comparison"], right=sample["extremal"])
    ).json()
    assert vals["gamma1"] == 0 and vals["gamma2"] > 0


@pytest.mark.parametrize(
    "field,start",
    [
        ("real", "free"),
        ("complex", "rotated"),
        ("complex", "outside"),
        ("real", "paired"),
        ("complex", "random"),
    ],
)
def test_search(field, start):
    cfg = dict(steps=4, start=start, seed=38, field=field, method="compare")
    records = search(cfg)
    assert len(records) == 2
    for rec in records:
        a = Validator().validate(rec["state"])
        assert a.purity_1 == rec["p1"] and a.purity_2 == rec["p2"]
        assert len(rec["state"]["amplitudes"]) == 210
        assert "List (ℚ × ℚ)" in lean_vector(rec["state"])
        if start == "outside" and rec["retained"]:
            assert rec["outside_evidence"]
        if start == "rotated":
            assert rec["p2"] == pytest.approx(89 / 972)
    if start == "free":
        assert records[0]["p2"] == search(cfg)[0]["p2"]
    with pytest.raises(Halt):
        search(cfg, cancel=lambda: True)


def test_live_job():
    key = c.post("/api/lab", json={"steps": 500, "runs": 10}).json()["id"]
    url = "/api/lab/" + key
    assert c.post("/api/lab", json={}).status_code == 409
    c.delete(url)
    for _ in range(100):
        r = c.get(url).json()
        if r["state"] != "running":
            break
        time.sleep(0.02)
    assert r["state"] == "cancelled" and r["peak_mib"] > 0
    assert c.get("/api/lab/unknown").status_code == 404


@pytest.mark.parametrize("module", ["check", "fock"])
def test_upstream(module):
    p = base / "mqv" / "certificates" / (module + ".py")
    subprocess.run(
        [sys.executable, str(p)], check=True, capture_output=True, timeout=60
    )


def test_lean_conditional():
    s = (base / "lean/conditional.log").read_text()
    for t in REG.values():
        if t["status"] == "FORMAL_CONDITIONAL":
            assert (
                "'"
                + t["theorem"]
                + "' depends on axioms: [propext, Classical.choice, Quot.sound]"
                in s
            )
