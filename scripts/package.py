"""Build a deterministic source archive from named, reviewed files only."""

from pathlib import Path
import hashlib, zipfile, stat

ROOT = Path(__file__).resolve().parents[1]
NAME = "MAAT-Quantum-Validator-1.1.0"
FILES = """
.gitignore
.gitattributes
.github/workflows/verify.yml
README.de.md
scripts/check_repo.py
LICENSE
NOTICE.md
README.md
Start_MAAT_Quantum.command
requirements.txt
requirements-test.txt
pyproject.toml
backend/__init__.py
backend/imports.py
backend/app.py
frontend/index.html
frontend/style.css
frontend/app.js
frontend/research.js
frontend/mark.svg
frontend/papers/01_Affine_Purity.pdf
frontend/papers/02_Pair_Maximum.pdf
frontend/papers/03_Local_Crossing.pdf
frontend/papers/04_Nine_and_Ten.pdf
frontend/papers/05_Pfaffian_Profiles.pdf
lean/updates.log
scripts/check_evidence.py
mqv/pfaffian.py
tests/test_update.py
docs/PFAFFIAN.md
docs/Pfaffian.png
lean/Check.lean
lean/core.log
lean/conditional.log
lean/statements.json
mqv/__init__.py
mqv/bounds/__init__.py
mqv/bounds/registry.json
mqv/certificates/__init__.py
mqv/certificates/check.py
mqv/certificates/certificate.py
mqv/certificates/fock.py
mqv/certificates/sharp.json
mqv/certificates/squares.txt
mqv/density/__init__.py
mqv/invariants/__init__.py
mqv/optimization/__init__.py
mqv/reporting/__init__.py
mqv/states/__init__.py
mqv/verification/__init__.py
mqv/verification/__main__.py
scripts/package.py
scripts/benchmark.py
scripts/smoke.py
tests/test_math.py
tests/test_web.py
docs/AUDIT.md
docs/BOUNDS.md
docs/Dashboard.png
docs/Example_Report.pdf
docs/GUIDE.md
docs/INVENTORY_INITIAL.md
docs/REPRODUCE.md
docs/START_DE.md
docs/benchmark.json
docs/tests.log
""".split()
FILES += [
    "examples/" + k + ".json"
    for k in "comparison extremal invalid mixed limit phases random scalar slater uncertain violation yang".split()
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


if __name__ == "__main__":
    data = {}
    for name in sorted(FILES):
        file = ROOT / name
        if file.resolve() != file or not file.is_file():
            raise SystemExit("Missing or symlinked " + name)
        blob = file.read_bytes()
        if name.endswith(
            (".md", ".txt", ".log", ".lean", ".json", ".html", ".js", ".py")
        ):
            for marker in (
                b"/Users/",
                b"/Volumes/",
                b"/private/var/",
                b"-----BEGIN PRIVATE KEY-----",
            ):
                if marker in blob and name != "scripts/package.py":
                    raise SystemExit("Review " + name)
        data[name] = blob
    data["SHA256SUMS"] = "".join(
        sha(blob) + "  " + name + "\n" for name, blob in data.items()
    ).encode()
    (ROOT / "SHA256SUMS").write_bytes(data["SHA256SUMS"])
    (ROOT / "dist").mkdir(exist_ok=True)
    out = ROOT / "dist" / (NAME + ".zip")
    with zipfile.ZipFile(out, "w") as archive:
        for name, blob in data.items():
            f = zipfile.ZipInfo(NAME + "/" + name, (2026, 12, 26, 0, 0, 0))
            f.create_system = 3
            f.external_attr = (
                stat.S_IFREG | (0o755 if name.endswith(".command") else 0o644)
            ) << 16
            archive.writestr(
                f, blob, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9
            )
    with zipfile.ZipFile(out) as archive:
        if archive.testzip():
            raise SystemExit("CRC failure")
    digest = sha(out.read_bytes())
    out.with_suffix(".zip.sha256").write_text(digest + "  " + out.name + "\n")
    print(out.name, len(data), "files", out.stat().st_size, "bytes", digest)
