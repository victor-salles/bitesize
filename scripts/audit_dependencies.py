"""Fail-closed audit of the same installed runtime dependency set in PyPI and OSV.

The only unavailable PyPI record is the verified, unreleased upstream Pillow
source. OSV must audit it by version, and the source regression must pass.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sysconfig
from importlib.metadata import distributions

from scripts.check_pillow_source_pin import VERSION, verify_provenance, verify_regression

EXPIRY = dt.date(2027, 1, 5)
EXPECTED_SKIP = f"Dependency not found on PyPI and could not be audited: pillow ({VERSION})"


def canonicalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def validate_report(report: dict, inventory: dict[str, str], service: str) -> None:
    rows = report.get("dependencies")
    if not isinstance(rows, list) or not rows:
        raise RuntimeError(f"{service}: empty or invalid audit report")
    seen = set()
    for row in rows:
        name = canonicalize(row["name"])
        if name not in inventory or name in seen:
            raise RuntimeError(f"{service}: unexpected or duplicate package {name}")
        seen.add(name)
        if "skip_reason" in row:
            if not (
                service == "pypi"
                and name == "pillow"
                and inventory[name] == VERSION
                and row["skip_reason"] == EXPECTED_SKIP
            ):
                raise RuntimeError(f"{service}: unaudited dependency: {name}: {row['skip_reason']}")
            print(f"{service}: {name} has no published PyPI record; source verified, OSV required")
            continue
        if row.get("version") != inventory[name] or not isinstance(row.get("vulns"), list):
            raise RuntimeError(f"{service}: invalid result or version mismatch for {name}")
        if row["vulns"]:
            raise RuntimeError(f"{service}: vulnerability in {name}: {row['vulns']}")
    if seen != inventory.keys():
        raise RuntimeError(f"{service}: missing dependencies: {inventory.keys() - seen}")


def main() -> None:
    if dt.datetime.now(dt.timezone.utc).date() > EXPIRY:
        raise RuntimeError("Temporary Pillow source approval expired; upgrade to a published fixed release")
    verify_provenance()
    verify_regression()
    paths = sorted({sysconfig.get_path("purelib"), sysconfig.get_path("platlib")})
    inventory = {}
    for dep in distributions(path=paths):
        name = canonicalize(dep.metadata["Name"])
        if name in inventory:
            raise RuntimeError(f"Duplicate installed distribution: {name}")
        inventory[name] = dep.version

    for service in ("pypi", "osv"):
        args = ["pip-audit", "--vulnerability-service", service, "--format", "json", "--progress-spinner", "off"]
        for path in paths:
            args.extend(["--path", path])
        result = subprocess.run(args, capture_output=True, text=True, check=False)
        print(result.stderr, end="")
        if result.returncode != 0:
            print(result.stdout)
            raise RuntimeError(f"{service} audit failed (exit {result.returncode})")
        validate_report(json.loads(result.stdout), inventory, service)
    print(f"PyPI and OSV checks passed for {len(inventory)} installed packages; source pin verified")


if __name__ == "__main__":
    main()
