#!/usr/bin/env python3
"""Static repository checks; native compilation still requires Xcode."""
from html import unescape
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
failures = []

# Documented iOS 27.1 identifiers used by the demos and
# skills/uikit-iphone-duo. This is not a complete SDK dump: user types that
# merely wrap these symbols are not inferred.
IOS27_1_SYMBOLS = frozenset({
    "reservedRegions",
    "ReservedRegion",
    "includeInactive",
    "UIArrangementViewController",
    "UISplitArrangement",
    "UIOverlayArrangement",
    "ArrangementView",
    "arrangementViewStyle",
    "OverlayArrangementViewStyle",
    "SplitArrangementViewStyle",
    "preferredVerticalBarBehavior",
    "childForPreferredVerticalBarBehavior",
    "setNeedsUpdateOfVerticalBarConfiguration",
    "verticalBarEdge",
    "systemTraitsAffectingVerticalBarEdge",
    "axisBehavior",
    "UIVerticalBarBehavior",
    "UIVerticalBarCompressionBehavior",
    "verticalBarCompressionBehavior",
    "toolbarVerticalEdge",
    "toolbarVerticalBehavior",
    "UIHingeInteraction",
    "UIHinge",
    "DeviceHinge",
    "DeviceHingeContext",
    "onHingeChange",
    "registerSceneAccessory",
    "CameraCaptureAccessory",
    "LayoutRegion",
    "cameraCapture",
    "updateArrangement",
    "UISceneAccessory",
    "UIVerticalBarEdge",
    "prefersBarItems",
})
_DIRECTIVE = re.compile(r"^\s*#(elseif|endif|if|else)\b\s*(.*?)\s*$")
_AVAILABILITY = re.compile(r"(?:@|#)available\s*")
_IOS27_AVAILABLE = re.compile(r"\(\s*iOS\s+27\.1\b")
_IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_PBX_OBJECT = re.compile(r"([A-Fa-f0-9]{24}) /\* ([^*]*) \*/ = \{")
_COND_ASSIGN = re.compile(
    r'"?(SWIFT_ACTIVE_COMPILATION_CONDITIONS(?:\[[^\]]*\])?)"?\s*=\s*([^;]+);'
)


def load(path):
    file = ROOT / path
    if not file.is_file():
        failures.append(f"Missing {path}")
        return ""
    return file.read_text(encoding="utf-8")


def check(condition, message):
    if not condition:
        failures.append(message)


class _Frame:
    def __init__(self, mode, including, parent_including, satisfied):
        self.mode = mode
        self.including = including
        self.parent_including = parent_including
        self.satisfied = satisfied


def _parse_directive(line):
    match = _DIRECTIVE.match(line)
    if not match:
        return None
    return match.group(1), match.group(2)


def _condition_kind(condition, flag):
    """Classify a condition against `flag` without evaluating Boolean algebra.

    A positive mention (`IOS27_1_SDK`, including `DEBUG || IOS27_1_SDK`) is
    flag-true. A negated mention (`!IOS27_1_SDK` or `!(IOS27_1_SDK)`) is
    flag-false. Both in one condition, or no mention, is other.

    Parentheses that wrap only the flag are removed first, so `!(IOS27_1_SDK)`
    is the same as `!IOS27_1_SDK`. The name must be a whole identifier:
    `XIOS27_1_SDK` and `IOS27_1_SDKX` do not match. A larger expression such as
    `!(IOS27_1_SDK && DEBUG)` or `!IOS27_1_SDK || DEBUG` is not evaluated.
    """
    text = re.sub(r"/\*.*?\*/", "", condition)
    text = re.sub(r"//.*", "", text)
    wrapped = re.compile(rf"\(\s*{re.escape(flag)}\s*\)")
    while True:
        updated = wrapped.sub(flag, text)
        if updated == text:
            break
        text = updated
    negated = False
    positive = False
    for match in re.finditer(rf"\b{re.escape(flag)}\b", text):
        if re.search(r"!\s*$", text[:match.start()]):
            negated = True
        else:
            positive = True
    if positive and negated:
        return "other"
    if positive:
        return "flag-true"
    if negated:
        return "flag-false"
    return "other"


def _push_if(frames, condition, flag):
    parent = all(frame.including for frame in frames)
    kind = _condition_kind(condition, flag)
    if kind == "flag-true":
        frames.append(_Frame("flag", parent, parent, True))
    elif kind == "flag-false":
        frames.append(_Frame("flag", False, parent, False))
    else:
        frames.append(_Frame("other", parent, parent, False))


