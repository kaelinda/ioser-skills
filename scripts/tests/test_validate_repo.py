"""Validator regressions. Run from the repo root:

    python3 -m unittest discover -s scripts/tests -t scripts/tests
"""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import validate_repo  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def fixture(name):
    return (FIXTURES / name).read_text(encoding="utf-8")


class SkillPackageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, path, contents):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(contents.encode("utf-8") if isinstance(contents, str) else contents)
        return target

    def make_skill(self, name="new-skill", body="[Reference](reference.md)", files=None):
        self.write(
            f"skills/{name}/SKILL.md",
            f"---\nname: {name}\ndescription: >-\n  Audit an app when its layout changes.\n---\n\n# Skill\n\n{body}\n",
        )
        for path, contents in ({"reference.md": "# Reference\n"} if files is None else files).items():
            self.write(f"skills/{name}/{path}", contents)
        return self.root / "skills" / name

    def mirror(self, name="new-skill"):
        target = self.root / ".agents/skills" / name
        shutil.copytree(self.root / "skills" / name, target, symlinks=True)
        return target

    def issues(self):
        return validate_repo.skill_package_issues(self.root)

    def test_discovers_new_skills_without_a_hardcoded_list(self):
        for name in ("custom-audit", "another-skill"):
            self.make_skill(name)
            self.mirror(name)
        self.assertEqual(self.issues(), [])

    def test_new_skill_requires_a_mirror(self):
        self.make_skill("existing")
        self.mirror("existing")
        self.make_skill("new-audit")
        self.assertIn("Missing real mirror directory: .agents/skills/new-audit", self.issues())

    def test_nested_references_scripts_and_binary_assets_are_installable(self):
        self.make_skill(
            body="[Guide](references/nested/deep%20guide.md#steps)\n[Script](scripts/audit.py)",
            files={
                "references/nested/deep guide.md": "# Steps\n[Entry](../../SKILL.md?view=1#skill)\n![Image](../../assets/example.bin)",
                "scripts/audit.py": "print('audit')\n",
                "assets/example.bin": b"\x00\xff\x89\r\n",
            },
        )
        self.mirror()
        self.assertEqual(self.issues(), [])

    def test_missing_nested_mirror_resource_is_reported(self):
        self.make_skill(files={"references/nested/guide.md": "# Guide\n"}, body="[Guide](references/nested/guide.md)")
        mirror = self.mirror()
        (mirror / "references/nested/guide.md").unlink()
        self.assertIn("Missing mirror entry: .agents/skills/new-skill/references/nested/guide.md", self.issues())

    def test_resource_comparison_is_byte_exact(self):
        self.make_skill(files={"reference.md": "# Reference\r\n", "assets/data.bin": b"\x00\xff"})
        mirror = self.mirror()
        (mirror / "reference.md").write_bytes(b"# Reference\n")
        (mirror / "assets/data.bin").write_bytes(b"\x00\xfe")
        issues = self.issues()
        self.assertIn("Mirror differs: .agents/skills/new-skill/reference.md", issues)
        self.assertIn("Mirror differs: .agents/skills/new-skill/assets/data.bin", issues)

    def test_extra_mirror_files_and_empty_directories_are_reported(self):
        self.make_skill()
        mirror = self.mirror()
        (mirror / "unused").mkdir()
        (mirror / "stale.md").write_text("stale", encoding="utf-8")
        issues = self.issues()
        self.assertIn("Extra mirror entry: .agents/skills/new-skill/unused", issues)
        self.assertIn("Extra mirror entry: .agents/skills/new-skill/stale.md", issues)

    def test_removed_skill_cannot_leave_a_stale_mirror(self):
        self.make_skill()
        self.mirror()
        self.write(".agents/skills/removed-skill/SKILL.md", "stale")
        self.assertIn("Extra mirror entry: .agents/skills/removed-skill", self.issues())

    def test_broken_link_in_a_nested_reference_is_reported(self):
        self.make_skill(
            body="[Guide](references/nested/guide.md)",
            files={"references/nested/guide.md": "# Guide\n[Missing](missing.md#section)\n"},
        )
        self.mirror()
        issues = self.issues()
        self.assertTrue(any("references/nested/guide.md:2: Missing local dependency: missing.md#section" in issue for issue in issues), issues)

    def test_local_links_cannot_escape_the_installed_skill(self):
        self.write("outside.md", "Exists in the repo, but is not installed with the skill.\n")
        package = self.make_skill(body="[Outside](../../outside.md)\n[Encoded](%2e%2e/%2e%2e/outside.md)\n[File](file:///tmp/outside.md)")
        with (package / "SKILL.md").open("a", encoding="utf-8") as stream:
            stream.write(f"[Absolute]({package}/reference.md)\n")
        self.mirror()
        issues = self.issues()
        self.assertEqual(sum("Local dependency escapes skill package" in issue for issue in issues), 4, issues)

    def test_anchors_remote_links_and_code_examples_are_not_missing_files(self):
        self.make_skill(body=r"""
[Anchor](#not-a-file)
[Reference](reference.md?view=1#not-a-file)
[Apple](https://developer.apple.com/documentation/uikit/uiview/layoutguide(for:))
[Email](mailto:example@example.com)
`[Example](missing-inline.md)`
```markdown
[Example](missing-fenced.md)
```
~~~md
[Example](missing-tilde.md)
~~~
<!-- [Hidden](missing-comment.md) -->
\[Escaped](missing-escaped.md)
""")
        self.mirror()
        self.assertEqual(self.issues(), [])

    def test_angle_reference_and_html_image_destinations(self):
        self.make_skill(
            body="""[Reference][guide]
[guide]: <references/guide one.md#steps> "Title"
![Image](<assets/picture one.bin>)
<img src="assets/missing.bin">
""",
            files={"references/guide one.md": "# Steps\n", "assets/picture one.bin": b"\x00"},
        )
        self.mirror()
        issues = self.issues()
        self.assertEqual(len(issues), 1, issues)
        self.assertIn("Missing local dependency: assets/missing.bin", issues[0])

    def test_escaped_spaces_and_parentheses_in_local_paths(self):
        self.make_skill(
            body=r"[Space](references/guide\ one.md) [Paren](references/guide(1).md)",
            files={"references/guide one.md": "# Guide\n", "references/guide(1).md": "# Guide\n"},
        )
        self.mirror()
        self.assertEqual(self.issues(), [])

    def test_invalid_required_metadata_is_reported(self):
        self.make_skill()
        self.mirror()
        variants = (
            ("name: wrong\ndescription: Audit an app", "name must match"),
            ("name: new-skill\ndescription: >-\n", "description must be"),
            ("name: new-skill\ndescription: []", "description must be"),
            ("name: new-skill\ndescription: 123", "description must be"),
            ("name: new-skill\ndescription: first\ndescription: second", "Duplicate frontmatter description"),
        )
        for metadata, expected in variants:
            with self.subTest(metadata=metadata):
                contents = f"---\n{metadata}\n---\n[Reference](reference.md)\n"
                self.write("skills/new-skill/SKILL.md", contents)
                self.write(".agents/skills/new-skill/SKILL.md", contents)
                issues = self.issues()
                self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_plain_quoted_and_literal_descriptions_are_supported(self):
        self.make_skill()
        self.mirror()
        for description in ('"Audit the app"', "'Audit the app'", "Audit the app", "|-\n  Audit the app\n  when sizes change."):
            with self.subTest(description=description):
                contents = f"---\nname: 'new-skill'\ndescription: {description}\n---\n[Reference](reference.md)\n"
                self.write("skills/new-skill/SKILL.md", contents)
                self.write(".agents/skills/new-skill/SKILL.md", contents)
                self.assertEqual(self.issues(), [])

    def test_reference_file_or_nonempty_reference_directory_is_required(self):
        self.make_skill(body="No references.", files={"references": "This is a file, not a directory."})
        self.mirror()
        self.assertIn("skills/new-skill: Missing reference.md or nonempty references/ directory", self.issues())

    def test_python_caches_do_not_create_mirror_differences(self):
        self.make_skill()
        self.mirror()
        self.write("skills/new-skill/scripts/__pycache__/audit.cpython-313.pyc", b"source-cache")
        self.write(".agents/skills/new-skill/scripts/__pycache__/different.pyc", b"mirror-cache")
        self.write(".agents/skills/new-skill/unused.pyc", b"cache")
        self.assertEqual(self.issues(), [])

    def test_symlink_cannot_supply_an_outside_dependency(self):
        outside = self.write("outside.md", "Not part of the skill")
        package = self.make_skill(body="[Outside](outside.md)")
        (package / "outside.md").symlink_to(outside)
        self.mirror()
        issues = self.issues()
        self.assertTrue(any("Local dependency escapes skill package" in issue for issue in issues), issues)

    def test_empty_skill_collection_is_not_a_success(self):
        (self.root / "skills").mkdir()
        self.assertIn("No skill packages found under skills/", self.issues())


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
