import time, sys, resource, zipfile, threading, secrets, webbrowser
from pathlib import Path
import numpy as np
from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from mqv import Validator, examples, __version__, pfaffian
from mqv.bounds import REG
from mqv.states import array
from mqv.optimization import search, Halt, lean_vector
from mqv.reporting import dumps, export, MIME
from .imports import parse, MAX

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
)
validator = Validator()


def reply(data, status=200):
    return Response(dumps(data), media_type="application/json", status_code=status)


def attachment(blob, filename, mime):
    return Response(
        blob,
        media_type=mime,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.middleware("http")
async def guard(req: Request, call_next):
    if req.headers.get("origin") not in (None, str(req.base_url).rstrip("/")):
        return reply({"error": "Local requests only"}, 403)
    if req.method == "POST" and (
        not req.headers.get("content-length", "").isdigit()
        or int(req.headers["content-length"]) > MAX
        or req.headers.get("transfer-encoding")
    ):
        return reply({"error": "Expected Content-Length up to 4 MB"}, 413)
    try:
        res = await call_next(req)
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        ArithmeticError,
        RecursionError,
        EOFError,
        zipfile.BadZipFile,
        np.linalg.LinAlgError,
    ) as e:
        return reply({"error": str(e)[:250] or "Invalid data"}, 422)
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["Cache-Control"] = "no-store"
    res.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"
    )
    return res


@app.get("/api/version")
def version():
    return Response("MQV " + __version__, media_type="text/plain")


@app.get("/api/info")
def info():
    return reply(
        dict(
            version=__version__,
            examples=examples(),
            pfaffian=pfaffian.samples(),
            rules=REG,
            papers=[p.name for p in sorted((ROOT / "frontend/papers").glob("*.pdf"))],
        )
    )


@app.post("/api/validate")
def validate(data: dict):
    return reply(validator.validate(data).dump())


@app.post("/api/pfaffian")
def matrix_profile(data: dict):
    if set(data) - {"F", "D", "normalize", "target"}:
        raise ValueError("Supply F, D and optionally normalize and target")
    return reply(
        dict(
            version=__version__,
            inputs=data,
            result=pfaffian.profile(**data),
            theorems={k: REG[k] for k in ("pfProfile", "pfZero", "pfLow", "pfDim")},
        )
    )


@app.post("/api/compare")
def compare(data: dict):
    a, b = [validator.validate(data[k]) for k in ("left", "right")]
    if (
        a.kind not in ("state", "pairs")
        or b.kind not in ("state", "pairs")
        or a.d != b.d
        or any(t.purity_2 is None for t in (a, b))
    ):
        raise ValueError("Two valid pure vectors in equal dimensions required")

    def diff(key):
        return float(np.linalg.norm(array(a.matrices[key]) - array(b.matrices[key])))

    return reply(
        dict(
            gamma1=diff("gamma1"),
            gamma2=diff("gamma2"),
            p1=[a.purity_1, b.purity_1],
            p2=[a.purity_2, b.purity_2],
        )
    )


@app.post("/api/report/{fmt}")
def report(fmt: str, data: dict):
    if fmt not in MIME:
        raise ValueError("Unknown format")
    return attachment(
        export(validator.validate(data), fmt), "MQV-report." + fmt, MIME[fmt]
    )


@app.post("/api/lean-vector")
def lean(data: dict):
    if data.get("kind") != "state":
        raise ValueError("Expected full state")
    return attachment(lean_vector(data), "Candidate.lean", "text/plain")


@app.get("/api/core")
def core():
    return attachment(
        (ROOT / "lean/core.log").read_bytes()
        + b"\n\n"
        + (ROOT / "lean/updates.log").read_bytes(),
        "MQV-Lean.txt",
        "text/plain",
    )


@app.get("/api/registry")
def catalog():
    return attachment(
        dumps(list(REG.values())), "MQV-theorems.json", "application/json"
    )


@app.post("/api/import")
async def upload(request: Request, name: str, target: str):
    try:
        return reply(parse(await request.body(), name, target))
    except Exception as e:
        return reply({"error": str(e)[:180] or "Invalid file"}, 422)


lock = threading.Lock()
job = {}
stop = threading.Event()


def worker(cfg):
    def update(**kw):
        with lock:
            job.update(kw)

    try:
        search(cfg, update, stop.is_set)
        state = "complete"
    except Halt:
        state = "cancelled"
    except Exception as e:
        update(error=str(e)[:180])
        state = "error"
    update(state=state, finished=time.monotonic())


@app.post("/api/lab")
def start(data: dict):
    with lock:
        if job.get("state") == "running":
            return reply({"error": "Search in progress"}, 409)
        stop.clear()
        job.clear()
        key = secrets.token_hex(12)
        job.update(
            id=key,
            state="running",
            started=time.monotonic(),
            config=data,
            step=0,
            total=1,
            results=[],
        )
        threading.Thread(target=worker, args=(data,), daemon=True).start()
        return reply(dict(id=key))


@app.api_route("/api/lab/{key}", methods=["GET", "DELETE"])
def progress(key: str, request: Request):
    with lock:
        if key != job.get("id"):
            return reply({"error": "Unknown search"}, 404)
        if request.method == "DELETE":
            stop.set()
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return reply(
            dict(
                **job,
                seconds=job.get("finished", time.monotonic()) - job["started"],
                peak_mib=peak / (1048576 if sys.platform == "darwin" else 1024),
            )
        )


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="frontend")

if __name__ == "__main__":
    import os, socket, uvicorn

    port = int(os.environ.get("MQV_PORT", "8764"))
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as err:
            import errno, urllib.request

            if err.errno != errno.EADDRINUSE:
                raise
            url = f"http://127.0.0.1:{port}/"
            try:
                with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
                    url + "api/version", timeout=1
                ) as resp:
                    if resp.read(64) != ("MQV " + __version__).encode():
                        raise ValueError()
            except Exception:
                sys.exit(f"Port {port} is busy. Set MQV_PORT to a free port.")
            if not os.environ.get("MQV_NO_BROWSER"):
                webbrowser.open(url)
            sys.exit(0)
        url = f"http://127.0.0.1:{port}/"
        print("MAAT Quantum Validator  " + url, flush=True)
        if not os.environ.get("MQV_NO_BROWSER"):
            threading.Timer(1, webbrowser.open, args=[url]).start()
        try:
            uvicorn.Server(uvicorn.Config(app, access_log=False)).run(sockets=[sock])
        except KeyboardInterrupt:
            pass