def _apply_elseif(frames, condition, flag):
    if len(frames) <= 1:
        return
    frame = frames[-1]
    kind = _condition_kind(condition, flag)
    if frame.mode == "flag" and frame.satisfied:
        frame.including = False
        return
    if kind == "flag-true":
        frame.mode = "flag"
        frame.including = frame.parent_including
        frame.satisfied = True
    elif kind == "flag-false" and frame.mode == "flag":
        frame.including = False
    elif kind == "flag-false":
        frame.mode = "flag"
        frame.including = False
        frame.satisfied = False
    else:
        frame.including = frame.parent_including


def _apply_else(frames):
    if len(frames) <= 1:
        return
    frame = frames[-1]
    if frame.mode == "flag" and frame.satisfied:
        frame.including = False
        return
    if frame.mode == "flag":
        frame.including = frame.parent_including
        frame.satisfied = True
        return
    frame.including = frame.parent_including


def _apply_directive(frames, directive, flag):
    kind, condition = directive
    if kind == "if":
        _push_if(frames, condition, flag)
    elif kind == "elseif":
        _apply_elseif(frames, condition, flag)
    elif kind == "else":
        _apply_else(frames)
    elif kind == "endif" and len(frames) > 1:
        frames.pop()


def _in_sdk_true(frames):
    if not all(frame.including for frame in frames):
        return False
    return any(frame.mode == "flag" and frame.including for frame in frames)


def _structure_active(frames):
    return all(frame.including for frame in frames)


def true_branches(contents, flag):
    """Return each arm compiled when `flag` is set.

    `#elseif` / `#else` arms that are not taken for that flag are omitted.
    Nested conditions that do not mention the flag keep both arms, because
    either one may still compile. See `ios27_availability_issues` for the
    other preprocessor limitations.
    """
    frames = [_Frame("root", True, True, False)]
    branches = []
    current = []
    was_true = False
    for line in contents.splitlines():
        directive = _parse_directive(line)
        if directive:
            _apply_directive(frames, directive, flag)
            now = _in_sdk_true(frames)
            if was_true and not now and current:
                branches.append("\n".join(current))
                current = []
            was_true = now
            continue
        now = _in_sdk_true(frames)
        if now:
            current.append(line)
        elif was_true and current:
            branches.append("\n".join(current))
            current = []
        was_true = now
    if was_true and current:
        branches.append("\n".join(current))
    return branches


def _blank(chars, start, end):
    for index in range(start, end):
        if chars[index] != "\n":
            chars[index] = " "


def _mask_string(chars, src, index, triple):
    """Blank a Swift string but keep `\\(` interpolations as code."""
    n = len(src)
    quote = '"""' if triple else '"'
    width = len(quote)
    _blank(chars, index, index + width)
    index += width
    while index < n:
        if src.startswith("\\(", index):
            chars[index] = " "
            index = _mask_interpolation(chars, src, index + 1)
            continue
        if src[index] == "\\" and index + 1 < n:
            chars[index] = " "
            if src[index + 1] != "\n":
                chars[index + 1] = " "
            index += 2
            continue
        if src.startswith(quote, index):
            _blank(chars, index, index + width)
            return index + width
        if chars[index] != "\n":
            chars[index] = " "
        index += 1
    return index


def _mask_interpolation(chars, src, index):
    """`index` points at the `(` of `\\(`. Return the index after the match."""
    depth = 0
    n = len(src)
    while index < n:
        if src.startswith("//", index):
            end = src.find("\n", index)
            end = n if end < 0 else end
            _blank(chars, index, end)
            index = end
            continue
        if src.startswith("/*", index):
            end = src.find("*/", index + 2)
            end = n if end < 0 else end + 2
            _blank(chars, index, end)
            index = end
            continue
        if src.startswith('"""', index):
            index = _mask_string(chars, src, index, True)
            continue
        if src[index] == '"':
            index = _mask_string(chars, src, index, False)
            continue
        if src[index] == "(":
            depth += 1
        elif src[index] == ")":
            depth -= 1
            index += 1
            if depth == 0:
                return index
            continue
        index += 1
    return index


def _mask_non_code(src):
    """Replace comments and string text with spaces. Newlines stay put."""
    chars = list(src)
    n = len(src)
    index = 0
    while index < n:
        if src.startswith("//", index):
            end = src.find("\n", index)
            end = n if end < 0 else end
            _blank(chars, index, end)
            index = end
            continue
        if src.startswith("/*", index):
            end = src.find("*/", index + 2)
            end = n if end < 0 else end + 2
            _blank(chars, index, end)
            index = end
            continue
        if src.startswith('"""', index):
            index = _mask_string(chars, src, index, True)
            continue
        if src[index] == '"':
            index = _mask_string(chars, src, index, False)
            continue
        index += 1
    return "".join(chars)


