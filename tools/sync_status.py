"""Keep release, test, and content counts in docs aligned with their sources.

Canonical sources:
- version: ``pyproject.toml`` (must match the newest heading in ``CHANGELOG.md``)
- test count: live ``pytest --collect-only`` output
- content totals: the pilot city pack JSON files

Usage:
    py tools/sync_status.py          # update marked status blocks
    py tools/sync_status.py --check  # fail if docs are stale (used in CI)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
LANDING = ROOT / "docs" / "index.html"
PYPROJECT = ROOT / "pyproject.toml"
CHANGELOG = ROOT / "CHANGELOG.md"
PILOT_PACK = ROOT / "content" / "city-packs" / "pilot-city"

START = "<!-- status:start -->"
END = "<!-- status:end -->"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
RELEASES = "https://github.com/ambujbansal/echoes/releases/tag"


@dataclass(frozen=True)
class Status:
    version: str
    test_count: int
    echoes: int
    locations: int


def read_version() -> str:
    text = PYPROJECT.read_text(encoding="utf-8")
    match = re.search(r'(?m)^version\s*=\s*"([^"]+)"', text)
    if not match:
        raise RuntimeError(f"Could not find project version in {PYPROJECT}")
    return match.group(1)


def read_latest_changelog_version() -> str:
    text = CHANGELOG.read_text(encoding="utf-8")
    match = re.search(r"(?m)^## \[v?(\d[^\]]+)\]", text)
    if not match:
        raise RuntimeError(f"Could not find a versioned heading in {CHANGELOG}")
    return match.group(1)


def count_tests() -> int:
    env = dict(os.environ)
    src = str(ROOT / "src")
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = src + (os.pathsep + existing if existing else "")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-o", "addopts=", "--collect-only", "-q"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    output = proc.stdout + "\n" + proc.stderr
    if proc.returncode == 5:  # pytest: no tests collected
        return 0
    if proc.returncode != 0:
        raise RuntimeError(f"pytest collection failed (exit {proc.returncode}):\n{output}")
    match = re.search(r"(\d+)\s+tests?\s+collected", output)
    if match:
        return int(match.group(1))
    node_ids = [line for line in proc.stdout.splitlines() if "::" in line]
    if node_ids:
        return len(node_ids)
    raise RuntimeError(f"Could not parse pytest collection output:\n{output}")


def count_items(filename: str) -> int:
    path = PILOT_PACK / filename
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise RuntimeError(f"Expected a JSON list in {path}")
    return len(data)


def collect_status() -> Status:
    version = read_version()
    changelog_version = read_latest_changelog_version()
    if changelog_version != version:
        raise RuntimeError(
            "Version drift: pyproject.toml is "
            f"{version} but CHANGELOG.md's newest heading is {changelog_version}"
        )
    return Status(
        version=version,
        test_count=count_tests(),
        echoes=count_items("echoes.json"),
        locations=count_items("locations.json"),
    )


def render_readme(status: Status) -> str:
    return (
        f"**Current release:** [v{status.version}]({RELEASES}/v{status.version})"
        f" · **Tests:** {status.test_count} passing"
        f" · **Pilot pack:** {status.echoes} echoes / {status.locations} locations"
        " · [Changelog](CHANGELOG.md)"
    )


def render_landing(status: Status) -> str:
    return (
        "Python 3.10+ · no dependencies"
        f" · {status.test_count} tests passing"
        f" · {status.echoes} echoes / {status.locations} locations"
        f' · latest release <a href="{RELEASES}/v{status.version}">v{status.version}</a>'
    )


def replace_block(text: str, content: str, path: Path, inline: bool) -> str:
    matches = BLOCK_RE.findall(text)
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one status block in {path}, found {len(matches)}")
    block = f"{START} {content} {END}" if inline else f"{START}\n{content}\n{END}"
    return BLOCK_RE.sub(lambda _match: block, text, count=1)


def build_updates(status: Status) -> dict[Path, tuple[str, str]]:
    updates: dict[Path, tuple[str, str]] = {}
    plans = [
        (README, render_readme(status), False),
        (LANDING, render_landing(status), True),
    ]
    for path, content, inline in plans:
        old = path.read_text(encoding="utf-8")
        new = replace_block(old, content, path, inline)
        updates[path] = (old, new)
    return updates


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync README/landing status counts with code and content")
    parser.add_argument("--check", action="store_true", help="Fail instead of updating stale docs")
    args = parser.parse_args(argv)

    status = collect_status()
    summary = (
        f"v{status.version} ({status.test_count} tests, "
        f"{status.echoes} echoes / {status.locations} locations)"
    )
    updates = build_updates(status)
    stale = [path for path, (old, new) in updates.items() if old != new]

    if args.check:
        if stale:
            names = ", ".join(str(path.relative_to(ROOT)) for path in stale)
            print(f"Docs are out of sync for {summary}: {names}")
            print("Run `py tools/sync_status.py` to update them.")
            return 1
        print(f"OK: docs match {summary}")
        return 0

    for path in stale:
        _old, new = updates[path]
        path.write_text(new, encoding="utf-8", newline="\n")
    if stale:
        names = ", ".join(str(path.relative_to(ROOT)) for path in stale)
        print(f"Updated {names} for {summary}")
    else:
        print(f"OK: docs already match {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
