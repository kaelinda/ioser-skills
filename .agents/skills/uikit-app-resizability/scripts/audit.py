#!/usr/bin/env python3
"""Find resizability review candidates without changing an iOS project.

This is a dependency-free text scanner, not a Swift/Objective-C parser, a build
settings resolver, or a compatibility test. A match always needs semantic review.
"""
from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from fnmatch import fnmatchcase
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import sys
from xml.parsers.expat import ExpatError


SOURCE_SUFFIXES = {".swift", ".m", ".mm", ".h"}
CONFIG_SUFFIXES = {".plist", ".xcconfig", ".pbxproj"}
EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", ".build", ".swiftpm", "__pycache__",
    "build", "DerivedData", "Pods", "Carthage", "node_modules",
}
APPLE_PREPARE = "https://developer.apple.com/iphone-duo/prepare/"
APPLE_SAFE_AREA = "https://developer.apple.com/documentation/uikit/positioning-content-relative-to-the-safe-area"
APPLE_SCENES = "https://developer.apple.com/documentation/uikit/transitioning-to-the-uikit-scene-based-life-cycle"
APPLE_FULLSCREEN = "https://developer.apple.com/documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key"


def rule(code, task, pattern, rationale, next_step, source=APPLE_PREPARE):
    return {
        "code": code, "task": task, "pattern": re.compile(pattern),
        "rationale": rationale, "next_step": next_step, "source": source,
    }


RULES = (
    rule("SCREEN.MAIN", "screen",
         r"\bUIScreen\s*\.\s*main(?:Screen)?\b|\[\s*UIScreen\s+mainScreen\s*\]",
         "A global screen may not describe the view or scene consuming this value.",
         "Classify bounds, displayScale, nativeScale or coordinate-space use; trace cached outputs and their updates."),
    rule("ORIENTATION.USE", "orientation",
         r"\b(?:statusBarOrientation|interfaceOrientation|UIDeviceOrientationDidChangeNotification|orientationDidChangeNotification)\b|\bUIDevice\s*\.\s*current(?:Device)?\s*\.\s*orientation\b|\[\s*UIDevice\s+currentDevice\s*\]\s*(?:\.\s*orientation|\s+orientation\b)",
         "Orientation may be used as a proxy for available space, but can also be intentional.",
         "Review the consumer. Preserve camera, recording, analytics and rotation semantics; migrate space-dependent layout only."),
    rule("IDIOM.USE", "idiom",
         r"\b(?:userInterfaceIdiom|UI_USER_INTERFACE_IDIOM|IS_PAD|IS_IPAD|IS_IPHONE)\b",
         "Device idiom does not determine available layout space.",
         "Distinguish layout from product policy, telemetry and platform behavior; retain legitimate uses with a reason."),
    rule("SAFEAREA.LEGACY_GUIDE", "safe-area",
         r"\b(?:topLayoutGuide|bottomLayoutGuide)\b",
         "Legacy guides may encode only top/bottom layout assumptions.",
         "Inspect constraints and the deployment target before using the local safe-area guide.", APPLE_SAFE_AREA),
    rule("SAFEAREA.INSETS", "safe-area",
         r"\b(?:safeAreaInsets|additionalSafeAreaInsets|adjustedContentInset|contentInsetAdjustmentBehavior)\b",
         "Inset access is often correct; its owner, lifetime and composition need review.",
         "Check local ownership, independent edges, cached values, keyboard handling and double-counting. Do not mechanically replace correct uses.", APPLE_SAFE_AREA),
    rule("SAFEAREA.FIXED_INSET", "safe-area",
         r"\b(?:UIEdgeInsets|UIEdgeInsetsMake)\s*\([^\n;)]*\b(?:20|34|44|49|64|83|88)(?:\.0)?\b",
         "An inset literal may stand for system chrome, or may be intentional design spacing.",
         "Determine the meaning of the number before editing; preserve intentional spacing.", APPLE_SAFE_AREA),
    rule("SCENE.APP_CALLBACK", "scene-lifecycle",
         r"\b(?:applicationDidBecomeActive|applicationWillResignActive|applicationDidEnterBackground|applicationWillEnterForeground|didFinishLaunchingWithOptions)\b",
         "Application callbacks may mix process-wide work with per-scene UI work.",
         "Inspect scene wiring and callers. Keep process-wide initialization once; migrate UI lifecycle work with its window and state.", APPLE_SCENES),
    rule("SCENE.GLOBAL_WINDOWS", "scene-lifecycle",
         r"\bUIApplication\s*\.\s*shared(?:Application)?\s*\.\s*(?:windows|keyWindow|connectedScenes)\b|\[\s*UIApplication\s+sharedApplication\s*\]\s*(?:\.\s*(?:windows|keyWindow|connectedScenes)\b|\s+(?:windows|keyWindow|connectedScenes)\b)",
         "Selecting a window globally can choose a different scene from the consumer.",
         "Trace the owning view/window/scene or an explicit context parameter. Do not select an arbitrary connected scene.", APPLE_SCENES),
)

