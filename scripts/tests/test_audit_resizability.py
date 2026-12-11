"""Behavioral regression tests for the portable candidate scanner."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import plistlib
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCANNER = ROOT / "skills/uikit-app-resizability/scripts/audit.py"
FIXTURES = Path(__file__).parent / "fixtures/resizability"
spec = importlib.util.spec_from_file_location("resizability_audit", SCANNER)
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


class CandidateScanTests(unittest.TestCase):
    def test_swift_and_multiline_objc_calls_have_locations(self):
        swift = scanner.audit(FIXTURES / "LegacyScreen.swift")
        objc = scanner.audit(FIXTURES / "LegacyController.m")
        self.assertEqual(2, sum(f["rule"] == "SCREEN.MAIN" for f in swift["findings"]))
        screen = [f for f in objc["findings"] if f["rule"] == "SCREEN.MAIN"]
        self.assertEqual(1, len(screen))
        self.assertEqual(9, screen[0]["line"])
        self.assertIn("[UIScreen", screen[0]["excerpt"])
        self.assertIn("IDIOM.USE", {f["rule"] for f in objc["findings"]})

    def test_legitimate_uses_stay_candidates_and_source_is_unchanged(self):
        path = FIXTURES / "IntentionalUsage.swift"
        before = path.read_bytes()
        report = scanner.audit(path)
        self.assertEqual(before, path.read_bytes())
        self.assertEqual({"IDIOM.USE", "ORIENTATION.USE", "SAFEAREA.FIXED_INSET", "SAFEAREA.INSETS"},
                         {f["rule"] for f in report["findings"]})
        self.assertTrue(all(f["review_status"] == "needs-review" for f in report["findings"]))
        self.assertEqual("not-run", report["validation"]["semantic_review"]["status"])

    def test_comments_and_literals_are_ignored_but_interpolation_is_scanned(self):
        report = scanner.audit(FIXTURES / "Strings.swift")
        self.assertEqual([8, 9], [f["line"] for f in report["findings"]])
        self.assertEqual(["SCREEN.MAIN", "SCREEN.MAIN"], [f["rule"] for f in report["findings"]])

    def test_nested_expression_and_multiline_raw_string(self):
        source = 'let x = ##"""\nliteral UIScreen.main\nvalue \\##(width(UIScreen.main.bounds, label: "text"))\n"""##\n'
        findings = scanner.source_findings(source, "Raw.swift")
        self.assertEqual(1, len(findings))
        self.assertEqual(3, findings[0]["line"])

    def test_objc_string_and_character_literal_are_not_code(self):
        source = 'NSString *s = @"UIScreen.main"; char slash = \'/\';\nCGFloat x = [UIScreen mainScreen].scale;\n'
        findings = scanner.source_findings(source, "Sample.m")
        self.assertEqual(1, len(findings))
        self.assertEqual(2, findings[0]["line"])

    def test_scene_callbacks_and_global_window_lookup(self):
        source = 'func applicationDidEnterBackground(_ app: UIApplication) {}\nlet w = UIApplication.shared.connectedScenes.first\n'
        findings = scanner.source_findings(source, "App.swift")
        self.assertEqual({"SCENE.APP_CALLBACK", "SCENE.GLOBAL_WINDOWS"}, {f["rule"] for f in findings})

    def test_objc_class_dot_properties_are_candidates(self):
        source = "UIWindow *w = UIApplication.sharedApplication.keyWindow;\nUIDeviceOrientation o = UIDevice.currentDevice.orientation;\n"
        findings = scanner.source_findings(source, "ModernSpelling.m")
        self.assertEqual({"SCENE.GLOBAL_WINDOWS", "ORIENTATION.USE"}, {f["rule"] for f in findings})

    def test_orientation_change_notifications_are_candidates(self):
        source = (
            "NotificationCenter.default.addObserver(self, selector: #selector(onRotate), "
            "name: UIDevice.orientationDidChangeNotification, object: nil)\n"
            "NSNotificationName legacy = UIDeviceOrientationDidChangeNotification;\n"
        )
        findings = scanner.source_findings(source, "Observer.swift")
        self.assertEqual(["ORIENTATION.USE", "ORIENTATION.USE"], [f["rule"] for f in findings])

    def test_objcpp_digit_separator_does_not_hide_following_calls(self):
        source = "unsigned n = 1'024;\nunsigned hex = 0xAB'CD;\nchar c = 'a';\nCGFloat scale = [UIScreen mainScreen].scale;\n"
        findings = scanner.source_findings(source, "Renderer.mm")
        self.assertEqual(1, len(findings))
        self.assertEqual(4, findings[0]["line"])

    def test_ids_are_stable_and_distinguish_same_line_occurrences(self):
        source = "let x = UIScreen.main.scale + UIScreen.main.scale\n"
        first = scanner.source_findings(source, "A.swift")
        self.assertEqual(first, scanner.source_findings(source, "A.swift"))
        self.assertEqual(2, len({f["id"] for f in first}))

    def test_file_input_does_not_scan_siblings(self):
        report = scanner.audit(FIXTURES / "LegacyScreen.swift")
        self.assertEqual(["LegacyScreen.swift"], report["inventory"]["scanned_files"])

    def test_zero_matches_does_not_claim_adaptivity_pass(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "Simple.swift"
            path.write_text("let value = 1\n")
            report = scanner.audit(path)
        self.assertEqual(0, report["summary"]["candidates"])
        self.assertEqual("pass", report["validation"]["scan"]["status"])
        self.assertEqual("not-run", report["validation"]["runtime"]["status"])
        self.assertIn("not an adaptivity pass", report["validation"]["scan"]["reason"])

    def test_exclusions_and_symlinks_are_reported(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Main.swift").write_text("let scale = UIScreen.main.scale")
            (root / "Pods").mkdir()
            (root / "Pods/Vendor.swift").write_text("let scale = UIScreen.main.scale")
            (root / "Generated").mkdir()
            (root / "Generated/Other.swift").write_text("let scale = UIScreen.main.scale")
            (root / "Link.swift").symlink_to(root / "Main.swift")
            report = scanner.audit(root, ["Generated/**"])
        self.assertEqual(["Main.swift"], report["inventory"]["scanned_files"])
        self.assertEqual({"Pods/", "Generated/", "Link.swift"},
                         {item["path"] for item in report["inventory"]["skipped"]})

    def test_invalid_encoding_is_visible_and_makes_scan_incomplete(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Good.swift").write_text("let value = 1")
            (root / "Unreadable.swift").write_bytes(b"\xff\xfe")
            report = scanner.audit(root)
        self.assertEqual("fail", report["validation"]["scan"]["status"])
        self.assertEqual(1, report["summary"]["read_errors"])
        self.assertEqual("Unreadable.swift", report["inventory"]["skipped"][0]["path"])

    def test_configuration_preserves_false_and_never_resolves_it(self):
        report = scanner.audit(FIXTURES)
        declarations = report["configuration_declarations"]
        plist_value = next(d for d in declarations if d["path"] == "Info.plist" and d["key"] == "UIRequiresFullScreen")
        self.assertIs(False, plist_value["value"])
        conditional = next(d for d in declarations if "[sdk=" in d["key"])
        self.assertEqual("27", conditional["value"])
        self.assertEqual("not-run", report["validation"]["resolved_configuration"]["status"])
        self.assertEqual(0, sum(d["value"] == "YES" for d in declarations))

    def test_quoted_pbx_conditional_setting(self):
        data = b'"INFOPLIST_KEY_UIRequiresFullScreen[sdk=iphoneos*]" = NO;\n'
        declarations = scanner.config_declarations(data, "project.pbxproj")
        self.assertEqual("INFOPLIST_KEY_UIRequiresFullScreen[sdk=iphoneos*]", declarations[0]["key"])
        self.assertEqual("NO", declarations[0]["value"])

    def test_setting_comments_do_not_create_or_change_declarations(self):
        source = b'/* UIRequiresFullScreen was removed */ OTHER_SETTING = YES;\nINFOPLIST_KEY_UIRequiresFullScreen = NO // keep this value\nINFOPLIST_FILE = "Folder//Info.plist"; /* comment */\n'
        declarations = scanner.config_declarations(source, "Project.xcconfig")
        self.assertEqual(["INFOPLIST_KEY_UIRequiresFullScreen", "INFOPLIST_FILE"], [d["key"] for d in declarations])
        self.assertEqual(["NO", "Folder//Info.plist"], [d["value"] for d in declarations])

    def test_multiline_orientation_array_is_preserved(self):
        source = b'INFOPLIST_KEY_UISupportedInterfaceOrientations_iPad = (\n "UIInterfaceOrientationPortrait",\n "UIInterfaceOrientationLandscapeLeft",\n);\n'
        declarations = scanner.config_declarations(source, "project.pbxproj")
        self.assertEqual(1, len(declarations))
        self.assertIn("UIInterfaceOrientationPortrait", declarations[0]["value"])
        self.assertIn("UIInterfaceOrientationLandscapeLeft", declarations[0]["value"])
        self.assertTrue(declarations[0]["value"].endswith(")"))

    def test_xcconfig_continuation_preserves_all_directions(self):
        source = b'INFOPLIST_KEY_UISupportedInterfaceOrientations_iPad = UIInterfaceOrientationPortrait \\\n UIInterfaceOrientationLandscapeLeft \\\n UIInterfaceOrientationLandscapeRight\n'
        declarations = scanner.config_declarations(source, "Project.xcconfig")
        self.assertEqual(1, len(declarations))
        for direction in ("Portrait", "LandscapeLeft", "LandscapeRight"):
            self.assertIn("UIInterfaceOrientation" + direction, declarations[0]["value"])

    def test_binary_plist_is_read(self):
        data = plistlib.dumps({"UIRequiresFullScreen": False}, fmt=plistlib.FMT_BINARY)
        self.assertIs(False, scanner.config_declarations(data, "Info.plist")[0]["value"])

    def test_bad_plist_is_recorded_without_crashing(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "Info.plist"
            path.write_text('<?xml version="1.0"?><plist><dict>')
            report = scanner.audit(path)
        self.assertEqual("fail", report["validation"]["scan"]["status"])
        self.assertEqual(1, report["summary"]["read_errors"])


class CommandLineTests(unittest.TestCase):
    def test_standalone_installed_script_emits_json(self):
        with TemporaryDirectory() as directory:
            standalone = Path(directory) / "audit.py"
            standalone.write_bytes(SCANNER.read_bytes())
            result = subprocess.run([sys.executable, str(standalone), str(FIXTURES), "--format", "json"],
                                    capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(1, report["schema_version"])
        self.assertGreater(report["summary"]["candidates"], 0)

    def test_markdown_includes_coverage_and_not_run_states(self):
        text = scanner.markdown(scanner.audit(FIXTURES / "IntentionalUsage.swift"))
        for expected in ("## File coverage", "needs-review", "not-run", "IntentionalUsage.swift", "## Limits"):
            self.assertIn(expected, text)

    def test_output_cannot_overwrite_existing_source_or_report(self):
        with TemporaryDirectory() as directory:
            report = Path(directory) / "report.md"
            report.write_text("keep this report")
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                scanner.main([str(FIXTURES), "--output", str(report)])
            self.assertEqual(2, error.exception.code)
            self.assertEqual("keep this report", report.read_text())
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                scanner.main([str(FIXTURES), "--output", str(Path(directory) / "New.swift")])
            self.assertFalse((Path(directory) / "New.swift").exists())

    def test_explicit_report_output_does_not_edit_inputs(self):
        before = {p.name: p.read_bytes() for p in FIXTURES.iterdir() if p.is_file()}
        with TemporaryDirectory() as directory:
            report = Path(directory) / "report.json"
            self.assertEqual(0, scanner.main([str(FIXTURES), "--format", "json", "--output", str(report)]))
            self.assertEqual(1, json.loads(report.read_text())["schema_version"])
        self.assertEqual(before, {p.name: p.read_bytes() for p in FIXTURES.iterdir() if p.is_file()})

    def test_empty_scope_is_not_a_success(self):
        with TemporaryDirectory() as directory, redirect_stdout(io.StringIO()) as stdout:
            self.assertEqual(2, scanner.main([directory, "--format", "json"]))
            report = json.loads(stdout.getvalue())
        self.assertEqual("fail", report["validation"]["scan"]["status"])


if __name__ == "__main__":
    unittest.main()
