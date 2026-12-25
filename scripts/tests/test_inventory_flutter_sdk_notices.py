import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from inventory_flutter_sdk_notices import build_report


class SdkNoticeInventoryTests(unittest.TestCase):
    def make_sdk(self, root: Path) -> None:
        (root / "LICENSE").write_text("Flutter license evidence\n", encoding="utf-8")
        dart = root / "bin" / "cache" / "dart-sdk"
        dart.mkdir(parents=True)
        (dart / "LICENSE").write_text("Dart license evidence\n", encoding="utf-8")

    def test_reads_flutter_and_bundled_dart_license_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            report = build_report(root)
            self.assertEqual(report["summary"]["readable_count"], 2)
            self.assertEqual(report["summary"]["required_license_roots_present"], {
                "flutter_sdk": True, "dart_sdk": True
            })
            self.assertEqual(len(report["files"][0]["sha256"]), 64)
            self.assertIn("text", report["files"][0])

    def test_does_not_follow_symlinked_candidates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            external = root.parent / "external-license.txt"
            external.write_text("outside", encoding="utf-8")
            (root / "NOTICE").symlink_to(external)
            report = build_report(root)
            notice = next(item for item in report["files"] if item["path"] == "flutter_sdk/NOTICE")
            self.assertEqual(notice["status"], "not_regular_file")

    def test_oversized_candidate_is_recorded_without_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_sdk(root)
            (root / "NOTICE").write_bytes(b"x" * (1024 * 1024 + 1))
            report = build_report(root)
            notice = next(item for item in report["files"] if item["path"] == "flutter_sdk/NOTICE")
            self.assertEqual(notice["status"], "oversized")
            self.assertNotIn("text", notice)

    def test_missing_dart_root_is_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "LICENSE").write_text("Flutter license evidence", encoding="utf-8")
            report = build_report(root)
            self.assertFalse(report["summary"]["required_license_roots_present"]["dart_sdk"])
            self.assertTrue(any(item["status"] == "missing_root" for item in report["files"]))


if __name__ == "__main__":
    unittest.main()