CONFIG_KEYS = (
    "UIRequiresFullScreen", "UIRequiresFullScreenIgnoredStartingWithVersion",
    "UIApplicationSceneManifest", "UISupportedInterfaceOrientations",
    "UISupportedInterfaceOrientations~ipad", "UISupportedInterfaceOrientations_iPad",
    "UISupportedInterfaceOrientations_iPhone", "UILaunchScreen", "UILaunchScreens",
    "UILaunchStoryboardName", "UILaunchStoryboards", "SDKROOT",
    "IPHONEOS_DEPLOYMENT_TARGET", "TARGETED_DEVICE_FAMILY", "INFOPLIST_FILE",
    "GENERATE_INFOPLIST_FILE", "INFOPLIST_KEY_UILaunchScreen_Generation",
)
CONFIG_KEY_PATTERN = re.compile(
    r"(?<![\w])(?:INFOPLIST_KEY_)?(?:" +
    "|".join(re.escape(key) for key in sorted(CONFIG_KEYS, key=len, reverse=True)) +
    r")(?![\w~])(?:\[[^\]\n]+\])*"
)
STRING_START = re.compile(r'(#{0,})("""|")')


def mask_non_code(text, preserve_strings=False):
    """Preserve offsets/newlines; hide comments and literal text, keep interpolation.

    Handles nested block comments, escaped strings, Swift multiline/raw strings,
    Objective-C strings and C character literals. Macros, regex literals, types
    and conditional compilation are intentionally not evaluated.
    """
    result = list(text)
    length = len(text)

    def blank(start, end, literal=False):
        if literal and preserve_strings:
            return
        for position in range(start, min(end, length)):
            if text[position] not in "\r\n":
                result[position] = " "

    def string_at(index):
        match = STRING_START.match(text, index)
        if not match:
            return None
        hashes, quotes = match.groups()
        opening = match.group(0)
        closing = quotes + hashes
        interpolation = "\\" + hashes + "("
        escape = "\\" + hashes
        blank(index, index + len(opening), literal=True)
        index += len(opening)
        while index < length:
            if text.startswith(closing, index):
                blank(index, index + len(closing), literal=True)
                return index + len(closing)
            if text.startswith(interpolation, index):
                blank(index, index + len(interpolation), literal=True)
                index = code(index + len(interpolation), 1)
            elif text.startswith(escape, index):
                blank(index, index + len(escape) + 1, literal=True)
                index += len(escape) + 1
            else:
                blank(index, index + 1, literal=True)
                index += 1
        return index

    def code(index, depth=None):
        while index < length:
            if text.startswith("//", index):
                end = text.find("\n", index)
                if end == -1:
                    end = length
                blank(index, end)
                index = end
                continue
            if text.startswith("/*", index):
                start, nesting = index, 1
                index += 2
                while index < length and nesting:
                    if text.startswith("/*", index):
                        nesting += 1
                        index += 2
                    elif text.startswith("*/", index):
                        nesting -= 1
                        index += 2
                    else:
                        index += 1
                blank(start, index)
                continue
            if text[index] in {'"', '#'}:
                end = string_at(index)
                if end is not None:
                    index = end
                    continue
            if text[index] == "'":
                # C++14 digit separators are legal in Objective-C++ sources.
                # They are not the start of a character literal.
                token_start = index
                while token_start > 0 and (text[token_start - 1].isalnum() or text[token_start - 1] in "._'"):
                    token_start -= 1
                if (token_start < index and text[token_start].isdigit()
                        and index + 1 < length and text[index + 1].isalnum()):
                    index += 1
                    continue
                start = index
                index += 1
                while index < length:
                    if text[index] == "\\":
                        index += 2
                    elif text[index] == "'":
                        index += 1
                        break
                    else:
                        index += 1
                blank(start, index, literal=True)
                continue
            if depth is not None:
                if text[index] == "(":
                    depth += 1
                elif text[index] == ")":
                    depth -= 1
                    if depth == 0:
                        return index + 1
            index += 1
        return index

    code(0)
    return "".join(result)


