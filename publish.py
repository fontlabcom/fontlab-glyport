#!/usr/bin/env -S uv run -s
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# this_file: publish.py
"""Release this package and wait until the version is on PyPI.

Runs ./release.py. The pushed tag starts .github/workflows/release.yml; this
watches that run and then checks PyPI. If the last release failed and nothing but
the generated site changed since, this starts the workflow again for the same tag.

Usage: ./publish.py [patch|minor|major]
"""

import argparse
import json
import subprocess
import sys
import time
import tomllib
import urllib.request

from release import ROOT, release

WORKFLOW = "release.yml"
WAIT_SECONDS = 5
RUN_TRIES = 24
PYPI_TRIES = 60


def gh(*args: str) -> str:
    """Run the GitHub CLI and return its output."""
    return subprocess.run(
        ["gh", *args], cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True
    ).stdout.strip()


def on_pypi(name: str, version: str) -> bool:
    """Tell whether PyPI serves this version."""
    url = f"https://pypi.org/pypi/{name}/{version}/json"
    try:
        with urllib.request.urlopen(url, timeout=30):
            return True
    except OSError as error:  # URLError and timeouts; 404 means "not yet"
        if getattr(error, "code", None) != 404:
            print(f"PyPI does not answer: {error}")
        return False


def find_run(repo: str, tag: str, after: int = 0, tries: int = RUN_TRIES) -> dict:
    """Return the newest release run of the tag with an id above `after`."""
    fields = "databaseId,status,conclusion"
    command = ["run", "list", "-R", repo, "--workflow", WORKFLOW, "--branch", tag]
    for attempt in range(tries):
        if attempt:
            time.sleep(WAIT_SECONDS)
        runs = json.loads(gh(*command, "-L", "10", "--json", fields))
        runs = [run for run in runs if run["databaseId"] > after]
        if runs:
            return max(runs, key=lambda run: run["databaseId"])
    return {}


def wait_for_release(repo: str, tag: str) -> None:
    """Watch the run that the tag started; start one if it is missing or failed."""
    run = find_run(repo, tag)
    if not run or (run["status"] == "completed" and run["conclusion"] != "success"):
        print(f"Starting {WORKFLOW} for {tag}")
        gh("workflow", "run", WORKFLOW, "-R", repo, "--ref", tag, "-f", f"tag={tag}")
        run = find_run(repo, tag, after=run.get("databaseId", 0))
    if not run:
        sys.exit(f"error: no {WORKFLOW} run for {tag}; see gh run list -R {repo}")
    watch = ["gh", "run", "watch", str(run["databaseId"]), "-R", repo, "--exit-status"]
    subprocess.run(watch, cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Release and wait for PyPI.")
    bumps = ("patch", "minor", "major")
    parser.add_argument("bump", nargs="?", default="patch", choices=bumps)
    tag = release(parser.parse_args().bump)
    version = tag.removeprefix("v")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    name = project["project"]["name"]
    if not on_pypi(name, version):
        repo = gh("repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner")
        wait_for_release(repo, tag)
    for _ in range(PYPI_TRIES):
        if on_pypi(name, version):
            print(f"Published https://pypi.org/project/{name}/{version}/")
            return
        time.sleep(WAIT_SECONDS)
    sys.exit(f"error: {name} {version} is not on PyPI yet")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"error: {error}")
