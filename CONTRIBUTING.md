# Contributing

Thanks for helping keep these skills accurate. Issues and pull requests are welcome.

## What belongs here

A skill is a directory under `skills/<name>/` with:

- `SKILL.md` — YAML frontmatter (`name` must match the directory; `description` must say what the skill does and when to use it), then short rules a coding agent can follow. Keep this file focused, under about 300 lines.
- `reference.md` or `references/` — API details or task guides, minimum iOS version, original samples, availability fallbacks, and explicit verification limits. A task-based skill may use `reference.md` as its index.
- Optional `scripts/` and `assets/` — portable tooling and templates that belong to the skill. Keep required resources inside its directory so a single-skill installation works.

After you add or edit a skill, copy its complete directory to `.agents/skills/<name>/`, including nested references, scripts and assets. The two trees must match byte for byte. Do not copy Python caches. The validator discovers skill directories automatically and checks their local Markdown dependencies. Update `skills/README.md`, `README.md`, and `README.zh-CN.md` if the set of skills changes.

## How to write an API down

Apple’s documentation is the source of truth. Prefer a symbol page on developer.apple.com over a blog, a forum, or another skills repo.

- State the iOS version from the documentation’s availability.
- If a page marks the symbol beta, say so.
- If you could not open the page, or the page does not mention the behavior, label that item **unverified** or **not found**. Do not guess a signature.
- For symbols that exist only in a newer SDK (today, iOS 27.1), show `#available`. For iOS 27.1 symbols, use `#if IOS27_1_SDK` **only with Xcode 27.1**, plus `#available` for runtime compatibility. The demo `Debug-27.1` configuration attaches `Demos/Config/IOS27_1.xcconfig` at the target, above the project `DEBUG` setting, so both conditions survive. Apple reports Swift 6.4 for both Xcode 27 and Xcode 27.1, so `#if compiler(>=6.4)` is not an SDK check. `canImport(UIKit)` also cannot detect those symbols.
- Write samples yourself. Do not paste code from another repository or from Apple’s articles.
- Paraphrase. Do not copy documentation sentences or another skill’s prose.

## Licenses

This project is MIT (see `LICENSE`).

Do not copy material from a repository that has no license. Do not copy from a derivative whose author says the upstream license does not allow reuse. If you incorporate Apache-2.0 material, keep that project’s `NOTICE` and state what you changed. MIT sources may inform scope, but copying their text still requires attribution and is discouraged here: write a UIKit-specific skill instead.

See `ATTRIBUTION.md` before adding a new upstream.

## Review

Check that:

- `name` in the frontmatter matches the directory
- every new symbol has a doc link and an iOS version, or is in the unverified list
- samples use only symbols you verified, plus availability checks, and do not confuse compiler and SDK versions
- `.agents/skills/` matches `skills/`

## Migration skills and checks

- Treat a scanner hit as a candidate. Give every candidate a conclusion; a valid use can be retained with evidence and requires no artificial diff.
- Separate audit-only requests from requests to implement a migration. Keep required call-chain and invalidation updates together, and avoid unrelated cleanup.
- Review purpose before replacing an API. Include cases that should change, cases that should stay, and cases that need project context, in both Swift and Objective-C where applicable.
- Record target/configuration, SDK and deployment target. A key found in a source plist or xcconfig is not a resolved build setting, and a missing declaration is not proof of absence.
- Report scan, semantic review, resolved configuration, build and runtime verification separately. A skipped or unexecuted check is `not-run`, never `pass`.
- Add behavioral regression tests for scanners or validation changes. Do not assert exact prose or require every candidate to be edited.

Run `python3 -B -m unittest discover -s scripts/tests -t scripts/tests` and `python3 -B scripts/validate_repo.py`. Native app builds and resize tests require macOS/Xcode; record their actual execution status in the report.
