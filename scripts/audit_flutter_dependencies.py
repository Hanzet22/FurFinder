#!/usr/bin/env python3
"""Build a provenance-aware license/advisory inventory for the locked Flutter graph.

Reads only the SDK-exported dependency graph and exact-version pub.dev archives.
It never changes pubspec.lock, installs packages, or accesses FurFinder databases.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import sys
import tarfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

PUB_VERSION_API = "https://pub.dev/api/packages/{name}/versions/{version}"
OSV_BATCH_API = "https://api.osv.dev/v1/querybatch"
USER_AGENT = "FurFinder-Dependency-Audit/1.1 (+https://github.com/Hanzet22/FurFinder)"
MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_LICENSE_FILE_BYTES = 256 * 1024
MAX_TOTAL_LICENSE_BYTES = 1024 * 1024
MAX_ARCHIVE_MEMBERS = 10000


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


def request_bytes(url: str, *, max_bytes: int = MAX_ARCHIVE_BYTES) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/gzip, application/octet-stream"})
    with urllib.request.urlopen(request, timeout=60) as response:
        declared_length = response.headers.get("Content-Length")
        if declared_length and int(declared_length) > max_bytes:
            raise ValueError(f"Package archive exceeds {max_bytes} byte limit")
        content = response.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise ValueError(f"Package archive exceeds {max_bytes} byte limit")
    return content


def is_license_filename(path: str) -> bool:
    basename = path.rsplit("/", 1)[-1].strip().lower()
    return basename in {"license", "license.txt", "license.md", "copying", "copying.txt", "notice", "notice.txt"} or basename.startswith(("license-", "license.", "copying-", "notice-"))


def extract_license_files(archive_bytes: bytes) -> list[dict[str, Any]]:
    """Read bounded license/notice candidates without extracting archive paths to disk."""
    found = []
    total_bytes = 0
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as archive:
        for index, member in enumerate(archive):
            if index >= MAX_ARCHIVE_MEMBERS:
                raise ValueError("Package archive exceeds member-count limit")
            if not member.isfile() or not is_license_filename(member.name):
                continue
            if member.size < 0 or member.size > MAX_LICENSE_FILE_BYTES:
                found.append({"path": member.name, "status": "oversized", "byte_count": member.size})
                continue
            if total_bytes + member.size > MAX_TOTAL_LICENSE_BYTES:
                found.append({"path": member.name, "status": "total_limit_exceeded", "byte_count": member.size})
                continue
            stream = archive.extractfile(member)
            if stream is None:
                found.append({"path": member.name, "status": "unreadable", "byte_count": member.size})
                continue
            content = stream.read(MAX_LICENSE_FILE_BYTES + 1)
            if len(content) > MAX_LICENSE_FILE_BYTES or len(content) != member.size:
                found.append({"path": member.name, "status": "size_mismatch", "byte_count": len(content)})
                continue
            total_bytes += len(content)
            try:
                text = content.decode("utf-8")
                decode_status = "utf8"
            except UnicodeDecodeError:
                text = None
                decode_status = "non_utf8"
            found.append({
                "path": member.name,
                "status": "read",
                "encoding": decode_status,
                "byte_count": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
                "text": text,
            })
    return found


def inspect_package_archive(package: dict[str, str], record: dict[str, Any]) -> dict[str, Any]:
    archive_url = record.get("archive_url")
    expected_sha256 = record.get("archive_sha256")
    if not isinstance(archive_url, str) or not archive_url.startswith("https://"):
        raise ValueError(f"Missing or non-HTTPS archive URL for {package['name']}")
    if not isinstance(expected_sha256, str) or len(expected_sha256) != 64:
        raise ValueError(f"Missing archive SHA-256 metadata for {package['name']}")
    archive_bytes = request_bytes(archive_url)
    actual_sha256 = hashlib.sha256(archive_bytes).hexdigest()
    if actual_sha256.lower() != expected_sha256.lower():
        raise ValueError(f"Archive SHA-256 mismatch for {package['name']} {package['version']}")
    files = extract_license_files(archive_bytes)
    return {
        "package": package["name"],
        "version": package["version"],
        "archive_url": archive_url,
        "expected_archive_sha256": expected_sha256,
        "actual_archive_sha256": actual_sha256,
        "archive_verified": True,
        "license_files": files,
        "license_file_count": sum(item.get("status") == "read" for item in files),
    }


def build_osv_queries(packages: list[dict[str, str]]) -> list[dict[str, Any]]:
    return [
        {"package": {"name": package["name"], "ecosystem": "Pub"}, "version": package["version"]}
        for package in packages
    ]


def build_license_text_groups(inventory: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group readable UTF-8 license evidence by exact content hash, never by SPDX guess."""
    groups: dict[str, dict[str, Any]] = {}
    for package in inventory:
        for item in package.get("license_files", []):
            digest = item.get("sha256")
            if item.get("status") != "read" or item.get("encoding") != "utf8":
                continue
            if not isinstance(digest, str) or len(digest) != 64:
                continue
            group = groups.setdefault(digest, {
                "sha256": digest,
                "byte_count": item.get("byte_count"),
                "package_refs": [],
            })
            if group["byte_count"] != item.get("byte_count"):
                raise ValueError("Identical license SHA-256 evidence has inconsistent byte counts")
            group["package_refs"].append({
                "name": package["name"],
                "version": package["version"],
                "path": item.get("path"),
            })
    return [
        {**group, "package_refs": sorted(group["package_refs"], key=lambda ref: (ref["name"], ref["version"], ref["path"] or ""))}
        for _, group in sorted(groups.items())
    ]



