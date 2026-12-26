"""Check the 1.1 catalogue extract offline, optionally against a local Git revision."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REVISION = "7820c85b1991fb228fa893ec8edecbff2492886a"
AXIOMS = ["propext", "Classical.choice", "Quot.sound"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", nargs="?", type=Path)
    repo = parser.parse_args().repository
    rules = json.loads((ROOT / "mqv/bounds/registry.json").read_text())
    records = {}
    files = {}

    def source(path):
        if path not in files:
            files[path] = subprocess.check_output(
                ["git", "-C", repo, "show", f"{REVISION}:{path}"], text=True
            )
        return files[path]

    for rule in rules:
        if "source_log" not in rule:
            continue
        name, log = rule["theorem"], rule["source_log"]
        if (
            rule["commit"] != REVISION
            or rule["axioms"] != AXIOMS
            or rule["status"] != "FORMAL_VERIFIED"
            or not rule["statement"].startswith(name)
        ):
            raise SystemExit("Incorrect metadata for " + name)
        text = (
            rule["statement"] + f"\n'{name}' depends on axioms: [{', '.join(AXIOMS)}]"
        )
        if repo and (
            text not in source(log)
            or "theorem " + name.split(".")[-1] + " " not in source(rule["module"])
        ):
            raise SystemExit("Check pinned sources for " + name)
        if name in records and records[name] != (log, text):
            raise SystemExit("Conflicting copies of " + name)
        records[name] = (log, text)
    entries = [f"{path}\n{text}" for path, text in records.values()]
    expected = f"MAAT-SO10-Lean {REVISION}\n\n" + "\n\n".join(entries) + "\n"
    if len(entries) != 13 or (ROOT / "lean/updates.log").read_text() != expected:
        raise SystemExit("Review the Lean extracts")
    bound = next(r for r in rules if r["id"] == "global")
    a, b = bound["cap"].split("/")
    if (
        Fraction(a) / Fraction(b) * 972 != Fraction("90.69808")
        or "< 90.69808" not in bound["statement"]
    ):
        raise SystemExit("Incorrect endpoint")
    print(
        f"{len(entries)} theorem records checked. Compared {len(files)} Git files. No Lean compilation."
    )


if __name__ == "__main__":
    main()
