import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audit_flutter_dependencies import build_osv_queries, build_report, load_hosted_packages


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


if __name__ == "__main__":
    unittest.main()
