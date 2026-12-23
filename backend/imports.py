import io, json, csv, zipfile, math
from pathlib import Path
import numpy as np
from mqv.states import array, encoded

MAX = 4_000_000


def npy(raw):
    f = io.BytesIO(raw)
    fmt = np.lib.format
    version = fmt.read_magic(f)
    if version not in [(1, 0), (2, 0)]:
        raise ValueError("Only NPY v1/v2")
    shape, _, dtype = (
        fmt.read_array_header_1_0 if version == (1, 0) else fmt.read_array_header_2_0
    )(f)
    if (
        dtype.kind not in "iufc"
        or len(shape) > 4
        or math.prod(shape) > 10000
        or any(i > 10000 or i <= 0 for i in shape)
    ):
        raise ValueError("Only small numeric arrays are supported")
    f.seek(0)
    return np.load(f, allow_pickle=False)


def parse(raw, name, target):
    if target not in ("state", "pairs", "gamma1", "gamma2", "measure"):
        raise ValueError("Unknown import target")
    ext = Path(name).suffix.lower()
    if ext == ".json":
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return obj.get("inputs", obj)
    elif ext == ".csv":
        rows = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
        if not rows or len(rows) > 10000:
            raise ValueError("Empty or oversized CSV")
        if target == "measure":
            if len(rows) != 2:
                raise ValueError("Expected header and one row")
            r = dict(zip(*rows, strict=True))
            for k in ("N", "d"):
                if k in r:
                    r[k] = int(r[k])
            if "pure" in r:
                if r["pure"].lower() not in ("true", "false", "1", "0"):
                    raise ValueError("Invalid pure flag")
                r["pure"] = r["pure"].lower() in ("true", "1")
            return dict(r, kind="measure")
        obj = rows
    elif ext == ".npy":
        obj = npy(raw)
    elif ext == ".npz":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names = z.namelist()
            if (
                len(set(names)) != len(names)
                or not names
                or sum(f.file_size for f in z.infolist()) > MAX
            ):
                raise ValueError("Invalid or large NPZ")
            values = {}
            for n in names:
                if n not in ("gamma1.npy", "gamma2.npy", "amplitudes.npy", "arr_0.npy"):
                    raise ValueError("NPZ keys: gamma1, gamma2, amplitudes or arr_0")
                values[n[:-4]] = npy(z.read(n))
            if set(values) <= {"gamma1", "gamma2"}:
                return dict(
                    kind="density", **{k: encoded(array(v)) for k, v in values.items()}
                )
            if len(values) != 1:
                raise ValueError("Ambiguous NPZ")
            obj = next(iter(values.values()))
    else:
        raise ValueError("JSON, CSV, NPY or NPZ required")
    mat = array(obj)
    if target in ("state", "pairs"):
        if mat.ndim == 2 and 1 in mat.shape:
            mat = mat.ravel()
        return dict(kind=target, amplitudes=encoded(mat))
    if target == "measure":
        raise ValueError("Use JSON or CSV with named columns")
    return {"kind": "density", target: encoded(mat)}