def collect_osv_batch_pages(
    packages: list[dict[str, str]],
    first_response: dict[str, Any],
    *,
    request_fn=request_json,
    max_pages: int = 100,
) -> dict[str, Any]:
    """Resolve OSV querybatch pagination independently for each package query."""
    queries = build_osv_queries(packages)
    results = first_response.get("results")
    if not isinstance(results, list) or len(results) != len(queries):
        raise ValueError("OSV response count does not match the hosted dependency graph")

    accumulated: list[list[dict[str, Any]]] = [[] for _ in queries]
    seen_ids: list[set[str]] = [set() for _ in queries]
    seen_tokens: list[set[str]] = [set() for _ in queries]
    pending: dict[int, str] = {}

    def consume(index: int, result: Any) -> None:
        if not isinstance(result, dict):
            raise ValueError(f"Invalid OSV result for {packages[index]['name']}")
        vulns = result.get("vulns", [])
        if not isinstance(vulns, list):
            raise ValueError(f"Invalid OSV vulnerabilities list for {packages[index]['name']}")
        for advisory in vulns:
            if not isinstance(advisory, dict) or not isinstance(advisory.get("id"), str) or not advisory["id"].strip():
                raise ValueError(f"Malformed OSV advisory entry for {packages[index]['name']}")
            advisory_id = advisory["id"]
            if advisory_id not in seen_ids[index]:
                seen_ids[index].add(advisory_id)
                accumulated[index].append(advisory)
        token = result.get("next_page_token")
        if token is None:
            pending.pop(index, None)
        elif not isinstance(token, str) or not token:
            raise ValueError(f"Invalid OSV pagination token for {packages[index]['name']}")
        else:
            if token in seen_tokens[index]:
                raise ValueError(f"OSV pagination token repeated for {packages[index]['name']}")
            seen_tokens[index].add(token)
            pending[index] = token

    for index, result in enumerate(results):
        consume(index, result)

    page_count = 0
    while pending:
        if page_count >= max_pages:
            raise ValueError(f"OSV pagination exceeded the {max_pages}-page safety limit")
        page_count += 1
        indices = sorted(pending)
        follow_up = [{**queries[index], "page_token": pending[index]} for index in indices]
        response = request_fn(OSV_BATCH_API, payload={"queries": follow_up})
        page_results = response.get("results")
        if not isinstance(page_results, list) or len(page_results) != len(indices):
            raise ValueError("OSV follow-up response count does not match pending queries")
        for index, result in zip(indices, page_results):
            consume(index, result)

    return {"results": [{"vulns": vulns} for vulns in accumulated]}