def _last_keyword(recent):
    matches = list(re.finditer(r"\b(if|guard|while)\b", "".join(recent)))
    if not matches:
        return None
    return matches[-1].group(1)


def _decl_line_complete(line_text):
    if not line_text or line_text.endswith((":", "{", "(", ",", "=", "\\", ".", ">", "&")):
        return False
    modifiers = (
        r"(?:@\w+|public|private|internal|fileprivate|open|final|static|class|"
        r"override|mutating|nonmutating|weak|unowned|lazy|indirect|nonisolated|"
        r"async|throws|rethrows)"
    )
    if re.fullmatch(modifiers + r"(?:\s+" + modifiers + r")*", line_text):
        return False
    return re.search(
        r"\b(var|let|func|init|subscript|typealias|class|struct|enum|extension|actor|protocol)\b",
        line_text,
    ) is not None


def _next_significant(text, index):
    while index < len(text) and text[index] in " \t\r\n":
        index += 1
    return index


def ios27_availability_issues(contents):
    """Report iOS 27.1 symbols in an `IOS27_1_SDK` true branch that are not covered.

    A use is covered when it sits in the brace body of `if`/`while #available(iOS 27.1`,
    in the remainder of the enclosing brace after `guard #available(iOS 27.1, *) else { ... }`,
    or in the declaration (signature and body) introduced by `@available(iOS 27.1`.

    Limitations, so this stays deterministic and is not a Swift parser:
    - Only line-leading `#if` / `#elseif` / `#else` / `#endif` are directives.
    - Flag conditions use word boundaries. `!(IOS27_1_SDK)` is negation;
      `XIOS27_1_SDK` is not the flag. Larger Boolean expressions are not evaluated.
    - Nested `#if` conditions that do not mention the flag contribute both arms.
      A declaration whose braces are split across those arms can confuse ranges.
    - `#available` covers an `if`/`while` body, or code after a `guard`'s else-brace.
      It does not model `return` or `throw`.
    - `@available` covers the next declaration through its body brace, including
      the signature. A declaration with no brace ends at that declaration line.
    - Only `IOS27_1_SYMBOLS` count. Strings and comments do not; `\\(` interpolations do.
      Raw `#"..."#` strings and nested block comments are not understood.
    """
    masked = _mask_non_code(contents)
    frames = [_Frame("root", True, True, False)]
    brace = paren = 0
    covers = []
    issues = []
    recent = []
    line_no = 1
    index = 0
    length = len(masked)
    in_true = False

    def push_recent(text):
        recent.extend(text)
        if len(recent) > 400:
            del recent[:len(recent) - 400]

    def covered():
        return any(cover["active"] for cover in covers)

    def finish_braceless_declarations(at):
        line_start = masked.rfind("\n", 0, at) + 1
        line_text = masked[line_start:at].strip()
        nxt = _next_significant(masked, at + 1)
        if nxt < length and masked[nxt] == "{":
            return
        if not _decl_line_complete(line_text):
            return
        for cover in covers:
            if (
                cover["kind"] == "attr"
                and cover["phase"] == "decl"
                and paren == cover["anchor_paren"]
                and brace == cover["anchor_brace"]
            ):
                cover["phase"] = "done"
                cover["active"] = False

    while index < length:
        if index == 0 or masked[index - 1] == "\n":
            end = masked.find("\n", index)
            if end < 0:
                end = length
            directive = _parse_directive(masked[index:end])
            if directive:
                _apply_directive(frames, directive, "IOS27_1_SDK")
                in_true = _in_sdk_true(frames)
                index = end + 1 if end < length else length
                if end < length:
                    line_no += 1
                continue
            if not _structure_active(frames):
                in_true = False
                index = end + 1 if end < length else length
                if end < length:
                    line_no += 1
                continue
            in_true = _in_sdk_true(frames)

        if masked.startswith("@available", index) or masked.startswith("#available", index):
            prefix = _AVAILABILITY.match(masked, index)
            cursor = prefix.end() if prefix else index
            if prefix and _IOS27_AVAILABLE.match(masked, cursor):
                if masked[index] == "@":
                    covers.append({
                        "kind": "attr",
                        "phase": "params",
                        "anchor_brace": brace,
                        "anchor_paren": paren,
                        "active": False,
                    })
                else:
                    keyword = _last_keyword(recent)
                    if keyword in ("if", "guard", "while"):
                        covers.append({
                            "kind": "guard" if keyword == "guard" else "if",
                            "phase": "params",
                            "anchor_brace": brace,
                            "anchor_paren": paren,
                            "active": False,
                        })
                push_recent(" ")
                line_no += masked.count("\n", index, cursor)
                index = cursor
                continue

        ident = _IDENT.match(masked, index)
        if ident:
            name = ident.group(0)
            if in_true and name in IOS27_1_SYMBOLS and not covered():
                issues.append(
                    f"line {line_no}: iOS 27.1 symbol {name} is not covered by "
                    "#available(iOS 27.1 or an enclosing @available(iOS 27.1"
                )
            push_recent(name)
            index = ident.end()
            continue

        char = masked[index]
        if char == "{":
            for cover in covers:
                same_depth = paren == cover["anchor_paren"] and brace == cover["anchor_brace"]
                if cover["kind"] == "attr" and cover["phase"] == "decl" and same_depth:
                    cover["phase"] = "body"
                    cover["active"] = True
                elif cover["phase"] == "seek" and same_depth:
                    if cover["kind"] == "guard":
                        cover["phase"] = "else"
                        cover["active"] = False
                    else:
                        cover["phase"] = "body"
                        cover["active"] = True
            brace += 1
            recent.clear()
        elif char == "}":
            brace -= 1
            for cover in covers:
                if cover["phase"] == "body" and brace == cover["anchor_brace"]:
                    cover["phase"] = "done"
                    cover["active"] = False
                elif cover["kind"] == "guard" and cover["phase"] == "else" and brace == cover["anchor_brace"]:
                    cover["phase"] = "rest"
                    cover["active"] = True
                elif cover["phase"] == "rest" and brace < cover["anchor_brace"]:
                    cover["phase"] = "done"
                    cover["active"] = False
            recent.clear()
        elif char == "(":
            paren += 1
            push_recent(char)
        elif char == ")":
            paren -= 1
            push_recent(char)
            for cover in covers:
                if cover["phase"] == "params" and paren == cover["anchor_paren"]:
                    if cover["kind"] == "attr":
                        cover["phase"] = "decl"
                        cover["active"] = True
                    else:
                        cover["phase"] = "seek"
        elif char == "\n":
            finish_braceless_declarations(index)
            line_no += 1
        else:
            push_recent(char)
        index += 1
    return issues


