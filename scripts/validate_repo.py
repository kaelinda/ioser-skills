#!/usr/bin/env python3
"""Static repository checks; native compilation still requires Xcode."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
failures = []


def load(path):
    file = ROOT / path
    if not file.is_file():
        failures.append(f"Missing {path}")
        return ""
    return file.read_text(encoding="utf-8")


def check(condition, message):
    if not condition:
        failures.append(message)


def true_branches(contents, flag):
    """Return the true branch of each `#if flag` (text before `#else` or `#endif`)."""
    lines = contents.splitlines()
    branches = []
    index = 0
    opener = re.compile(rf"^\s*#if\s+{re.escape(flag)}\b")
    while index < len(lines):
        if not opener.match(lines[index]):
            index += 1
            continue
        index += 1
        depth = 1
        taking = True
        collected = []
        while index < len(lines) and depth > 0:
            line = lines[index]
            if re.match(r"^\s*#if\b", line):
                depth += 1
                if taking:
                    collected.append(line)
            elif re.match(r"^\s*#endif\b", line):
                depth -= 1
                if depth > 0 and taking:
                    collected.append(line)
            elif depth == 1 and re.match(r"^\s*#else\b", line):
                taking = False
            elif taking:
                collected.append(line)
            index += 1
        branches.append("\n".join(collected))
    return branches


for skill in ("uikit-liquid-glass", "uikit-iphone-duo"):
    for filename in ("SKILL.md", "reference.md"):
        path = f"skills/{skill}/{filename}"
        check(load(path) == load(f".agents/{path}"), f"Mirror differs: {path}")
    md = load(f"skills/{skill}/SKILL.md")
    check(md.startswith("---\n") and f"name: {skill}\n" in md and "description: >-" in md,
          f"Invalid frontmatter: {skill}")

sources = sorted((ROOT / "Demos").rglob("*.swift"))
check(bool(sources), "No Swift demo sources found")
guard_count = 0
for path in sources:
    contents = path.read_text(encoding="utf-8")
    label = path.relative_to(ROOT)
    check(not re.search(r"(?m)^\s*#if\s+compiler\(>=6\.4\)", contents),
          f"Compiler version is not an SDK guard: {label}")
    stack = []
    for number, line in enumerate(contents.splitlines(), 1):
        if re.match(r"^\s*#if\b", line):
            stack.append(number)
        if re.match(r"^\s*#endif\b", line):
            check(bool(stack), f"{label}:{number} stray #endif")
            if stack:
                stack.pop()
    check(not stack, f"{label} unclosed #if on lines {stack}")
    for branch in true_branches(contents, "IOS27_1_SDK"):
        # Call sites use `#available(iOS 27.1`. A type or function wrapped in
        # `@available(iOS 27.1` is the same runtime gate; a second `#available`
        # inside that scope is an unnecessary check.
        has_runtime = "#available(iOS 27.1" in branch or "@available(iOS 27.1" in branch
        check(has_runtime, f"{label}: #if IOS27_1_SDK block missing #available(iOS 27.1")
    guard_count += contents.count("#if IOS27_1_SDK")
    check(not re.search(r"\.hingeAngle\b", contents), f"hingeAngle is not a symbol: {label}")
    check(not re.search(r"\b(?:windowScene|scene)\.interfaceOrientation\b", contents),
          f"Deprecated UIWindowScene.interfaceOrientation: {label}")
    check("UISplitArrangementViewProperties" not in contents, f"Unverified split view properties: {label}")
    check("setViewProperties" not in contents, f"Unverified setViewProperties: {label}")
check(guard_count >= 7, "iOS 27.1 compile flag missing from demos")
xcconfig = load("Demos/Config/IOS27_1.xcconfig")
check("SWIFT_ACTIVE_COMPILATION_CONDITIONS" in xcconfig and "IOS27_1_SDK" in xcconfig,
      "xcconfig must set SWIFT_ACTIVE_COMPILATION_CONDITIONS for IOS27_1_SDK")

check(".onHingeChange" in load("Demos/SwiftUIDemo/SwiftUIDemo/Duo/SD4Hinge.swift"),
      "Missing SwiftUI hinge observer")
check("verticalBarCompressionBehavior" in load("Demos/UIKitDemo/UIKitDemo/Duo/D6VerticalBarController.swift"),
      "Missing vertical bar compression sample")
check("reservedRegions(kind:" in load("Demos/UIKitDemo/UIKitDemo/Duo/D3ReservedRegionsController.swift"),
      "Missing UIKit reserved-region sample")
ref = load("skills/uikit-iphone-duo/reference.md")
check("UINavigationItem.verticalBarCompressionBehavior" in ref, "Missing verified API")
check("UIView.LayoutRegion.bar(onEdge:extent:)" in ref, "Missing bar region API")
check("Xcode 27 and Xcode 27.1 ship Swift 6.4" in load("Demos/README.md"),
      "Missing SDK version explanation")

for required_key in ("CFBundleIdentifier", "CFBundleExecutable", "CFBundlePackageType"):
    check("<key>" + required_key + "</key>" in load("Demos/UIKitDemo/Info.plist"),
          f"UIKitDemo Info.plist missing {required_key}")
for name in ("UIKitDemo", "SwiftUIDemo"):
    project = load(f"Demos/{name}/{name}.xcodeproj/project.pbxproj")
    check("IPHONEOS_DEPLOYMENT_TARGET = 18.0" in project, f"{name}: bad deployment target")
    check("SWIFT_VERSION = 5.0" in project, f"{name}: wrong language mode")
    check('name = "Debug-27.1"' in project, f"{name}: missing Debug-27.1 configuration")
    check("IOS27_1.xcconfig" in project and "baseConfigurationReference" in project,
          f"{name}: IOS27_1.xcconfig is not a configuration file")
    check("SWIFT_ACTIVE_COMPILATION_CONDITIONS = DEBUG;" not in project,
          f"{name}: literal DEBUG overrides the project xcconfig")
    check('SWIFT_ACTIVE_COMPILATION_CONDITIONS = "$(inherited)"' in project,
          f"{name}: compilation conditions must inherit the xcconfig")
for name in ("README.md", "README.zh-CN.md"):
    check("Demos/README.md" in load(name), f"Missing demo link in {name}")

if failures:
    print("FAILED:")
    for failure in failures:
        print("  -", failure)
    sys.exit(1)
print(f"PASS: skills mirror, guards, API checks and {len(sources)} Swift sources.")
