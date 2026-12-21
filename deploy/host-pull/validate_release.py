#!/usr/bin/env python3
"""Validate one bounded MobiDF host release request. Never run Docker."""
from __future__ import annotations

import json
import re
import sys

LIMIT = 4096
REPOSITORY = "BroCode-Soft/mobidf-ai"
REGISTRY = "ghcr.io/brocode-soft/mobidf-ai/"
KEYS = {"schema_version", "repository", "commit", "backend_image", "frontend_image"}


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def validate(data: bytes) -> dict[str, object]:
    if not 0 < len(data) <= LIMIT:
        raise ValueError("manifest size out of range")
    document = json.loads(data.decode("utf-8", "strict"), object_pairs_hook=unique_object)
    if type(document) is not dict or set(document) != KEYS:
        raise ValueError("unexpected or missing keys")
    if type(document["schema_version"]) is not int or document["schema_version"] != 1:
        raise ValueError("unknown schema version")
    if document["repository"] != REPOSITORY:
        raise ValueError("unexpected repository")
    if not isinstance(document["commit"], str) or not re.fullmatch(r"[0-9a-f]{40}", document["commit"]):
        raise ValueError("expected full lowercase commit SHA")
    for component in ("backend", "frontend"):
        value = document[component + "_image"]
        expected = re.escape(f"{REGISTRY}mobidf-{component}@sha256:")
        if not isinstance(value, str) or not re.fullmatch(expected + r"[0-9a-f]{64}", value):
            raise ValueError("invalid component image reference")
    return document


def main() -> int:
    try:
        document = validate(sys.stdin.buffer.read(LIMIT + 1))
    except (ValueError, RecursionError, OSError):
        # Avoid printing unexpected input, which may contain secrets.
        print("Invalid MobiDF release manifest.", file=sys.stderr)
        return 2
    print(json.dumps(document, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