def _unquote(value):
    text = str(value).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return text[1:-1]
    return text


def _is_inherited_only(value):
    tokens = _unquote(value).split()
    return bool(tokens) and all(token == "$(inherited)" for token in tokens)


def _is_sdk_xcconfig(value):
    return Path(_unquote(value)).name == "IOS27_1.xcconfig"


def _is_debug_xcconfig(value):
    return Path(_unquote(value)).name == "Debug.xcconfig"


def _is_compilation_condition_key(key):
    return key == "SWIFT_ACTIVE_COMPILATION_CONDITIONS" or key.startswith(
        "SWIFT_ACTIVE_COMPILATION_CONDITIONS["
    )


def _parse_yaml_subset(text):
    """Indentation maps only. Enough for project.yml configFiles and settings."""
    root = {}
    stack = [(-1, root)]
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        if line.startswith("-") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = _unquote(key.strip())
        value = value.strip()
        if value and value[0] not in "\"'":
            comment = value.find(" #")
            if comment >= 0:
                value = value[:comment].rstrip()
        while len(stack) > 1 and stack[-1][0] >= indent:
            stack.pop()
        parent = stack[-1][1]
        if not isinstance(parent, dict):
            continue
        if value == "" or value in ("|", ">"):
            node = {}
            parent[key] = node
            stack.append((indent, node))
        else:
            parent[key] = _unquote(value)
    return root


def _yaml_condition_issues(node, path, name, issues):
    if not isinstance(node, dict):
        return
    for key, value in node.items():
        here = f"{path}.{key}" if path else key
        if _is_compilation_condition_key(key):
            if not _is_inherited_only(value):
                issues.append(
                    f"{name} project.yml: {here} sets {key} "
                    f"to {value!r}; use $(inherited) so the xcconfig is not overridden"
                )
        else:
            _yaml_condition_issues(value, here, name, issues)


