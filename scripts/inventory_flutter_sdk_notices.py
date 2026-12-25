#!/usr/bin/env python3
"""Inventory top-level Flutter, Dart and Flutter SDK-package license/notice files as raw evidence.

This utility does not identify licenses or decide compatibility. It reads only
bounded, regular files directly inside the SDK roots and records their hashes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

CANDIDATE = re.compile(r"^(LICENSE|LICENCE|NOTICE|COPYING|PATENTS|AUTHORS)([._-].*)?$", re.I)
MAX_FILE_BYTES = 1024 * 1024
MAX_TOTAL_BYTES = 4 * 1024 * 1024
SDK_PACKAGE_DIRS = {
    "flutter": ("flutter_package", Path("packages/flutter")),
    "flutter_test": ("flutter_test_package", Path("packages/flutter_test")),
    "flutter_localizations": ("flutter_localizations_package", Path("packages/flutter_localizations")),
    "sky_engine": ("sky_engine_package", Path("bin/cache/pkg/sky_engine")),
}


def inventory_root(label: str, root: Path, remaining_budget: int) -> tuple[list[dict[str, Any]], int]:
    entries: list[dict[str, Any]] = []
    consumed = 0
    if not root.is_dir():
        return [{"root": label, "path": None, "status": "missing_root"}], 0

    for path in sorted(root.iterdir(), key=lambda item: item.name.casefold()):
        if not CANDIDATE.match(path.name):
            continue
        relative = f"{label}/{path.name}"
        if path.is_symlink() or not path.is_file():
            entries.append({"root": label, "path": relative, "status": "not_regular_file"})
            continue
        try:
            size = path.stat().st_size
        except OSError as exc:
            entries.append({"root": label, "path": relative, "status": "stat_error", "error": type(exc).__name__})
            continue
        if size > MAX_FILE_BYTES:
            entries.append({"root": label, "path": relative, "status": "oversized", "byte_count": size})
            continue
        if size > remaining_budget - consumed:
            entries.append({"root": label, "path": relative, "status": "total_budget_exceeded", "byte_count": size})
            continue
        try:
            raw = path.read_bytes()
        except OSError as exc:
            entries.append({"root": label, "path": relative, "status": "read_error", "error": type(exc).__name__})
            continue
        consumed += len(raw)
        item: dict[str, Any] = {
            "root": label,
            "path": relative,
            "status": "read",
            "byte_count": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        try:
            item["text"] = raw.decode("utf-8")
        except UnicodeDecodeError:
            item["status"] = "non_utf8"
        entries.append(item)
    return entries, consumed


def build_report(flutter_root: Path) -> dict[str, Any]:
    root = flutter_root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Flutter SDK root must be a directory")
    roots = [
        ("flutter_sdk", root),
        ("dart_sdk", root / "bin" / "cache" / "dart-sdk"),
    ]
    roots.extend((label, root / relative) for label, relative in SDK_PACKAGE_DIRS.values())

    items: list[dict[str, Any]] = []
    total_bytes = 0
    for label, sdk_root in roots:
        root_items, consumed = inventory_root(label, sdk_root, MAX_TOTAL_BYTES - total_bytes)
        items.extend(root_items)
        total_bytes += consumed

    required_roots = {}
    for label, _ in roots:
        required_roots[label] = any(
            item.get("root") == label
            and item.get("status") == "read"
            and Path(item.get("path", "")).name.upper().startswith(("LICENSE", "LICENCE", "COPYING"))
            for item in items
        )
    return {
        "schema_version": 1,
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "scope": "top-level Flutter SDK, bundled Dart SDK and four Flutter SDK package license/notice candidates",
        "limits": {
            "max_file_bytes": MAX_FILE_BYTES,
            "max_total_bytes": MAX_TOTAL_BYTES,
            "recursive_scan": False,
            "symlinks_followed": False,
        },
        "summary": {
            "candidate_count": len(items),
            "readable_count": sum(item.get("status") == "read" for item in items),
            "required_license_roots_present": required_roots,
            "total_read_bytes": total_bytes,
        },
        "files": items,
        "limitations": [
            "Raw SDK files are evidence only; this report does not identify an SPDX license or provide legal advice.",
            "Only top-level candidates in the Flutter SDK root, bundled Dart SDK root, and flutter/flutter_test/flutter_localizations/sky_engine package roots are inspected.",
            "Nested third-party components, platform toolchains, Android SDK, Xcode, and final app bundle notices are outside this inventory.",
            "A successful inventory is not a distribution-notice or license-compatibility approval.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--flutter-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("sdk-notice-report.json"))
    args = parser.parse_args()
    try:
        report = build_report(args.flutter_root)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(f"SDK notice inventory incomplete: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report["summary"], indent=2))
    if not all(report["summary"]["required_license_roots_present"].values()):
        print("A readable top-level license file was not found for both SDK roots.", file=sys.stderr)
        return 3
    if report["summary"]["readable_count"] == 0:
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
