#!/usr/bin/env -S uv run -s
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# this_file: build.py
"""Build the sdist and wheel into dist/.

hatch-vcs takes the version from the vX.Y.Z git tag on HEAD. A dirty tree or an
untagged HEAD gives a .devN+g<sha> version that PyPI rejects, so this refuses to
build one unless --dev is given. ./release.py makes the tag and runs this.
An optional build.post.sh runs after the build, for extras of one repository.

Usage: ./build.py          # HEAD must be clean and tagged
       ./build.py --dev    # development build of any state
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


def output(*command: str) -> str:
    """Return the output of a command, or an empty string if it fails."""
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


def release_tag() -> str:
    """Return the vX.Y.Z tag on HEAD; stop if the tree is dirty or untagged."""
    status = ["git", "status", "--porcelain", "--untracked-files=no"]
    changes = subprocess.run(
        status, cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout
    if changes:
        sys.exit(f"error: commit these changes or run ./release.py\n{changes}")
    pattern = "v[0-9]*.[0-9]*.[0-9]*"
    tag = output("git", "describe", "--tags", "--exact-match", "--match", pattern)
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        sys.exit("error: HEAD has no vX.Y.Z tag; run ./release.py (or --dev)")
    return tag


def check_versions(version: str) -> None:
    """Stop unless dist/ holds one wheel and one sdist of this version."""
    wheels = list(DIST.glob(f"*-{version}-*.whl"))
    sdists = list(DIST.glob(f"*-{version}.tar.gz"))
    if len(wheels) != 1 or len(sdists) != 1:
        names = sorted(path.name for path in DIST.iterdir())
        sys.exit(f"error: dist/ does not hold version {version}: {names}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the sdist and wheel.")
    parser.add_argument("--dev", action="store_true", help="allow any git state")
    dev = parser.parse_args().dev
    tag = "" if dev else release_tag()
    shutil.rmtree(DIST, ignore_errors=True)
    subprocess.run(["uv", "build", "--out-dir", "dist"], cwd=ROOT, check=True)
    if tag:
        check_versions(tag.removeprefix("v"))
    if (ROOT / "build.post.sh").is_file():
        subprocess.run(["bash", "build.post.sh"], cwd=ROOT, check=True)
    for path in sorted(DIST.iterdir()):
        print(f"{path.stat().st_size:>10}  dist/{path.name}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"error: {error}")
