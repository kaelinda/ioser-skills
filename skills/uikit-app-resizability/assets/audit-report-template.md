# UIKit resizability audit

## Scope

- Mode: audit / migrate
- Project or files, repository revision, and excluded paths:
- Target / scheme / configuration:
- Xcode / SDK / deployment target:
- Languages and UI lifecycle ownership:
- Date and review environment:
- Requested behavior and unresolved product decisions:

## Project preflight

| Item | Resolved value | Evidence | Status / limitation |
| --- | --- | --- | --- |
| Target settings and generated/built Info.plist | | | |
| Launch-screen declaration | | | |
| Supported orientations | | | |
| Scene manifest, delegate routing, and window ownership | | | |
| Multiple simultaneous scenes policy | | | |
| UIRequiresFullScreen | | | |
| UIRequiresFullScreenIgnoredStartingWithVersion | | | |

Use resolved values when available. Label raw configuration observations and
unknown values explicitly; absence in one source file is not a resolved result.

## Inventory and review coverage

- Scanner command and version/revision:
- Files scanned (`inventory.scanned_files`):
- Files skipped (`inventory.skipped`), exclusion patterns, and reasons:
- Additional files inspected manually:
- Candidate totals by task and review status:

The scanner JSON is an initial candidate inventory, not a finished audit. Preserve
its finding IDs and detector status, then record semantic review and evidence.

| ID | Task / rule | Path:line | Detector status | Review status | Evidence and reasoning | Change / retention reason | Validation links |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | needs-review | needs-review | | | |

`review_status`: **needs-review**, **fix-recommended**, **changed**, **retained**, or **blocked**.
Use `fix-recommended` for a confirmed issue in an audit-only report; reserve
`changed` for an actual modification and `needs-review` for an unreviewed candidate.
A retained item needs a semantic reason; a blocked item needs a concrete missing
dependency or decision. Changed does not mean tested. Every candidate needs an
entry, including valid non-layout uses. Do not require a diff for every file.

## Validation evidence

| Check | Status | Command or scenario | Evidence / observed result | Reason when not run |
| --- | --- | --- | --- | --- |
| Scan execution | not-run | | | |
| Resolved target/configuration and resulting Info.plist | not-run | | | |
| Semantic review and inventory closure | not-run | | | |
| Build: each affected configuration | not-run | | | |
| Oldest supported OS path | not-run | | | |
| Repeated narrow/wide resizing and rotation | not-run | | | |
| Asymmetric safe area and right-to-left layout | not-run | | | |
| Keyboard states and content visibility | not-run | | | |
| Scene startup, activation, restoration, and routing | not-run | | | |
| Independent scenes, if enabled | not-run | | | |
| Selection, navigation, scroll, text, and focus preservation | not-run | | | |

Only use **pass**, **fail**, or **not-run**. Keep `not-run` for unavailable or
out-of-scope checks and explain why. `validation.scan.status: pass` only means
the scan completed; it does not certify migration, compilation, or runtime behavior.
Never populate pass from intended behavior, a generated screenshot, or an unrun
command. Link actual logs or observed scenarios where available.

## Outcome and remaining work

- Changes made, if authorized, and their purpose:
- Valid uses retained:
- Blocked / unreviewed items and the concrete next step:
- Configuration changes still requiring behavior validation:
- Runtime or device scenarios that remain untested:
- Official sources used, community reference commit, and SDK uncertainties:

State the narrowest supported conclusion, such as “candidate scan completed;
semantic review complete; target build and device resizing not run.” Do not turn
an empty finding list into “fully adapted.”
