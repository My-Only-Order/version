#!/usr/bin/env python3
"""Validate the version manifest files at the repository root.

Usage (from the repository root):

    python3 scripts/validate_manifests.py

Prints ``OK <file>`` for each valid manifest and exits with 0, or prints
every problem found (one per line) and exits with 1.
"""

import json
import re
import sys
from pathlib import Path

REQUIRED_FIELDS = ("version", "apkUrl", "forceUpdate", "releaseNotes")
APK_URL_PREFIX = "https://raw.githubusercontent.com/My-Only-Order/version/"
VERSION_PATTERN = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")

REPO_ROOT = Path(__file__).resolve().parent.parent


def validate_manifest(name, data):
    """Return a list of problems for the parsed manifest ``data``.

    ``name`` is the manifest file name, e.g. ``business-app-admin.json``.
    """
    if not isinstance(data, dict):
        return [f"{name}: manifest must be a JSON object"]

    problems = []

    for field in REQUIRED_FIELDS:
        if field not in data:
            problems.append(f"{name}: {field}: missing field")
    for field in data:
        if field not in REQUIRED_FIELDS:
            problems.append(f"{name}: {field}: unexpected field")

    if "version" in data:
        version = data["version"]
        if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
            problems.append(
                f"{name}: version: must be a string in MAJOR.MINOR.PATCH form, "
                f"got {version!r}"
            )

    if "apkUrl" in data:
        apk_url = data["apkUrl"]
        expected_suffix = Path(name).stem + ".apk"
        if not isinstance(apk_url, str):
            problems.append(f"{name}: apkUrl: must be a string, got {apk_url!r}")
        else:
            if not apk_url.startswith(APK_URL_PREFIX):
                problems.append(
                    f"{name}: apkUrl: must start with {APK_URL_PREFIX!r}, "
                    f"got {apk_url!r}"
                )
            if not apk_url.endswith(expected_suffix):
                problems.append(
                    f"{name}: apkUrl: must end with {expected_suffix!r}, "
                    f"got {apk_url!r}"
                )

    if "forceUpdate" in data:
        force_update = data["forceUpdate"]
        if not isinstance(force_update, bool):
            problems.append(
                f"{name}: forceUpdate: must be a boolean, got {force_update!r}"
            )

    if "releaseNotes" in data:
        release_notes = data["releaseNotes"]
        if not isinstance(release_notes, str) or release_notes == "":
            problems.append(
                f"{name}: releaseNotes: must be a non-empty string, "
                f"got {release_notes!r}"
            )

    return problems


def validate_file(path):
    """Read and validate one manifest file; return a list of problems."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        return [f"{path.name}: invalid JSON: {error}"]
    return validate_manifest(path.name, data)


def main(root=REPO_ROOT, out=sys.stdout):
    """Validate every ``*.json`` file in ``root``; return the exit code."""
    manifests = sorted(Path(root).glob("*.json"))
    if not manifests:
        print(f"no *.json manifest files found in {root}", file=out)
        return 1

    all_problems = []
    for path in manifests:
        problems = validate_file(path)
        if problems:
            all_problems.extend(problems)
        else:
            print(f"OK {path.name}", file=out)

    for problem in all_problems:
        print(problem, file=out)
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
