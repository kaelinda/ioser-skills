# Interface idiom and layout intent

## Inspect the original decision

Find device/idiom reads and helpers such as `isPad`, including macros and cached
flags. Read their definitions and call sites. A helper may include Catalyst or
other cases; changing its name or one comparison must not silently discard them.

| Purpose | Review outcome |
| --- | --- |
| Choose columns, sidebar, or content density from presumed width | Use actual available width or horizontal size class. |
| Hide a tall header because space is limited vertically | Use actual height or vertical size class. |
| Choose UI behavior that genuinely belongs to an interface idiom | Keep the comparison; use the local trait environment when that is the intended context. |
| Identify device type in analytics or choose a device-specific resource | Retain the appropriate device-based value. |
| Gate a product feature, entitlement, or platform-only integration | Preserve the policy; request context if its intent cannot be inferred. |

A size class and an idiom are not equivalent. The purpose is to correct an
assumption about available space, not to rename every phone/pad check. Do not
replace a capability query with size class, or infer a capability from a width.

## Update all consumers that depend on the decision

Classify each helper use independently: the same helper can serve layout and
analytics. Avoid changing a global helper's semantics for all callers just to fix
one view. Read traits from the nearby view or controller, or inject context where
ownership requires it. Preserve a suitable existing parameter.

A process-wide idiom value may have been stable, but the replacement size class
can change during a session. Reevaluate the affected constraints, visibility,
and any cached derived state on the relevant trait change. Use the availability
and fallback strategy in [screen.md](screen.md); keep an explicit initial update.
Do not rebuild the model or navigation state merely to rearrange its views.

## Verify

Test narrow and wide windows independent of the physical device. Check both axes
where relevant, repeated transitions, and preservation of selection and draft
text. Confirm legitimate telemetry, platform, test-fixture, and capability checks
remain correct. Include `retained` findings in the final audit with their reasons.

Sources: [UITraitCollection](https://developer.apple.com/documentation/uikit/uitraitcollection),
[The adaptive model](https://developer.apple.com/library/archive/featuredarticles/ViewControllerPGforiPhoneOS/TheAdaptiveModel.html),
[Modernize your UIKit app](https://developer.apple.com/videos/play/wwdc2026/278/).
