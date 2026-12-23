from pathlib import Path
import tempfile, subprocess, argparse, zipfile, sys, re

P = "f3c681c0a8154805ce28642311699495379a6666"
root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description="Check a pinned MAAT-SO10-Lean revision")
parser.add_argument("repository", type=Path)
parser.add_argument(
    "--reuse",
    action="store_true",
    help="Use existing local artifacts from a trusted checkout",
)
parser.add_argument(
    "--cache-dir",
    type=Path,
    help="Existing trusted Lake workspace, checked against archived sources",
)
opt = parser.parse_args()


def run(path, *cmd, output=False):
    if output:
        return subprocess.check_output(cmd, cwd=path, text=True)
    subprocess.run(cmd, cwd=path, check=True)


with tempfile.TemporaryDirectory() as tmp:
    repo = opt.repository.resolve()
    if opt.reuse:
        if (
            run(repo, "git", "rev-parse", "HEAD", output=True).strip() != P
            or run(repo, "git", "status", "--porcelain", output=True).strip()
        ):
            sys.exit("Expected a clean checkout of " + P)
    else:
        z = Path(tmp) / "snapshot.zip"
        run(repo, "git", "archive", "--format=zip", "-o", str(z), P)
        repo = Path(tmp) / "clean"
        with zipfile.ZipFile(z) as f:
            f.extractall(repo)
        if opt.cache_dir:
            cache = opt.cache_dir.resolve()
            files = (
                list(repo.glob("*.lean"))
                + list(repo.glob("Fermion/**/*.lean"))
                + list(repo.glob("MAATSO10/**/*.lean"))
            )
            files.extend(
                repo / k
                for k in ("lakefile.toml", "lean-toolchain", "lake-manifest.json")
            )
            for p in files:
                if p.read_bytes() != (cache / p.relative_to(repo)).read_bytes():
                    sys.exit("Source mismatch " + str(p.relative_to(repo)))
            print(
                f"Compared {len(files)} source and configuration files. Trusting existing build products.",
                file=sys.stderr,
            )
            repo = cache
        else:
            run(repo, "lake", "exe", "cache", "get")
            run(repo, "lake", "build", "MAATSO10", "FermionPurity")
    check = root / "lean/Check.lean"
    log = run(repo, "lake", "env", "lean", str(check), output=True)
    print(log)
    for name in re.findall(r"#print axioms (\S+)", check.read_text()):
        m = re.search("'" + re.escape(name) + r"' depends on axioms: \[([^\]]*)\]", log)
        if not m or set(m[1].split(", ")) - {
            "propext",
            "Classical.choice",
            "Quot.sound",
        }:
            sys.exit("Review required for " + name)