def _yaml_attachment_issues(text, name):
    document = _parse_yaml_subset(text)
    issues = []
    project_files = document.get("configFiles") or {}
    if not isinstance(project_files, dict):
        project_files = {}
    for config, path in project_files.items():
        if _is_sdk_xcconfig(path):
            issues.append(
                f"{name} project.yml: project configFiles[{config}] attaches "
                "IOS27_1.xcconfig; attach it only to target-level Debug-27.1"
            )
    if not _is_debug_xcconfig(project_files.get("Debug-27.1", "")):
        issues.append(
            f"{name} project.yml: project configFiles[Debug-27.1] must attach Debug.xcconfig"
        )
    targets = document.get("targets") or {}
    if not isinstance(targets, dict) or not targets:
        issues.append(f"{name} project.yml: no targets to attach IOS27_1.xcconfig")
        targets = {}
    for target, body in targets.items():
        if not isinstance(body, dict):
            continue
        files = body.get("configFiles") or {}
        attached = False
        if isinstance(files, dict):
            for config, path in files.items():
                if not _is_sdk_xcconfig(path):
                    continue
                if config == "Debug-27.1":
                    attached = True
                else:
                    issues.append(
                        f"{name} project.yml: target {target} configFiles[{config}] attaches "
                        "IOS27_1.xcconfig; only Debug-27.1 may use it"
                    )
        if not attached:
            issues.append(
                f"{name} project.yml: target {target} Debug-27.1 does not attach IOS27_1.xcconfig"
            )
    _yaml_condition_issues(document, "", name, issues)
    return issues


def _matching_brace(text, open_index):
    depth = 0
    index = open_index
    in_string = False
    while index < len(text):
        char = text[index]
        if in_string:
            if char == "\\":
                index += 2
                continue
            if char == '"':
                in_string = False
            index += 1
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def _pbx_objects(text):
    objects = {}
    for match in _PBX_OBJECT.finditer(text):
        end = _matching_brace(text, match.end() - 1)
        if end is None:
            continue
        objects[match.group(1)] = {
            "comment": match.group(2).strip(),
            "body": text[match.end() - 1:end + 1],
        }
    return objects


def _xcconfig_name(body, comment):
    for pattern in (r"\bname = ([^;]+);", r"\bpath = ([^;]+);"):
        match = re.search(pattern, body)
        if not match:
            continue
        base = Path(_unquote(match.group(1))).name
        if base.endswith(".xcconfig"):
            return base
    if comment.endswith(".xcconfig"):
        return Path(comment).name
    return ""


def _config_name(body, comment):
    match = re.search(r"\bname = (\"?)([^;\"]+)\1;", body)
    if match:
        return match.group(2).strip()
    return comment


def _pbx_attachment_issues(text, name):
    objects = _pbx_objects(text)
    configs = {}
    for oid, obj in objects.items():
        body = obj["body"]
        if "isa = XCBuildConfiguration;" not in body:
            continue
        base = None
        base_match = re.search(
            r"baseConfigurationReference = ([A-Fa-f0-9]{24})(?: /\* ([^*]*) \*/)?;",
            body,
        )
        if base_match:
            ref = base_match.group(1)
            if ref in objects:
                base = _xcconfig_name(objects[ref]["body"], objects[ref]["comment"])
            elif base_match.group(2):
                base = Path(base_match.group(2).strip()).name
        configs[oid] = {
            "name": _config_name(body, obj["comment"]),
            "base": base,
            "conditions": [
                (match.group(1), match.group(2).strip())
                for match in _COND_ASSIGN.finditer(body)
            ],
        }

    owners = []
    for obj in objects.values():
        body = obj["body"]
        if "isa = PBXProject;" in body:
            level = "project"
        elif "isa = PBXNativeTarget;" in body:
            level = "target"
        else:
            continue
        list_match = re.search(r"buildConfigurationList = ([A-Fa-f0-9]{24})", body)
        if not list_match or list_match.group(1) not in objects:
            continue
        block = re.search(
            r"buildConfigurations = \((.*?)\);",
            objects[list_match.group(1)]["body"],
            re.S,
        )
        config_ids = re.findall(r"([A-Fa-f0-9]{24})", block.group(1)) if block else []
        owner = _config_name(body, obj["comment"])
        if level == "project":
            owner = "project"
        owners.append((level, owner, config_ids))

    issues = []
    if not any(level == "target" for level, _, _ in owners):
        issues.append(f"{name}: no native target in project.pbxproj to attach IOS27_1.xcconfig")
    for level, owner, config_ids in owners:
        attached_debug = False
        saw_debug = False
        for cid in config_ids:
            config = configs.get(cid)
            if not config:
                continue
            config_name = config["name"]
            if config["base"] == "IOS27_1.xcconfig":
                if level == "project":
                    issues.append(
                        f"{name}: IOS27_1.xcconfig is attached to project-level {config_name} "
                        "configuration; attach it only to target-level Debug-27.1"
                    )
                elif config_name != "Debug-27.1":
                    issues.append(
                        f"{name}: target {owner} {config_name} attaches IOS27_1.xcconfig; "
                        "only Debug-27.1 may use it"
                    )
            if level == "target" and config_name == "Debug-27.1":
                saw_debug = True
                if config["base"] == "IOS27_1.xcconfig":
                    attached_debug = True
            for key, value in config["conditions"]:
                if _is_inherited_only(value):
                    continue
                where = "project-level" if level == "project" else f"target {owner}"
                issues.append(
                    f"{name}: {where} {config_name} sets {key} "
                    f"to {value!r}; use $(inherited) so the xcconfig is not overridden"
                )
        if level == "target" and not (saw_debug and attached_debug):
            issues.append(f"{name}: target {owner} Debug-27.1 does not attach IOS27_1.xcconfig")
        if level == "project":
            debug_271 = [
                configs[cid]
                for cid in config_ids
                if cid in configs and configs[cid]["name"] == "Debug-27.1"
            ]
            if not debug_271 or any(cfg["base"] != "Debug.xcconfig" for cfg in debug_271):
                issues.append(f"{name}: project-level Debug-27.1 must attach Debug.xcconfig")
    return issues


