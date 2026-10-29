# Screen and local environment

## Find candidates

Inspect `UIScreen.main` / `[UIScreen mainScreen]`, cached screen sizes or scale,
global-window selection, and helpers that hide those accesses. Inspect the helper's
definition and consumers; a text match alone does not identify a defect.

## Classify by the consumer

| Intent | Direction | Preserve or investigate |
| --- | --- | --- |
| Lay out a view or its children | Read that container's current bounds or use constraints | Do not substitute screen bounds for a view's bounds. |
| Render at the current environment's scale | Read the nearby view/controller trait collection | Keep an existing explicit scale parameter; do not change it into a trait collection without need. |
| Obtain actual physical-display information | Follow the relevant window scene to its screen | `nativeScale` and display coordinates are not interchangeable with trait scale or view points. |
| Generate a fixed-resolution export | Keep the export's specified scale and dimensions | Device pixel density may intentionally be irrelevant. |
| No view/scene is reachable | Trace ownership and callers | Inject the needed context only after establishing who owns it; never choose an arbitrary connected scene. |

Keep nil-window and version guards. Before a view joins a window, absence of a
screen is a valid state: defer display-dependent work or preserve a documented
fallback. Do not invent a hardcoded scale to make an optional disappear.

## Keep the result fresh

Trace the value beyond the immediate expression. A local image-generation call
can still produce a long-lived cached image. Layer widths, constraints, images,
and helper caches must be recomputed when their inputs change.

On iOS 17+, explicitly register for the needed traits when work is outside an
appropriate tracked method. On iOS 18+, supported automatic-tracking methods may
supply the update path. For older deployments, retain a relevant-trait comparison
in `traitCollectionDidChange`. Initial calculation is required separately from a
change observer. Reuse one update helper; do not register on every layout pass.

When changing a helper's signature, update the known callers together. A public
API compatibility wrapper requires a real source for the missing context; there
is no universal safe value it can forward. Record that decision as blocked when
the source cannot be established.

## Verify

Check all changed callers, nil contexts, cache refresh, coordinate-space units,
and supported OS paths. Build the target. Exercise resizing and, where supported,
moving the scene between displays; verify rendered output updates without losing
state. A successful grep for the old API is only a static check.

Sources: [displayScale](https://developer.apple.com/documentation/uikit/uitraitcollection/displayscale),
[trait changes](https://developer.apple.com/documentation/uikit/adapting-your-app-when-traits-change),
[Modernize your UIKit app](https://developer.apple.com/videos/play/wwdc2026/278/).
Version details are in [reference.md](../reference.md).
