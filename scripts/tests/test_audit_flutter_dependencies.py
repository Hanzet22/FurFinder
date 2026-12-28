import io
import sys
import tarfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audit_flutter_dependencies import (
    build_osv_queries,
    build_report,
    collect_osv_batch_pages,
    extract_license_files,
    load_hosted_packages,
)


class DependencyAuditTests(unittest.TestCase):
    def setUp(self):
        self.graph = {
            "packages": [
                {"name": "flutter", "version": "0.0.0", "source": "sdk", "kind": "direct"},
                {"name": "zeta", "version": "2.0.0", "source": "hosted", "kind": "transitive"},
                {"name": "alpha", "version": "1.2.3", "source": "hosted", "kind": "direct"},
            ]
        }

    def test_only_hosted_packages_are_audited_in_stable_order(self):
        packages = load_hosted_packages(self.graph)
        self.assertEqual([p["name"] for p in packages], ["alpha", "zeta"])
        self.assertEqual(len(build_osv_queries(packages)), 2)

    def test_osv_queries_use_pub_ecosystem_and_exact_locked_versions(self):
        queries = build_osv_queries(load_hosted_packages(self.graph))
        self.assertEqual(queries[0], {
            "package": {"name": "alpha", "ecosystem": "Pub"},
            "version": "1.2.3",
        })

    def test_report_preserves_unknown_license_and_advisory_findings(self):
        packages = load_hosted_packages(self.graph)
        metadata = [
            {"version": "1.2.3", "pubspec": {"license": "BSD-3-Clause", "repository": "https://example.org/alpha"}},
            {"version": "2.0.0", "pubspec": {}},
        ]
        osv = {"results": [
            {"vulns": [{"id": "GHSA-EXAMPLE-0000"}]},
            {"vulns": []},
        ]}
        report = build_report(self.graph, metadata, osv)
        self.assertEqual(report["summary"]["hosted_package_count"], 2)
        self.assertEqual(report["summary"]["declared_license_count"], 1)
        self.assertEqual(report["summary"]["unknown_license_count"], 1)
        self.assertEqual(report["summary"]["packages_with_advisories"], 1)
        self.assertEqual(report["hosted_packages"][0]["advisory_ids"], ["GHSA-EXAMPLE-0000"])
        self.assertIsNone(report["hosted_packages"][1]["license_expression"])

    def test_report_groups_identical_license_text_by_sha256_without_classifying_it(self):
        from audit_flutter_dependencies import build_license_text_groups

        packages = load_hosted_packages(self.graph)
        evidence = [
            {"path": "LICENSE", "status": "read", "encoding": "utf8", "sha256": "a" * 64, "byte_count": 12},
            {"path": "NOTICE", "status": "read", "encoding": "utf8", "sha256": "b" * 64, "byte_count": 20},
        ]
        inventory = [
            {"name": packages[0]["name"], "version": packages[0]["version"], "license_files": evidence[:1]},
            {"name": packages[1]["name"], "version": packages[1]["version"], "license_files": evidence[:1]},
        ]
        groups = build_license_text_groups(inventory)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["sha256"], "a" * 64)
        self.assertEqual(len(groups[0]["package_refs"]), 2)
        self.assertNotIn("spdx", groups[0])
        self.assertNotIn("license_expression", groups[0])

    def test_license_text_groups_ignore_unreadable_or_non_utf8_candidates(self):
        from audit_flutter_dependencies import build_license_text_groups

        inventory = [{
            "name": "alpha",
            "version": "1.2.3",
            "license_files": [
                {"path": "LICENSE", "status": "oversized", "sha256": "a" * 64, "byte_count": 10},
                {"path": "COPYING", "status": "read", "encoding": "non_utf8", "sha256": "b" * 64, "byte_count": 10},
            ],
        }]
        self.assertEqual(build_license_text_groups(inventory), [])

    def test_report_marks_osv_pagination_as_incomplete(self):
        metadata = [{"version": "1.2.3", "pubspec": {}}, {"version": "2.0.0", "pubspec": {}}]
        osv = {"results": [{"vulns": [], "next_page_token": "next"}, {"vulns": []}]}
        report = build_report(self.graph, metadata, osv)
        self.assertEqual(report["summary"]["osv_paginated_packages"], ["alpha"])

    def test_report_rejects_misaligned_osv_response(self):
        with self.assertRaises(ValueError):
            build_report(self.graph, [], {"results": []})

    def test_report_rejects_non_list_osv_vulnerabilities(self):
        metadata = [
            {"version": "1.2.3", "pubspec": {"license": "BSD-3-Clause"}},
            {"version": "2.0.0", "pubspec": {"license": "MIT"}},
        ]
        osv = {"results": [{"vulns": "not-a-list"}, {"vulns": []}]}
        with self.assertRaisesRegex(ValueError, "Invalid OSV vulnerabilities list"):
            build_report(self.graph, metadata, osv)

    def test_report_rejects_advisory_without_identifier(self):
        metadata = [
            {"version": "1.2.3", "pubspec": {"license": "BSD-3-Clause"}},
            {"version": "2.0.0", "pubspec": {"license": "MIT"}},
        ]
        osv = {"results": [{"vulns": [{"summary": "missing id"}]}, {"vulns": []}]}
        with self.assertRaisesRegex(ValueError, "Malformed OSV advisory entry"):
            build_report(self.graph, metadata, osv)


    def test_osv_batch_pagination_follows_only_pending_queries_and_accumulates_pages(self):
        packages = load_hosted_packages(self.graph)
        calls = []
        pages = [
            {"results": [{"vulns": [{"id": "OSV-1"}]}, {"vulns": [], "next_page_token": "zeta-page-1"}]},
            {"results": [{"vulns": [{"id": "OSV-2"}], "next_page_token": "zeta-page-2"}]},
            {"results": [{"vulns": [{"id": "OSV-3"}]}]},
        ]

        def fake_request(url, *, payload=None):
            calls.append(payload)
            return pages.pop(0)

        resolved = collect_osv_batch_pages(
            packages,
            {"results": [{"vulns": [{"id": "OSV-1"}]}, {"vulns": [], "next_page_token": "zeta-page-1"}]},
            request_fn=fake_request,
        )
        self.assertEqual([item["id"] for item in resolved["results"][1]["vulns"]], ["OSV-2", "OSV-3"])
        self.assertEqual(calls[0]["queries"], [{
            "package": {"name": "zeta", "ecosystem": "Pub"},
            "version": "2.0.0",
            "page_token": "zeta-page-1",
        }])
        self.assertEqual(calls[1]["queries"][0]["page_token"], "zeta-page-2")
        self.assertEqual([item["id"] for item in resolved["results"][0]["vulns"]], ["OSV-1"])

    def test_osv_batch_pagination_rejects_repeated_tokens(self):
        packages = load_hosted_packages(self.graph)
        with self.assertRaisesRegex(ValueError, "pagination token repeated"):
            collect_osv_batch_pages(
                packages,
                {"results": [{"vulns": [], "next_page_token": "repeat"}, {"vulns": []}]},
                request_fn=lambda url, *, payload: {"results": [{"vulns": [], "next_page_token": "repeat"}]},
            )

    def test_osv_batch_pagination_enforces_page_limit(self):
        packages = load_hosted_packages(self.graph)
        with self.assertRaisesRegex(ValueError, "safety limit"):
            collect_osv_batch_pages(
                packages,
                {"results": [{"vulns": [], "next_page_token": "page-1"}, {"vulns": []}]},
                request_fn=lambda url, *, payload: {"results": [{"vulns": [], "next_page_token": "page-2"}]},
                max_pages=1,
            )

    def test_osv_batch_pagination_rejects_misaligned_follow_up(self):
        packages = load_hosted_packages(self.graph)
        with self.assertRaisesRegex(ValueError, "follow-up response count"):
            collect_osv_batch_pages(
                packages,
                {"results": [{"vulns": [], "next_page_token": "page-1"}, {"vulns": []}]},
                request_fn=lambda url, *, payload: {"results": []},
            )

    def test_extracts_license_text_and_hash_without_writing_archive_paths(self):
        payload = b"Example license text\n"
        archive_bytes = io.BytesIO()
        with tarfile.open(fileobj=archive_bytes, mode="w:gz") as archive:
            for name, content in [
                ("package/LICENSE", payload),
                ("package/README.md", b"not a license"),
            ]:
                info = tarfile.TarInfo(name)
                info.size = len(content)
                archive.addfile(info, io.BytesIO(content))
        files = extract_license_files(archive_bytes.getvalue())
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0]["path"], "package/LICENSE")
        self.assertEqual(files[0]["text"], payload.decode())
        self.assertEqual(files[0]["status"], "read")
        self.assertEqual(files[0]["byte_count"], len(payload))
        self.assertEqual(len(files[0]["sha256"]), 64)

    def test_oversized_license_candidate_is_not_read(self):
        archive_bytes = io.BytesIO()
        payload = b"x" * (256 * 1024 + 1)
        with tarfile.open(fileobj=archive_bytes, mode="w:gz") as archive:
            info = tarfile.TarInfo("package/LICENSE")
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
        files = extract_license_files(archive_bytes.getvalue())
        self.assertEqual(files[0]["status"], "oversized")
        self.assertNotIn("text", files[0])


if __name__ == "__main__":
    unittest.main()