def xcconfig_attachment_issues(pbxproj, project_yml, name):
    """Require target-level IOS27_1.xcconfig and project-level Debug.xcconfig.

    project.yml `configFiles` and the generated project.pbxproj
    `baseConfigurationReference` are both checked. Project-level Debug-27.1
    must attach Debug.xcconfig. A literal SWIFT_ACTIVE_COMPILATION_CONDITIONS
    on a project or target configuration, including a conditional key such as
    SWIFT_ACTIVE_COMPILATION_CONDITIONS[sdk=iphonesimulator*], overrides the
    xcconfig; `$(inherited)` does not. Unset is allowed.
    """
    return _pbx_attachment_issues(pbxproj, name) + _yaml_attachment_issues(project_yml, name)


def _xcconfig_assignments(text):
    rows = []
    for raw in text.splitlines():
        line = raw.split("//", 1)[0].strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        rows.append((key.strip().strip('"'), value.strip()))
    return rows


def _condition_assignments(text):
    return [
        (key, value)
        for key, value in _xcconfig_assignments(text)
        if _is_compilation_condition_key(key)
    ]


def xcconfig_flag_issues(ios_xcconfig, debug_xcconfig):
    """Check the xcconfig assignment lines, not comments.

    IOS27_1.xcconfig must set SWIFT_ACTIVE_COMPILATION_CONDITIONS to a value
    that contains both $(inherited) and IOS27_1_SDK. `= IOS27_1_SDK` alone
    drops DEBUG from the lower layer. Debug.xcconfig must include DEBUG.
    Conditional keys are held to the same tokens.
    """
    issues = []

    def tokens_of(value):
        return _unquote(value).split()

    ios_rows = _condition_assignments(ios_xcconfig)
    if not ios_rows or any(
        "$(inherited)" not in tokens_of(value) or "IOS27_1_SDK" not in tokens_of(value)
        for _, value in ios_rows
    ):
        issues.append(
            "IOS27_1.xcconfig must set SWIFT_ACTIVE_COMPILATION_CONDITIONS "
            "to include both $(inherited) and IOS27_1_SDK; "
            "a value without $(inherited) drops DEBUG"
        )
    debug_rows = _condition_assignments(debug_xcconfig)
    if not debug_rows or any("DEBUG" not in tokens_of(value) for _, value in debug_rows):
        issues.append(
            "Debug.xcconfig must set SWIFT_ACTIVE_COMPILATION_CONDITIONS to include DEBUG"
        )
    return issues


def _ignored_skill_resource(path):
    return "__pycache__" in path.parts or path.suffix == ".pyc"


def _skill_inventory(directory):
    """Include empty directories and binary files; never follow symlinks."""
    entries = {}

    def visit(folder):
        for path in sorted(folder.iterdir()):
            relative = path.relative_to(directory)
            if _ignored_skill_resource(relative):
                continue
            if path.is_symlink():
                entries[relative] = ("symlink", str(path.readlink()).encode())
            elif path.is_dir():
                entries[relative] = ("directory", b"")
                visit(path)
            else:
                entries[relative] = ("file", path.read_bytes())

    visit(directory)
    return entries


