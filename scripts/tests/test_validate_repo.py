"""Validator regressions. Run from the repo root:

    python3 -m unittest discover -s scripts/tests -t scripts/tests
"""
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import validate_repo  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


class TrueBranchTests(unittest.TestCase):
    def test_elseif_is_not_the_true_branch(self):
        branches = validate_repo.true_branches(fixture("elseif_available.swift"), "IOS27_1_SDK")
        self.assertEqual(len(branches), 1)
        self.assertIn("UIHingeInteraction()", branches[0])
        self.assertNotIn("#available", branches[0])
        self.assertNotIn("#elseif", branches[0])

    def test_nested_else_does_not_end_the_outer_branch(self):
        branches = validate_repo.true_branches(fixture("nested_if_else.swift"), "IOS27_1_SDK")
        self.assertEqual(len(branches), 1)
        self.assertIn("UIHingeInteraction()", branches[0])
        self.assertIn("#available", branches[0])

    def test_elseif_flag_is_a_true_branch(self):
        branches = validate_repo.true_branches(fixture("elseif_flag.swift"), "IOS27_1_SDK")
        self.assertEqual(len(branches), 1)
        self.assertIn("UIArrangementViewController()", branches[0])
        self.assertNotIn("skipped", branches[0])

    def test_else_of_negated_flag_is_a_true_branch(self):
        branches = validate_repo.true_branches(fixture("negated_else.swift"), "IOS27_1_SDK")
        self.assertEqual(len(branches), 1)
        self.assertIn("UIHingeInteraction()", branches[0])
        self.assertNotIn("skipped", branches[0])

    def test_parenthesized_negation_and_word_boundary(self):
        src = fixture("paren_negation.swift")
        text = "\n".join(validate_repo.true_branches(src, "IOS27_1_SDK"))
        self.assertIn("UIArrangementViewController()", text)
        self.assertIn("let ok = 1", text)
        self.assertNotIn("UIHingeInteraction()", text)
        self.assertNotIn("UIOverlayArrangement()", text)
        self.assertNotIn("UISplitArrangement()", text)
        issues = validate_repo.ios27_availability_issues(src)
        self.assertTrue(any("UIArrangementViewController" in issue for issue in issues), issues)
        self.assertFalse(any("UIHingeInteraction" in issue for issue in issues), issues)
        self.assertFalse(any("UIOverlayArrangement" in issue for issue in issues), issues)
        self.assertFalse(any("UISplitArrangement" in issue for issue in issues), issues)


class AvailabilityTests(unittest.TestCase):
    def issues(self, name):
        fn = getattr(validate_repo, "ios27_availability_issues", None)
        if fn is None:
            self.fail("ios27_availability_issues is not implemented")
        return fn(fixture(name))

    def assert_symbol(self, name, symbol):
        issues = self.issues(name)
        self.assertTrue(issues, f"{name}: expected {symbol} to be reported")
        self.assertTrue(
            any(symbol in issue and "27.1" in issue for issue in issues),
            issues,
        )

    def test_elseif_available_does_not_cover_true_branch(self):
        self.assert_symbol("elseif_available.swift", "UIHingeInteraction")

    def test_available_elsewhere_does_not_cover_symbol(self):
        self.assert_symbol("available_elsewhere.swift", "UIArrangementViewController")

    def test_symbol_in_available_else_is_uncovered(self):
        self.assert_symbol("symbol_in_available_else.swift", "UIHingeInteraction")

    def test_nested_else_does_not_cover_sibling_arm(self):
        self.assert_symbol("nested_if_else.swift", "UIHingeInteraction")

    def test_elseif_flag_branch_requires_coverage(self):
        self.assert_symbol("elseif_flag.swift", "UIArrangementViewController")

    def test_negated_else_branch_requires_coverage(self):
        self.assert_symbol("negated_else.swift", "UIHingeInteraction")

    def test_guard_else_is_the_unavailable_path(self):
        self.assert_symbol("guard_else_uncovered.swift", "UIHingeInteraction")

    def test_attribute_does_not_cover_the_next_type(self):
        issues = self.issues("attribute_stops_at_declaration.swift")
        self.assertTrue(any("UIArrangementViewController" in issue for issue in issues), issues)
        self.assertFalse(any("UIHinge" in issue for issue in issues), issues)

    def test_if_available_covers_body(self):
        self.assertEqual(self.issues("covered_if.swift"), [])

    def test_attribute_covers_signature_and_body(self):
        self.assertEqual(self.issues("covered_attribute.swift"), [])

    def test_guard_available_covers_the_rest_of_the_scope(self):
        self.assertEqual(self.issues("guard_covers_rest.swift"), [])

    def test_strings_and_comments_are_not_uses_but_interpolation_is(self):
        issues = self.issues("string_and_comment.swift")
        self.assertTrue(any("UIHinge" in issue for issue in issues), issues)
        self.assertFalse(any("UIHingeInteraction" in issue for issue in issues), issues)
        self.assertFalse(any("UIArrangementViewController" in issue for issue in issues), issues)

    def test_enclosing_attribute_outside_the_if(self):
        self.assertEqual(self.issues("attribute_outside_if.swift"), [])

    def test_braceless_attribute_stops_after_the_declaration(self):
        issues = self.issues("braceless_attribute.swift")
        self.assertTrue(any("UIArrangementViewController" in issue for issue in issues), issues)
        self.assertFalse(any("DeviceHinge" in issue for issue in issues), issues)

    def test_extended_symbols_need_coverage(self):
        src = """
#if IOS27_1_SDK
host.updateArrangement(.automatic)
_ = UISceneAccessory.cameraCapture(sceneConfiguration: config)
let edge: UIVerticalBarEdge = .leading
navigationItem.verticalBarCompressionBehavior = .prefersBarItems
#endif
"""
        issues = validate_repo.ios27_availability_issues(src)
        for symbol in ("updateArrangement", "UISceneAccessory", "UIVerticalBarEdge", "prefersBarItems"):
            self.assertTrue(any(symbol in issue for issue in issues), (symbol, issues))

    def test_real_demo_sources_are_covered(self):
        fn = getattr(validate_repo, "ios27_availability_issues", None)
        if fn is None:
            self.fail("ios27_availability_issues is not implemented")
        failures = []
        for path in sorted((ROOT / "Demos").rglob("*.swift")):
            issues = fn(path.read_text(encoding="utf-8"))
            for issue in issues:
                failures.append(f"{path.relative_to(ROOT)}: {issue}")
        self.assertEqual(failures, [])


