"""Behavioral regression tests for the SwiftUI iPhone Duo candidate scanner."""
import importlib.util
from pathlib import Path
import plistlib
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCANNER = ROOT / "skills/swiftui-iphone-duo/scripts/audit_swiftui.py"
spec = importlib.util.spec_from_file_location("swiftui_duo_audit", SCANNER)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SwiftUIDuoAuditTests(unittest.TestCase):
    def test_reports_location_and_rule_without_raw_source(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "ContentView.swift").write_text(
                "struct V {\n"
                "    let stale = UIScreen.main.bounds\n"
                "    let edge = Color.red.ignoresSafeArea()\n"
                "    let fixed = Text(\"Hi\").frame(width: 390)\n"
                "    let crop = Image(\"hero\").scaledToFill()\n"
                "}\n",
                encoding="utf-8",
            )
            report = audit.scan(root)
            self.assertEqual(report["files_scanned"], 1)
            self.assertEqual(
                [(hit["rule"], hit["path"], hit["line"]) for hit in report["hits"]],
                [
                    ("screen-singleton", "ContentView.swift", 2),
                    ("custom-edge", "ContentView.swift", 3),
                    ("screen-constant", "ContentView.swift", 4),
                    ("crop", "ContentView.swift", 5),
                ],
            )
            self.assertNotIn("let stale", str(report))

    def test_prunes_generated_dirs_and_symlinks(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Pods").mkdir()
            (root / "Pods/Old.swift").write_text("UIScreen.main", encoding="utf-8")
            (root / "Local.swift").write_text(
                "let orientation = window.windowScene?.interfaceOrientation",
                encoding="utf-8",
            )
            (root / "Mirror.swift").symlink_to(root / "Local.swift")
            report = audit.scan(root)
            self.assertEqual(report["files_scanned"], 1)
            self.assertEqual([hit["path"] for hit in report["hits"]], ["Local.swift"])

    def test_reads_binary_plist_and_marks_converted_line(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Info.plist").write_bytes(
                plistlib.dumps({"UIRequiresFullScreen": True}, fmt=plistlib.FMT_BINARY)
            )
            report = audit.scan(root)
            self.assertEqual(
                [(hit["rule"], hit["line_kind"]) for hit in report["hits"]],
                [("full-screen-config", "converted-plist")],
            )


if __name__ == "__main__":
    unittest.main()