def _skill_frontmatter_issues(contents, name):
    """Check required scalar metadata, including folded/literal descriptions.

    This deliberately does not parse arbitrary YAML. Optional metadata is left
    alone; name and description accept plain, quoted, or block string values.
    """
    lines = contents.splitlines()
    if not lines or lines[0] != "---":
        return ["Missing YAML frontmatter"]
    end = next((i for i in range(1, len(lines)) if lines[i] in ("---", "...")), None)
    if end is None:
        return ["Unclosed YAML frontmatter"]
    fields = {}
    issues = []
    for index, line in enumerate(lines[1:end], 1):
        match = re.match(r"^(name|description):\s*(.*)$", line)
        if not match:
            continue
        key, value = match.groups()
        if key in fields:
            issues.append(f"Duplicate frontmatter {key}")
        if re.fullmatch(r"[>|][+-]?(?:\s+#.*)?", value):
            block = []
            for continuation in lines[index + 1:end]:
                if continuation and not continuation[0].isspace():
                    break
                block.append(continuation.strip())
            value = " ".join(block).strip()
        elif value.startswith(("'", '"')):
            quote = value[0]
            quoted = re.fullmatch(r"(['\"])(.*)\1(?:\s+#.*)?", value)
            value = quoted.group(2) if quoted else ""
            if quote == "'":
                value = value.replace("''", "'")
        else:
            value = re.sub(r"\s+#.*$", "", value).strip()
            if (
                value.startswith(("#", "[", "{"))
                or value.lower() in ("null", "~", "true", "false")
                or re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value)
            ):
                value = ""
        fields[key] = value
    if fields.get("name") != name:
        issues.append(f"Frontmatter name must match directory {name!r}")
    if not fields.get("description", "").strip():
        issues.append("Frontmatter description must be a nonempty string")
    return issues


def _markdown_link_destinations(contents):
    """Extract common inline/image links, reference definitions, and HTML src/href.

    Fenced code, inline code, and HTML comments are ignored. This is a local
    dependency check, not a full CommonMark parser or a heading-anchor checker.
    Inline destinations support escaped characters and one nested parenthesis.
    """
    visible = []
    fence = None
    for line in contents.splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not line[marker.end():].strip():
                fence = None
            visible.append("\n" if line.endswith("\n") else "")
        elif marker:
            fence = marker[1]
            visible.append("\n" if line.endswith("\n") else "")
        else:
            visible.append(line)
    text = "".join(visible)
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    text = re.sub(r"(`+).*?\1", lambda m: "\n" * m[0].count("\n"), text, flags=re.S)
    destination = r"(?:<(?P<angle>[^>\n]+)>|(?P<bare>(?:\\.|[^\s()\\]|\((?:\\.|[^()\\])*\))+))"
    patterns = (
        re.compile(r"(?<!\\)!?\[[^\]\n]*\]\(\s*" + destination + r"(?:\s+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^()\n]*\)))?\s*\)"),
        re.compile(r"^ {0,3}\[[^\]\n]+\]:[ \t]*" + destination, re.M),
    )
    for pattern in patterns:
        for match in pattern.finditer(text):
            yield text.count("\n", 0, match.start()) + 1, match["angle"] or match["bare"]
    for tag in re.finditer(r"<[^>]+>", text):
        for attr in re.finditer(r"\b(?:href|src)\s*=\s*(['\"])(.*?)\1", tag[0], re.I):
            yield text.count("\n", 0, tag.start()) + 1, attr[2]


def _skill_link_issues(package, relative, contents):
    issues = []
    package_root = package.resolve()
    for line, destination in _markdown_link_destinations(contents):
        destination = unescape(re.sub(r"\\(.)", r"\1", destination))
        label = f"{relative.as_posix()}:{line}"
        try:
            url = urlsplit(destination)
        except ValueError:
            issues.append(f"{label}: Invalid link destination {destination!r}")
            continue
        if url.scheme.lower() != "file" and (url.scheme or url.netloc):
            continue
        path = unquote(url.path)
        if not path and not url.scheme:  # Same-document anchors and queries.
            continue
        try:
            target = (package / relative.parent / path).resolve()
            target_relative = target.relative_to(package_root)
            inside = url.scheme.lower() != "file" and not Path(path).is_absolute()
        except (ValueError, OSError, RuntimeError):
            inside = False
        if not inside:
            issues.append(f"{label}: Local dependency escapes skill package: {destination}")
        elif _ignored_skill_resource(target_relative) or not target.exists():
            issues.append(f"{label}: Missing local dependency: {destination}")
    return issues