def source_findings(text, path):
    masked = mask_non_code(text)
    newlines = [position for position, char in enumerate(text) if char == "\n"]
    lines = text.splitlines()
    findings = []
    for item in RULES:
        for match in item["pattern"].finditer(masked):
            line = bisect_right(newlines, match.start()) + 1
            start = newlines[line - 2] + 1 if line > 1 else 0
            column = match.start() - start + 1
            identity = f"{path}:{line}:{column}:{item['code']}"
            findings.append({
                "id": "RZ-" + hashlib.sha256(identity.encode()).hexdigest()[:12],
                "task": item["task"], "rule": item["code"], "path": path,
                "line": line, "column": column,
                "excerpt": lines[line - 1].strip()[:240],
                "detector_status": "needs-review", "review_status": "needs-review",
                "rationale": item["rationale"], "next_step": item["next_step"],
                "sources": [item["source"]],
            })
    return sorted(findings, key=lambda entry: (entry["line"], entry["column"], entry["rule"]))


def config_declarations(data, path):
    """Return declarations, not resolved settings or conclusions about absence."""
    if Path(path).suffix.lower() == ".plist":
        values = plistlib.loads(data)
        if not isinstance(values, dict):
            raise ValueError("Expected a dictionary at the plist root")
        result = []
        for key in CONFIG_KEYS:
            if key in values:
                value = values[key]
                # A manifest can include non-JSON property-list types; use a
                # representation only for that value rather than fail scanning.
                value = json.loads(json.dumps(value, default=str))
                result.append({"path": path, "line": None, "key": key, "value": value})
        return result
    text = data.decode("utf-8")
    result = []
    # Strip comments while retaining string values and conditional setting keys.
    visible = mask_non_code(text, preserve_strings=True)
    visible_lines = visible.splitlines()
    for number, code_line in enumerate(visible_lines, 1):
        # Assignment may follow a quoted/conditional key. Ignore equals signs
        # inside a string or [sdk=...] condition and ignore commented-out keys.
        assignment, depth, quoted, escaped = -1, 0, False, False
        for offset, char in enumerate(code_line):
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
                continue
            if char == '"':
                quoted = True
            elif char == "[":
                depth += 1
            elif char == "]":
                depth = max(0, depth - 1)
            elif char == "=" and depth == 0:
                assignment = offset
                break
        if assignment < 0:
            continue
        key = code_line[:assignment].strip().strip('"')
        if not CONFIG_KEY_PATTERN.fullmatch(key):
            continue
        tail = code_line[assignment + 1:].strip()
        # Preserve an entire PBX array/dictionary expression as a raw value;
        # this still does not evaluate inheritance or target configuration.
        parts, nesting, quoted, escaped = [], 0, False, False
        for continuation in [tail] + visible_lines[number:]:
            consumed = []
            finished = False
            for char in continuation:
                if quoted:
                    if escaped:
                        escaped = False
                    elif char == "\\":
                        escaped = True
                    elif char == '"':
                        quoted = False
                elif char == '"':
                    quoted = True
                elif char in "({":
                    nesting += 1
                elif char in ")}":
                    nesting = max(0, nesting - 1)
                elif char == ";" and nesting == 0:
                    finished = True
                    break
                consumed.append(char)
            parts.append("".join(consumed).rstrip())
            continued = continuation.rstrip().endswith("\\")
            if finished or (nesting == 0 and not quoted and not continued):
                break
        value = "\n".join(parts).strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        result.append({"path": path, "line": number, "key": key, "value": value})
    return result


