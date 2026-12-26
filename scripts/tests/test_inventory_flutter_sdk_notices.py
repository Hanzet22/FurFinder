import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from inventory_flutter_sdk_notices import MAX_FILE_BYTES, build_report


class SdkNoticeInventoryTests(unittest.TestCase):
    def make_sdk(self, root: Path) -> None:
        (root / "LICENSE").write_text("Flutter license evidence\n", encoding="utf-8")
        sdk_roots = {
            "bin/cache/dart-sdk": "Dart license evidence",
            "packages/flutter": "Flutter package license evidence",
            "packages/flutter_test": "Flutter test package license evidence",
            "packages/flutter_localizations": "Flutter localization package license evidence",
            "bin/cache/pkg/sky_engine": "Sky engine license evidence",
        }
        for relative, text in sdk_roots.items():
            package_root = root / relative
            package_root.mkdir(parents=True)
            (package_root / "LICENSE").write_text(text + "\n", encoding="utf-8")

    def test_reads_required_flutter_dart_framework_and_engine_license_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            report = build_report(root)
            self.assertEqual(report["summary"]["readable_count"], 6)
            self.assertEqual(report["summary"]["required_license_roots_present"], {
                "flutter_sdk": True,
                "dart_sdk": True,
                "flutter_package": True,
                "sky_engine_package": True,
            })
            self.assertEqual(report["summary"]["optional_package_roots_status"], {
                "flutter_test_package": "readable_license",
                "flutter_localizations_package": "readable_license",
            })
            self.assertEqual(len(report["files"][0]["sha256"]), 64)
            self.assertIn("text", report["files"][0])

    def test_reads_large_sky_engine_license_within_two_mib_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            payload = b"engine notice evidence\n" * ((MAX_FILE_BYTES // 2) // 22)
            sky_license = root / "bin/cache/pkg/sky_engine/LICENSE"
            sky_license.write_bytes(payload)
            report = build_report(root)
            item = next(item for item in report["files"] if item["path"] == "sky_engine_package/LICENSE")
            self.assertEqual(item["status"], "read")
            self.assertEqual(item["byte_count"], len(payload))
            self.assertEqual(report["summary"]["required_license_roots_present"]["sky_engine_package"], True)

    def test_optional_package_roots_without_license_candidates_do_not_fail_required_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            for relative in ("packages/flutter_test", "packages/flutter_localizations"):
                (root / relative / "LICENSE").unlink()
            report = build_report(root)
            self.assertTrue(all(report["summary"]["required_license_roots_present"].values()))
            self.assertEqual(report["summary"]["optional_package_roots_status"], {
                "flutter_test_package": "no_license_candidate",
                "flutter_localizations_package": "no_license_candidate",
            })

    def test_does_not_follow_symlinked_candidates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            external = root / "external.txt"
            external.write_text("outside", encoding="utf-8")
            (root / "NOTICE").symlink_to(external)
            report = build_report(root)
            notice = next(item for item in report["files"] if item["path"] == "flutter_sdk/NOTICE")
            self.assertEqual(notice["status"], "not_regular_file")

    def test_oversized_candidate_is_recorded_without_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            (root / "NOTICE").write_bytes(b"x" * (MAX_FILE_BYTES + 1))
            report = build_report(root)
            notice = next(item for item in report["files"] if item["path"] == "flutter_sdk/NOTICE")
            self.assertEqual(notice["status"], "oversized")
            self.assertNotIn("text", notice)

    def test_missing_dart_root_fails_required_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "LICENSE").write_text("Flutter license evidence", encoding="utf-8")
            for relative in ("packages/flutter", "packages/flutter_test", "packages/flutter_localizations", "bin/cache/pkg/sky_engine"):
                package_root = root / relative
                package_root.mkdir(parents=True)
                (package_root / "LICENSE").write_text("SDK package license", encoding="utf-8")
            report = build_report(root)
            self.assertFalse(report["summary"]["required_license_roots_present"]["dart_sdk"])
            self.assertEqual(report["summary"]["optional_package_roots_status"]["flutter_test_package"], "readable_license")
            self.assertTrue(any(item["status"] == "missing_root" for item in report["files"]))


if __name__ == "__main__":
    unittest.main()
