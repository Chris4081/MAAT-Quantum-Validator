"""Check that the tracked source tree, archive list and manifest agree."""

from pathlib import Path
import hashlib
import re
import subprocess
from urllib.parse import unquote, urlsplit

from package import FILES, ROOT


def main():
    tracked = set(
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT, text=True)
        .rstrip("\0")
        .split("\0")
    )
    manifest = (ROOT / "SHA256SUMS").read_text().splitlines()
    expected = set(FILES)
    if len(FILES) != len(expected) or tracked != expected | {"SHA256SUMS"}:
        raise SystemExit(
            f"Review distribution file list: {sorted((tracked - {'SHA256SUMS'}) ^ expected)}"
        )
    if manifest != [
        hashlib.sha256((ROOT / name).read_bytes()).hexdigest() + "  " + name
        for name in sorted(expected)
    ]:
        raise SystemExit(
            "Manifest differs. Review sources and rerun scripts/package.py."
        )
    links = 0
    for name in sorted(expected):
        if not name.endswith(".md"):
            continue
        page = ROOT / name
        for href in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            url = urlsplit(href)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (page.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(ROOT) or not target.exists():
                raise SystemExit(f"Broken local link in {name}: {href}")
            links += 1
    print(
        f"{len(tracked)} tracked files, {len(manifest)} hashes, {links} local documentation paths checked."
    )


if __name__ == "__main__":
    main()