def collect_files(input_path, excludes):
    root = input_path if input_path.is_dir() else input_path.parent
    files, skipped = [], []

    def relative(path):
        return path.relative_to(root).as_posix()

    def excluded(path):
        name = relative(path)
        return next((pattern for pattern in excludes
                     if fnmatchcase(name, pattern) or fnmatchcase(name + "/", pattern)
                     or (pattern.endswith("/**") and name == pattern[:-3])), None)

    def visit_file(path):
        name = relative(path)
        pattern = excluded(path)
        if path.is_symlink():
            skipped.append({"path": name, "reason": "symlink not followed", "kind": "symlink"})
        elif pattern:
            skipped.append({"path": name, "reason": f"excluded by {pattern}", "kind": "excluded"})
        elif path.suffix.lower() in SOURCE_SUFFIXES | CONFIG_SUFFIXES:
            files.append(path)

    if input_path.is_file():
        visit_file(input_path)
    else:
        def walk_error(error):
            path = Path(error.filename) if error.filename else root
            skipped.append({"path": relative(path), "reason": str(error), "kind": "read-error"})

        for current, directories, filenames in os.walk(root, followlinks=False, onerror=walk_error):
            current = Path(current)
            retained = []
            for name in sorted(directories):
                path = current / name
                pattern = excluded(path)
                if path.is_symlink():
                    skipped.append({"path": relative(path) + "/", "reason": "symlink not followed", "kind": "symlink"})
                elif name in EXCLUDED_DIRS or pattern:
                    reason = f"excluded by {pattern}" if pattern else "generated, dependency or metadata directory"
                    skipped.append({"path": relative(path) + "/", "reason": reason, "kind": "excluded"})
                else:
                    retained.append(name)
            directories[:] = retained
            for name in sorted(filenames):
                visit_file(current / name)
    return root, sorted(files), skipped


def audit(input_path, excludes=()):
    input_path = Path(input_path).expanduser().absolute()
    if input_path.is_symlink():
        raise ValueError("Input is a symlink; choose the physical project or file explicitly")
    if not input_path.exists() or not (input_path.is_dir() or input_path.is_file()):
        raise ValueError("Input must be an existing project directory or source/configuration file")
    input_path = input_path.resolve()
    root, files, skipped = collect_files(input_path, tuple(excludes))
    scanned, findings, configuration = [], [], []
    for file in files:
        name = file.relative_to(root).as_posix()
        try:
            data = file.read_bytes()
            if file.suffix.lower() in SOURCE_SUFFIXES:
                text = data.decode("utf-8")
                if "\x00" in text:
                    raise ValueError("NUL byte in source; encoding is not supported")
                findings.extend(source_findings(text, name))
            else:
                configuration.extend(config_declarations(data, name))
            scanned.append(name)
        except (OSError, ValueError, UnicodeError, plistlib.InvalidFileException, ExpatError) as error:
            skipped.append({"path": name, "reason": str(error), "kind": "read-error"})
    errors = sum(item["kind"] == "read-error" for item in skipped)
    complete = bool(scanned) and errors == 0
    not_run = lambda reason: {"status": "not-run", "reason": reason}
    return {
        "schema_version": 1,
        "scope": {"input": str(input_path), "root": str(root),
                  "source_extensions": sorted(SOURCE_SUFFIXES),
                  "configuration_extensions": sorted(CONFIG_SUFFIXES),
                  "default_excluded_directories": sorted(EXCLUDED_DIRS),
                  "excluded_patterns": list(excludes)},
        "inventory": {"scanned_files": scanned,
                      "skipped": sorted(skipped, key=lambda item: item["path"])},
        "configuration_declarations": configuration,
        "findings": findings,
        "summary": {"files_scanned": len(scanned), "candidates": len(findings),
                    "by_task": dict(sorted(Counter(item["task"] for item in findings).items())),
                    "skipped_entries": len(skipped), "read_errors": errors},
        "validation": {
            "scan": {"status": "pass" if complete else "fail",
                     "reason": "Text scan completed for the recorded scope; this is not an adaptivity pass."
                     if complete else "Scan incomplete: no supported files were read or an input could not be read."},
            "semantic_review": not_run("Every candidate requires review of its intent, callers and lifetime."),
            "resolved_configuration": not_run("Declarations do not resolve target/configuration precedence or prove that a key is absent."),
            "build": not_run("The scanner does not invoke Xcode or compile source."),
            "runtime": not_run("Resizing, keyboard, state preservation and device behavior must be exercised separately."),
        },
        "limitations": [
            "Text matching does not expand macros, resolve symbols, evaluate #if branches or model regex literals.",
            "Custom wrappers, aliased types, generated settings and indirect layout assumptions can be missed.",
            "A match can be correct code. No matches does not establish compatibility.",
            "Skipped directories and symlinks are outside the recorded scan scope.",
            "UIRequiresFullScreen behavior depends on its value, OS, build SDK and UIRequiresFullScreenIgnoredStartingWithVersion; do not infer it from key presence.",
        ],
    }


