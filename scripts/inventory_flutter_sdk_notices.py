#!/usr/bin/env python3
"""Inventory bounded Flutter, Dart and SDK-package license/notice files.

This utility records raw evidence only. It does not identify licenses or
decide compatibility. Only the Flutter framework, bundled Dart SDK and
sky_engine license roots are required; optional SDK packages are reported
without treating an absent package-root license file as an inventory failure.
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
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 4 * 1024 * 1024
SDK_PACKAGE_DIRS = {
    "flutter": ("flutter_package", Path("packages/flutter")),
    "flutter_test": ("flutter_test_package", Path("packages/flutter_test")),
    "flutter_localizations": ("flutter_localizations_package", Path("packages/flutter_localizations")),
    "sky_engine": ("sky_engine_package", Path("bin/cache/pkg/sky_engine")),
}
REQUIRED_LICENSE_ROOTS = (
    "flutter_sdk",
    "dart_sdk",
    "flutter_package",
    "sky_engine_package",
)
OPTIONAL_PACKAGE_ROOTS = (
    "flutter_test_package",
    "flutter_localizations_package",
)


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


def root_license_status(items: list[dict[str, Any]], label: str) -> str:
    candidates = [
        item for item in items
        if item.get("root") == label
        and Path(item.get("path") or "").name.upper().startswith(("LICENSE", "LICENCE", "COPYING"))
    ]
    if any(item.get("status") == "read" for item in candidates):
        return "readable_license"
    if any(item.get("status") == "missing_root" for item in items if item.get("root") == label):
        return "missing_root"
    if candidates:
        return "license_candidate_unreadable"
    return "no_license_candidate"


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

    root_statuses = {label: root_license_status(items, label) for label, _ in roots}
    required_roots = {
        label: root_statuses[label] == "readable_license"
        for label in REQUIRED_LICENSE_ROOTS
    }
    optional_roots = {
        label: root_statuses[label]
        for label in OPTIONAL_PACKAGE_ROOTS
    }
    return {
        "schema_version": 2,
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
            "optional_package_roots_status": optional_roots,
            "total_read_bytes": total_bytes,
        },
        "files": items,
        "limitations": [
            "Raw SDK files are evidence only; this report does not identify an SPDX license or provide legal advice.",
            "Flutter SDK, bundled Dart SDK, Flutter framework package and sky_engine license roots are required; optional test/localization package roots are reported without failing when no root license candidate exists.",
            "Only top-level candidates are inspected. Nested third-party components, platform toolchains, Android SDK, Xcode, and final app bundle notices are outside this inventory.",
            "The sky_engine license file can be substantially larger than ordinary package licenses; the per-file bound is 2 MiB and the total bound is 4 MiB.",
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
        print("A required Flutter, Dart, framework-package or sky_engine license file was not found or could not be read.", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
