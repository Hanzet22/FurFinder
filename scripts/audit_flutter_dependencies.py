#!/usr/bin/env python3
"""Build a provenance-aware license/advisory inventory for the locked Flutter graph.

Reads only the SDK-exported dependency graph. It never changes pubspec.lock,
installs packages, or accesses FurFinder databases.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

PUB_VERSION_API = "https://pub.dev/api/packages/{name}/versions/{version}"
OSV_BATCH_API = "https://api.osv.dev/v1/querybatch"
USER_AGENT = "FurFinder-Dependency-Audit/1.0 (+https://github.com/Hanzet22/FurFinder)"


def load_hosted_packages(graph: dict[str, Any]) -> list[dict[str, str]]:
    packages = []
    for item in graph.get("packages", []):
        if item.get("source") != "hosted":
            continue
        name, version = item.get("name"), item.get("version")
        if not isinstance(name, str) or not isinstance(version, str):
            raise ValueError("Hosted graph entries must include string name and version")
        packages.append({"name": name, "version": version, "kind": item.get("kind", "unknown")})
    return sorted(packages, key=lambda package: (package["name"], package["version"]))


def request_json(url: str, *, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
            **({"Content-Type": "application/json"} if data is not None else {}),
        },
        method="POST" if data is not None else "GET",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if not isinstance(result, dict):
        raise ValueError(f"Expected a JSON object from {url}")
    return result


def build_osv_queries(packages: list[dict[str, str]]) -> list[dict[str, Any]]:
    return [
        {"package": {"name": package["name"], "ecosystem": "Pub"}, "version": package["version"]}
        for package in packages
    ]


def build_report(graph: dict[str, Any], metadata: list[dict[str, Any]], osv: dict[str, Any]) -> dict[str, Any]:
    packages = load_hosted_packages(graph)
    if len(metadata) != len(packages):
        raise ValueError("pub.dev metadata count does not match the hosted dependency graph")
    results = osv.get("results")
    if not isinstance(results, list) or len(results) != len(packages):
        raise ValueError("OSV response count does not match the hosted dependency graph")

    inventory = []
    for package, record, advisory_result in zip(packages, metadata, results):
        if not isinstance(advisory_result, dict):
            raise ValueError(f"Invalid OSV result for {package['name']}")
        pubspec = record.get("pubspec") or {}
        license_expression = pubspec.get("license")
        advisories = advisory_result.get("vulns", [])
        if not isinstance(advisories, list):
            raise ValueError(f"Invalid OSV vulnerabilities list for {package['name']}")
        advisory_ids = set()
        for advisory in advisories:
            if not isinstance(advisory, dict) or not isinstance(advisory.get("id"), str) or not advisory["id"].strip():
                raise ValueError(f"Malformed OSV advisory entry for {package['name']}")
            advisory_ids.add(advisory["id"])
        inventory.append({
            **package,
            "license_expression": license_expression if isinstance(license_expression, str) and license_expression.strip() else None,
            "license_status": "declared" if isinstance(license_expression, str) and license_expression.strip() else "unknown",
            "package_page": f"https://pub.dev/packages/{package['name']}/versions/{package['version']}",
            "repository": pubspec.get("repository") or pubspec.get("homepage"),
            "advisory_ids": sorted(advisory_ids),
            "osv_result_paginated": bool(advisory_result.get("next_page_token")),
        })

    unknown_licenses = [package["name"] for package in inventory if package["license_status"] == "unknown"]
    findings = [package for package in inventory if package["advisory_ids"]]
    paginated = [package["name"] for package in inventory if package["osv_result_paginated"]]
    sdk_packages = [
        {"name": package.get("name"), "version": package.get("version")}
        for package in graph.get("packages", []) if package.get("source") == "sdk"
    ]
    return {
        "schema_version": 1,
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "source_graph": "flutter pub deps --json",
        "sources": {
            "license_metadata": "https://pub.dev/api/packages/{name}/versions/{version}",
            "advisories": OSV_BATCH_API,
            "advisory_ecosystem": "Pub",
        },
        "summary": {
            "hosted_package_count": len(inventory),
            "declared_license_count": len(inventory) - len(unknown_licenses),
            "unknown_license_count": len(unknown_licenses),
            "packages_with_advisories": len(findings),
            "advisory_count": sum(len(package["advisory_ids"]) for package in inventory),
            "osv_paginated_packages": paginated,
            "sdk_package_count": len(sdk_packages),
        },
        "hosted_packages": inventory,
        "sdk_packages": sdk_packages,
        "limitations": [
            "A pubspec license field is publisher-provided metadata, not an independent legal determination.",
            "Declared SPDX expressions require compatibility and notice-text review before distribution.",
            "Missing license metadata is reported as unknown, never inferred.",
            "OSV results cover known indexed advisories at retrieval time; an empty result is not proof of absence of vulnerabilities.",
            "OSV responses with pagination tokens are incomplete and require a follow-up query.",
            "Flutter/Dart SDK notices are separate from hosted Pub package metadata.",
        ],
    }


def audit(graph_path: Path, output_path: Path) -> dict[str, Any]:
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    packages = load_hosted_packages(graph)
    metadata = []
    for package in packages:
        url = PUB_VERSION_API.format(name=package["name"], version=package["version"])
        record = request_json(url)
        if record.get("version") != package["version"]:
            raise ValueError(f"pub.dev version mismatch for {package['name']} {package['version']}")
        metadata.append(record)

    osv = request_json(OSV_BATCH_API, payload={"queries": build_osv_queries(packages)})
    report = build_report(graph, metadata, osv)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", type=Path, default=Path("dependency-graph.json"))
    parser.add_argument("--output", type=Path, default=Path("dependency-audit-report.json"))
    args = parser.parse_args()
    try:
        report = audit(args.graph, args.output)
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"Dependency audit incomplete: {exc}", file=sys.stderr)
        return 2

    summary = report["summary"]
    print(json.dumps(summary, indent=2))
    if summary["osv_paginated_packages"]:
        print("OSV pagination is incomplete; follow-up queries are required.", file=sys.stderr)
        return 3
    if summary["unknown_license_count"] or summary["packages_with_advisories"]:
        print("Dependency audit requires human review; see the generated report.", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
