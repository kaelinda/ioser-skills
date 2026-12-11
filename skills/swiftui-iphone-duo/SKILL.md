---
name: swiftui-iphone-duo
description: >-
  Audit, implement, and validate SwiftUI adaptation for Apple's foldable iPhone Duo
  and resizable iPhone windows: container geometry, size classes, NavigationSplitView,
  vertical toolbars, iOS 27.1 ArrangementView, GeometryProxy reserved regions,
  onHingeChange, state continuity, and Device Hub validation. Use for SwiftUI apps
  or SwiftUI-owned views in mixed projects; use uikit-iphone-duo for UIKit-owned
  controllers and hosting boundaries.
---

# SwiftUI iPhone Duo

Drive SwiftUI layouts from the space the view actually receives—container geometry, size classes, safe areas, and reserved regions—not from device names, screen singletons, orientation, or hinge angle.

## When to use

- Auditing or adapting a SwiftUI app (or SwiftUI-owned views hosted via `UIHostingController`) for iPhone Duo and continuous window resizing.
- Choosing between `NavigationSplitView`, `ArrangementView` (`.split` / `.overlay`), `ViewThatFits` / `AnyLayout`, and `GeometryProxy.reservedRegions(...)`.
- Handling vertical toolbars (`toolbarVerticalEdge`, `toolbarVerticalBehavior`, `ToolbarOverflowMenu`, `ToolbarItemVisibilityPriority`), state continuity across fold/unfold, or `onHingeChange` interactions.

For UIKit-owned view controllers, navigation controllers, or `UIHostingController` container boundaries, use `uikit-iphone-duo` (and `uikit-app-resizability` for legacy UIKit migration). This package is an independent SwiftUI workflow and does not replace Apple's App Resizability skill (`xcrun agent skills export`).

## Workflow

1. **Record baseline first.** Identify the target, linked SDK, Minimum Deployment Target, supported orientations, scene configuration, and test scheme. Preserve the deployment target and unrelated capabilities unless explicitly authorized to change them. If the user asks for an audit or review, leave project files unchanged.
2. **Read references selectively.** Start with [references/guide.md](references/guide.md) for SDK baselines, API selection, migration phases, and code templates; use [references/acceptance-matrix.md](references/acceptance-matrix.md) for Device Hub QA and release gates. Run [scripts/audit_swiftui.py](scripts/audit_swiftui.py) for a read-only static candidate inventory when auditing an existing codebase.
3. **Fix geometry and state before adding Duo enhancements.**
   - Size from `GeometryReader`, `onGeometryChange(for:of:action:)`, `ViewThatFits`, `AnyLayout`, `horizontalSizeClass`, `verticalSizeClass`, and `displayScale`. Do not branch layout on `UIScreen.main`, `UIDevice.current.orientation`, `userInterfaceIdiom`, hardcoded device dimensions, or hinge angle.
   - Emit discrete layout modes or `Bool` flags from `onGeometryChange`; never feed per-pixel geometry back into a global model that resizes the same container.
   - Hoist selection IDs, drafts, navigation paths, and media/editor sessions above interchangeable layout branches so folding never drops drafts, resets playback, or duplicates writes.
   - Prefer system `NavigationSplitView`, `NavigationStack`, `TabView`, `toolbar` (with `Label` titles + symbols), and standard sheets/alerts/menus. Keep interactive controls inside safe areas (`safeAreaInset`, `safeAreaPadding`).
4. **Use iOS 27.1 Duo APIs intentionally and guard them properly.**
   - Use `ArrangementView` (`.split` / `.overlay`) for two related content panes—not as a replacement for navigation stacks or inside scroll/list containers. Always keep secondary actions reachable when only the primary pane is displayed.
   - Use `GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)` only where custom canvases, grids, or floating controls actually collide with `.division` (fold) or `.occlusion` (camera/cutout).
   - Use `View.onHingeChange(isEnabled:_:)` only for physical interaction effects, never for column counts or layout breakpoints.
   - Guard iOS 27.1 symbols at **compile time** with a custom SDK flag (e.g. `#if IOS27_1_SDK`) and at **runtime** with `if #available(iOS 27.1, *)` / `@available(iOS 27.1, *)` plus a reachable fallback. Xcode 27 and Xcode 27.1 both ship Swift 6.4, so `#if compiler(>=6.4)` is not an SDK guard.
5. **Validate and report facts separately.** Build with Xcode 27.1+ when available, run targeted tests, and verify fold/unfold/half-fold transitions in **Device Hub -> iPhone Duo Simulator** plus standard iPhone and minimum supported OS runtimes. Report static findings, builds, Simulator results, and physical device results separately; mark unexecuted checks as `not-run`.

## Review checklist

- [ ] Layout branches on container geometry, size classes, safe areas, and reserved regions—not `UIScreen.main`, orientation, idiom, device model, or hinge angle.
- [ ] `NavigationSplitView` / `NavigationStack` selection, drafts, and active media/network sessions survive fold -> unfold -> fold without reset or duplicate writes.
- [ ] Toolbar items provide `Label` titles and icons, critical actions remain reachable in vertical bars and overflow menus, and vertical bars are not globally disabled for a single control.
- [ ] `ArrangementView` is not embedded inside `List`/`ScrollView` and provides an alternate entry when `.axes(...)` hides the secondary pane.
- [ ] `.division` and `.occlusion` reserved regions are handled separately without double-counting margins or breaking RTL mirroring.
- [ ] Every iOS 27.1 symbol is guarded with `#if IOS27_1_SDK` (or project SDK flag) and `#available(iOS 27.1, *)` with a working fallback.
- [ ] Mixed UIKit/SwiftUI screens have a single clear owner for navigation chrome, keyboard insets, and modal presentations.

## Additional resources

- SwiftUI adaptation guide, API table, strategy trade-offs, and code templates: [references/guide.md](references/guide.md)
- Pre-release acceptance matrix (D01–D10) and verification template: [references/acceptance-matrix.md](references/acceptance-matrix.md)
- Read-only static layout risk scanner: [scripts/audit_swiftui.py](scripts/audit_swiftui.py)
- Apple [Prepare your app for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/) and [Designing for iPhone Duo (HIG)](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo)