def build_report(
    graph: dict[str, Any],
    metadata: list[dict[str, Any]],
    osv: dict[str, Any],
    archive_evidence: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    packages = load_hosted_packages(graph)
    if len(metadata) != len(packages):
        raise ValueError("pub.dev metadata count does not match the hosted dependency graph")
    if archive_evidence is not None and len(archive_evidence) != len(packages):
        raise ValueError("Archive evidence count does not match the hosted dependency graph")
    results = osv.get("results")
    if not isinstance(results, list) or len(results) != len(packages):
        raise ValueError("OSV response count does not match the hosted dependency graph")

    inventory = []
    evidence_items = archive_evidence if archive_evidence is not None else [{} for _ in packages]
    for package, record, advisory_result, archive_item in zip(packages, metadata, results, evidence_items):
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
        license_files = archive_item.get("license_files", [])
        inventory.append({
            **package,
            "license_expression": license_expression if isinstance(license_expression, str) and license_expression.strip() else None,
            "license_status": "declared" if isinstance(license_expression, str) and license_expression.strip() else "unknown",
            "license_evidence_status": "archive_text_found_requires_review" if any(item.get("status") == "read" for item in license_files) else "no_readable_license_file",
            "license_files": license_files,
            "archive_verified": archive_item.get("archive_verified"),
            "archive_sha256": archive_item.get("actual_archive_sha256"),
            "package_page": f"https://pub.dev/packages/{package['name']}/versions/{package['version']}",
            "repository": pubspec.get("repository") or pubspec.get("homepage"),
            "advisory_ids": sorted(advisory_ids),
            "osv_result_paginated": bool(advisory_result.get("next_page_token")),
        })

    unknown_licenses = [package["name"] for package in inventory if package["license_status"] == "unknown"]
    findings = [package for package in inventory if package["advisory_ids"]]
    license_text_groups = build_license_text_groups(inventory)
    paginated = [package["name"] for package in inventory if package["osv_result_paginated"]]
    sdk_packages = [
        {"name": package.get("name"), "version": package.get("version")}
        for package in graph.get("packages", []) if package.get("source") == "sdk"
    ]
    return {
        "schema_version": 2,
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "source_graph": "flutter pub deps --json",
        "sources": {
            "license_metadata": "https://pub.dev/api/packages/{name}/versions/{version}",
            "package_archives": "version-specific archive_url and archive_sha256 from pub.dev",
            "advisories": OSV_BATCH_API,
            "advisory_ecosystem": "Pub",
        },
        "summary": {
            "hosted_package_count": len(inventory),
            "declared_license_count": len(inventory) - len(unknown_licenses),
            "unknown_license_count": len(unknown_licenses),
            "packages_with_readable_license_files": sum(package["license_evidence_status"] == "archive_text_found_requires_review" for package in inventory),
            "packages_without_readable_license_files": sum(package["license_evidence_status"] == "no_readable_license_file" for package in inventory),
            "packages_with_advisories": len(findings),
            "advisory_count": sum(len(package["advisory_ids"]) for package in inventory),
            "osv_paginated_packages": paginated,
            "sdk_package_count": len(sdk_packages),
            "unique_readable_license_text_count": len(license_text_groups),
            "duplicate_readable_license_text_group_count": sum(len(group["package_refs"]) > 1 for group in license_text_groups),
        },
        "hosted_packages": inventory,
        "license_text_groups": license_text_groups,
        "sdk_packages": sdk_packages,
        "limitations": [
            "Publisher-declared pubspec license metadata is not an independent legal determination.",
            "Archive license/NOTICE text is raw evidence and requires human identification, compatibility review and notice-text review.",
            "A readable LICENSE file does not automatically resolve an unknown license expression or establish SPDX compatibility.",
            "Missing or unreadable license files remain unresolved; no license is inferred.",
            "OSV results cover known indexed advisories at retrieval time; an empty result is not proof of absence of vulnerabilities.",
            "OSV responses with pagination tokens are incomplete and require a follow-up query.",
            "Flutter/Dart SDK notices are separate from hosted Pub package metadata.",
        ],
    }


def audit(graph_path: Path, output_path: Path) -> dict[str, Any]:
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    packages = load_hosted_packages(graph)
    metadata = []
    archive_evidence = []
    for package in packages:
        url = PUB_VERSION_API.format(name=package["name"], version=package["version"])
        record = request_json(url)
        if record.get("version") != package["version"]:
            raise ValueError(f"pub.dev version mismatch for {package['name']} {package['version']}")
        metadata.append(record)
        archive_evidence.append(inspect_package_archive(package, record))

    osv_first_page = request_json(OSV_BATCH_API, payload={"queries": build_osv_queries(packages)})
    osv = collect_osv_batch_pages(packages, osv_first_page)
    report = build_report(graph, metadata, osv, archive_evidence)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", type=Path, default=Path("dependency-graph.json"))
    parser.add_argument("--output", type=Path, default=Path("dependency-audit-report.json"))
    args = parser.parse_args()
    try:
        report = audit(args.graph, args.output)
    except (OSError, ValueError, tarfile.TarError, urllib.error.URLError, json.JSONDecodeError) as exc:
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