def markdown(report):
    def cell(value):
        return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(
            ">", "&gt;").replace("|", "\\|").replace("`", "\\`").replace("\n", " ")

    summary = report["summary"]
    rows = ["# Resizability review candidates", "",
            "This report records a read-only text scan. Findings are candidates, not confirmed defects.", "",
            f"Input: {cell(report['scope']['input'])}", "",
            f"Scanned files: {summary['files_scanned']}; candidates: {summary['candidates']}; "
            f"skipped entries: {summary['skipped_entries']}; read errors: {summary['read_errors']}.", "",
            "## Validation", "", "| Check | Status | Evidence or remaining work |",
            "| --- | --- | --- |"]
    for key, value in report["validation"].items():
        rows.append(f"| {cell(key)} | {cell(value['status'])} | {cell(value['reason'])} |")
    rows += ["", "## Candidates", "", "| ID | Location | Task / rule | Review status | Code |",
             "| --- | --- | --- | --- | --- |"]
    for item in report["findings"]:
        location = f"{item['path']}:{item['line']}:{item['column']}"
        rows.append(f"| {item['id']} | {cell(location)} | {item['task']} / {item['rule']} | "
                    f"{item['review_status']} | {cell(item['excerpt'])} |")
    if not report["findings"]:
        rows += ["", "No candidate matched these patterns. Semantic review and runtime testing remain necessary."]
    for item in report["findings"]:
        rows += ["", f"### {item['id']}", "", item["rationale"], "", item["next_step"], "",
                 "Sources: " + ", ".join(f"[Apple documentation]({url})" for url in item["sources"])]
    rows += ["", "## Configuration declarations", "",
             "These are source declarations, not resolved build settings. A missing declaration is not evidence that a key is absent.", "",
             "| File | Line | Key | Declared value |", "| --- | --- | --- | --- |"]
    for item in report["configuration_declarations"]:
        rows.append(f"| {cell(item['path'])} | {item['line'] or 'plist'} | {cell(item['key'])} | "
                    f"{cell(json.dumps(item['value'], ensure_ascii=False))} |")
    rows += ["", "## File coverage", "", "### Scanned", ""]
    rows += [f"- {cell(name)}" for name in report["inventory"]["scanned_files"]] or ["No supported files read."]
    rows += ["", "### Skipped", ""]
    rows += [f"- {cell(item['path'])}: {cell(item['reason'])}" for item in report["inventory"]["skipped"]] or ["None."]
    rows += ["", "## Limits", ""] + [f"- {item}" for item in report["limitations"]]
    return "\n".join(rows) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="project directory or one source/configuration file")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path, help="write a NEW .md/.markdown/.json report; never overwrite existing files")
    parser.add_argument("--exclude", action="append", default=[], metavar="GLOB", help="exclude a root-relative path or directory glob; repeatable")
    args = parser.parse_args(argv)
    try:
        report = audit(args.path, args.exclude)
        output = json.dumps(report, indent=2, ensure_ascii=False) + "\n" if args.format == "json" else markdown(report)
        if args.output:
            if args.output.suffix.lower() not in {".md", ".markdown", ".json"}:
                raise ValueError("Report output must use .md, .markdown or .json; source files cannot be an output")
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(output)
        else:
            sys.stdout.write(output)
        return 0 if report["validation"]["scan"]["status"] == "pass" else 2
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