class XcconfigAttachmentTests(unittest.TestCase):
    def issues(self, pbxproj_name, yml_name, project="App"):
        fn = getattr(validate_repo, "xcconfig_attachment_issues", None)
        if fn is None:
            self.fail("xcconfig_attachment_issues is not implemented")
        return fn(fixture(pbxproj_name), fixture(yml_name), project)

    def test_target_level_attachment_passes(self):
        self.assertEqual(
            self.issues("target_level_ok.pbxproj", "target_level_ok.project.yml"),
            [],
        )

    def test_project_level_xcconfig_fails(self):
        issues = self.issues("project_level_xcconfig.pbxproj", "target_level_ok.project.yml")
        self.assertTrue(issues, issues)
        blob = "\n".join(issues)
        self.assertIn("IOS27_1.xcconfig", blob)
        self.assertIn("project-level", blob)
        self.assertIn("Debug-27.1", blob)

    def test_non_debug_27_config_cannot_attach_sdk_file(self):
        pbxproj = fixture("target_level_ok.pbxproj").replace(
            "777777777777777777777777 /* Debug */ = {\n\t\t\tisa = XCBuildConfiguration;\n\t\t\tbuildSettings = {",
            "777777777777777777777777 /* Debug */ = {\n\t\t\tisa = XCBuildConfiguration;\n\t\t\tbaseConfigurationReference = 222222222222222222222222 /* IOS27_1.xcconfig */;\n\t\t\tbuildSettings = {",
            1,
        )
        fn = validate_repo.xcconfig_attachment_issues
        issues = fn(pbxproj, fixture("target_level_ok.project.yml"), "App")
        blob = "\n".join(issues)
        self.assertIn("IOS27_1.xcconfig", blob)
        self.assertIn("Debug", blob)
        self.assertTrue(any("target" in issue and "Debug-27.1" not in issue.split("attaches")[0] for issue in issues) or "only Debug-27.1" in blob)

    def test_literal_conditions_override_xcconfig(self):
        issues = self.issues("literal_conditions.pbxproj", "target_level_ok.project.yml")
        blob = "\n".join(issues)
        self.assertIn("$(inherited)", blob)
        self.assertIn("DEBUG", blob)
        self.assertIn("DEBUG IOS27_1_SDK", blob)

    def test_project_yml_level_and_literal(self):
        issues = self.issues("target_level_ok.pbxproj", "project_level.project.yml")
        blob = "\n".join(issues)
        self.assertIn("project.yml", blob)
        self.assertIn("IOS27_1.xcconfig", blob)
        self.assertIn("project", blob.lower())
        self.assertIn("$(inherited)", blob)
        self.assertIn("DEBUG", blob)

    def test_project_debug_27_requires_debug_xcconfig(self):
        pbxproj = fixture("target_level_ok.pbxproj").replace(
            """		666666666666666666666666 /* Debug-27.1 */ = {
			isa = XCBuildConfiguration;
			baseConfigurationReference = 111111111111111111111111 /* Debug.xcconfig */;
""",
            """		666666666666666666666666 /* Debug-27.1 */ = {
			isa = XCBuildConfiguration;
""",
            1,
        )
        yml = fixture("target_level_ok.project.yml").replace(
            '  "Debug-27.1": Debug.xcconfig\n',
            '  "Debug-27.1": Other.xcconfig\n',
            1,
        )
        issues = validate_repo.xcconfig_attachment_issues(pbxproj, yml, "App")
        blob = "\n".join(issues)
        self.assertIn("Debug.xcconfig", blob)
        self.assertIn("project-level", blob)
        self.assertIn("project.yml", blob)
        self.assertTrue(any("Debug-27.1" in issue and "Debug.xcconfig" in issue for issue in issues), issues)

    def test_conditional_compilation_conditions_are_checked(self):
        needle = (
            '\t\t\t\tSWIFT_ACTIVE_COMPILATION_CONDITIONS = "$(inherited)";\n'
            '\t\t\t};\n'
            '\t\t\tname = "Debug-27.1";'
        )
        pbxproj = fixture("target_level_ok.pbxproj")
        index = pbxproj.rfind(needle)
        self.assertNotEqual(index, -1)
        pbxproj = pbxproj[:index] + (
            '\t\t\t\tSWIFT_ACTIVE_COMPILATION_CONDITIONS = "$(inherited)";\n'
            '\t\t\t\tSWIFT_ACTIVE_COMPILATION_CONDITIONS[sdk=iphonesimulator*] = DEBUG;\n'
            '\t\t\t};\n'
            '\t\t\tname = "Debug-27.1";'
        ) + pbxproj[index + len(needle):]
        yml = fixture("target_level_ok.project.yml").replace(
            '          SWIFT_ACTIVE_COMPILATION_CONDITIONS: "$(inherited)"\n',
            '          SWIFT_ACTIVE_COMPILATION_CONDITIONS: "$(inherited)"\n'
            '          SWIFT_ACTIVE_COMPILATION_CONDITIONS[sdk=iphonesimulator*]: DEBUG\n',
            1,
        )
        issues = validate_repo.xcconfig_attachment_issues(pbxproj, yml, "App")
        blob = "\n".join(issues)
        self.assertIn("sdk=iphonesimulator*", blob)
        self.assertIn("DEBUG", blob)
        self.assertIn("$(inherited)", blob)
        self.assertIn("project.yml", blob)

    def test_sdk_xcconfig_keeps_inherited_debug(self):
        fn = getattr(validate_repo, "xcconfig_flag_issues", None)
        if fn is None:
            self.fail("xcconfig_flag_issues is not implemented")
        dropped = "SWIFT_ACTIVE_COMPILATION_CONDITIONS = IOS27_1_SDK\n"
        debug_ok = "SWIFT_ACTIVE_COMPILATION_CONDITIONS = DEBUG\n"
        ios_ok = "SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited) IOS27_1_SDK\n"
        debug_comment = (
            "// DEBUG stays in the comment only\n"
            "SWIFT_ACTIVE_COMPILATION_CONDITIONS = $(inherited)\n"
        )
        dropped_issues = fn(dropped, debug_ok)
        self.assertTrue(any("$(inherited)" in issue and "IOS27_1_SDK" in issue for issue in dropped_issues), dropped_issues)
        debug_issues = fn(ios_ok, debug_comment)
        self.assertTrue(any("DEBUG" in issue for issue in debug_issues), debug_issues)
        self.assertEqual(fn(ios_ok, debug_ok), [])
        self.assertEqual(
            fn(
                (ROOT / "Demos/Config/IOS27_1.xcconfig").read_text(encoding="utf-8"),
                (ROOT / "Demos/Config/Debug.xcconfig").read_text(encoding="utf-8"),
            ),
            [],
        )

    def test_real_demo_projects_pass(self):
        fn = getattr(validate_repo, "xcconfig_attachment_issues", None)
        if fn is None:
            self.fail("xcconfig_attachment_issues is not implemented")
        failures = []
        for name in ("UIKitDemo", "SwiftUIDemo"):
            pbxproj = (ROOT / f"Demos/{name}/{name}.xcodeproj/project.pbxproj").read_text(encoding="utf-8")
            yml = (ROOT / f"Demos/{name}/project.yml").read_text(encoding="utf-8")
            failures.extend(fn(pbxproj, yml, name))
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main()
