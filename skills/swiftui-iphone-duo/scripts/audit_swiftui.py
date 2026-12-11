#!/usr/bin/env python3
"""Read-only, heuristic SwiftUI & iPhone Duo layout candidate scanner.

Dependency-free Python 3 script. Reports candidate file locations and rule IDs
for human review without emitting raw source lines or modifying any project files.
A match is a review candidate, not an automatic defect or release gate.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import plistlib
import re

RULES = {
    "screen-singleton": (
        r"\bUIScreen\s*\.\s*main\b|\bUIScreen\s+mainScreen\b|\bUIScreen\s*\.\s*mainScreen\b",
        "Check whether global screen bounds or scale are used instead of local view geometry or displayScale.",
    ),
    "orientation-branch": (
        r"\b(?:UIDevice\s*\.\s*current\s*\.\s*orientation|currentDevice\]\s*orientation|statusBarOrientation|interfaceOrientation|UIDeviceOrientationDidChangeNotification|orientationDidChangeNotification)\b",
        "Separate layout branching from legitimate camera, recording, or device-orientation uses.",
    ),
    "idiom-branch": (
        r"\buserInterfaceIdiom\b|\bUI_USER_INTERFACE_IDIOM\b",
        "Use available container space or size classes for layout; retain legitimate non-layout idiom checks.",
    ),
    "full-screen-config": (
        r"\b(?:UIRequiresFullScreen(?:From|Until)?|UISupportedInterfaceOrientations|INFOPLIST_KEY_UIRequiresFullScreen)\w*",
        "Review windowing configuration; full-screen keys do not prevent fold/unfold resizing.",
    ),
    "custom-edge": (
        r"\b(?:ignoresSafeArea|edgesIgnoringSafeArea|additionalSafeAreaInsets|safeAreaInsets)\b|\bcontentInsetAdjustmentBehavior\b.*\.never\b",
        "Verify interactive hit targets, custom bars, and asymmetric safe-area edges.",
    ),
    "screen-constant": (
        r"\b(?:width|height)\s*(?:==|!=)\s*\d{3,4}\b|\.frame\(\s*(?:width|height)\s*:\s*\d{3,4}\b",
        "Distinguish intentional content dimensions from hardcoded device point sizes.",
    ),
    "crop": (
        r"\bscaleAspectFill\b|\bscaledToFill\b|\bcontentMode\s*:\s*\.fill\b",
        "Verify important media subjects and captions are not cropped across wide, narrow, and half-folded poses.",
    ),
}
COMPILED = {key: (re.compile(pattern), advice) for key, (pattern, advice) in RULES.items()}
SKIP_DIRS = {"build", "deriveddata", "pods", "carthage", "node_modules", "vendor"}
EXTENSIONS = {".swift", ".plist", ".pbxproj", ".xcconfig"}
MAX_BYTES = 5_000_000


def scan(root: Path) -> dict:
    hits = []
    skipped = []
    file_count = 0
    for base, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d.lower() not in SKIP_DIRS)
        for name in sorted(names):
            path = Path(base, name)
            if path.suffix.lower() not in EXTENSIONS or path.is_symlink():
                continue
            rel = path.relative_to(root).as_posix()
            try:
                if path.stat().st_size > MAX_BYTES:
                    skipped.append(rel)
                    continue
                raw = path.read_bytes()
                if raw.startswith(b"bplist"):
                    value = plistlib.loads(raw)
                    raw = plistlib.dumps(value, fmt=plistlib.FMT_XML)
                    line_kind = "converted-plist"
                else:
                    line_kind = "source"
                contents = raw.decode("utf-8")
            except (OSError, UnicodeError, ValueError, TypeError, OverflowError):
                skipped.append(rel)
                continue
            file_count += 1
            for line_no, line in enumerate(contents.splitlines(), 1):
                for rule_id, (pattern, advice) in COMPILED.items():
                    if pattern.search(line):
                        hits.append({
                            "rule": rule_id,
                            "path": rel,
                            "line": line_no,
                            "line_kind": line_kind,
                            "advice": advice,
                        })
    return {"files_scanned": file_count, "skipped": skipped, "hits": hits}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Path to the iOS project directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error("project must be an existing directory")
    report = scan(args.project.resolve())
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for hit in report["hits"]:
            position = f":{hit['line']}" if hit["line_kind"] == "source" else " [binary plist]"
            print(f"{hit['path']}{position}  [{hit['rule']}]  {hit['advice']}")
        print(
            f"Scanned {report['files_scanned']} files; "
            f"{len(report['hits'])} review candidates; "
            f"skipped {len(report['skipped'])} unreadable or oversized files."
        )
        for item in report["skipped"]:
            print(f"Skipped: {item}")


if __name__ == "__main__":
    main()