def skill_package_issues(repo_root):
    """Validate every skills/<name> package and its complete installable mirror.

    Both trees must contain the same files (byte for byte) and directories.
    Python runtime caches are excluded. Local Markdown dependencies must resolve
    inside the individual package so copying only that package remains usable.
    No remote URL is fetched and fragment identifiers are not heading-checked.
    """
    repo_root = Path(repo_root)
    source_root = repo_root / "skills"
    mirror_root = repo_root / ".agents/skills"
    issues = []
    if not source_root.is_dir():
        return ["Missing skills/ directory"]
    packages = {
        path.name: path for path in sorted(source_root.iterdir())
        if path.is_dir() and not _ignored_skill_resource(path.relative_to(source_root))
    }
    if not packages:
        issues.append("No skill packages found under skills/")
    if mirror_root.is_dir():
        for path in sorted(mirror_root.iterdir()):
            if not _ignored_skill_resource(path.relative_to(mirror_root)) and path.name not in packages:
                issues.append(f"Extra mirror entry: .agents/skills/{path.name}")
    for name, package in packages.items():
        prefix = f"skills/{name}"
        mirror = mirror_root / name
        if package.is_symlink():
            issues.append(f"{prefix}: Skill packages must not be symlinks")
            continue
        entries = _skill_inventory(package)
        skill = entries.get(Path("SKILL.md"))
        if not skill or skill[0] != "file":
            issues.append(f"Missing {prefix}/SKILL.md")
        else:
            try:
                issues.extend(f"{prefix}/SKILL.md: {issue}" for issue in _skill_frontmatter_issues(skill[1].decode("utf-8"), name))
            except UnicodeDecodeError:
                issues.append(f"{prefix}/SKILL.md: Expected UTF-8 text")
        has_reference = entries.get(Path("reference.md"), (None,))[0] == "file"
        has_references = any(len(path.parts) > 1 and path.parts[0] == "references" and kind == "file" for path, (kind, _) in entries.items())
        if not (has_reference or has_references):
            issues.append(f"{prefix}: Missing reference.md or nonempty references/ directory")
        for relative, (kind, data) in entries.items():
            if kind == "symlink":
                issues.append(f"{prefix}/{relative}: Skill resources must not be symlinks")
            elif kind == "file" and relative.suffix.lower() in (".md", ".markdown"):
                try:
                    issues.extend(f"{prefix}/{issue}" for issue in _skill_link_issues(package, relative, data.decode("utf-8")))
                except UnicodeDecodeError:
                    issues.append(f"{prefix}/{relative}: Expected UTF-8 Markdown")
        if mirror.is_symlink() or not mirror.is_dir():
            issues.append(f"Missing real mirror directory: .agents/skills/{name}")
            continue
        mirrored = _skill_inventory(mirror)
        for relative in sorted(entries.keys() | mirrored.keys()):
            label = f".agents/skills/{name}/{relative}"
            if relative not in mirrored:
                issues.append(f"Missing mirror entry: {label}")
            elif relative not in entries:
                issues.append(f"Extra mirror entry: {label}")
            elif entries[relative] != mirrored[relative]:
                issues.append(f"Mirror differs: {label}")
    return issues


def main():
    failures.extend(skill_package_issues(ROOT))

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
        for issue in ios27_availability_issues(contents):
            failures.append(f"{label}: {issue}")
        guard_count += contents.count("#if IOS27_1_SDK")
        check(not re.search(r"\.hingeAngle\b", contents), f"hingeAngle is not a symbol: {label}")
        check(not re.search(r"\b(?:windowScene|scene)\.interfaceOrientation\b", contents),
              f"Deprecated UIWindowScene.interfaceOrientation: {label}")
        check("UISplitArrangementViewProperties" not in contents, f"Unverified split view properties: {label}")
        check("setViewProperties" not in contents, f"Unverified setViewProperties: {label}")
    check(guard_count >= 7, "iOS 27.1 compile flag missing from demos")
    for issue in xcconfig_flag_issues(
        load("Demos/Config/IOS27_1.xcconfig"),
        load("Demos/Config/Debug.xcconfig"),
    ):
        failures.append(issue)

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
        yml = load(f"Demos/{name}/project.yml")
        for issue in xcconfig_attachment_issues(project, yml, name):
            failures.append(issue)
    for name in ("README.md", "README.zh-CN.md"):
        check("Demos/README.md" in load(name), f"Missing demo link in {name}")

    if failures:
        print("FAILED:")
        for failure in failures:
            print("  -", failure)
        sys.exit(1)
    print(f"PASS: skill packages, mirrors, local dependencies, guards, API checks and {len(sources)} Swift sources.")


if __name__ == "__main__":
    main()
