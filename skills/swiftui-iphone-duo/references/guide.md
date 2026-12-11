# SwiftUI iPhone Duo Adaptation Guide

For SwiftUI apps and SwiftUI views hosted inside `UIHostingController`. Based on Apple's public APIs (checked against Apple documentation; iOS 27.1 symbols are marked beta on retrieved pages). Code samples below are structural templates—compile and verify them in your target Xcode project and scheme.

**Recommended order:** first ensure existing flows work in any container size without losing state, then make the unfolded inner display genuinely more productive, and only then add posture-specific enhancements. A fold transition must never discard drafts, pop to root unexpectedly, restart media playback, or cancel/duplicate an in-flight submission.

## 1. Build Baseline: Linked SDK vs. Minimum Deployment Target

| Linked SDK | Documented Duo Runtime Behavior | Team Action |
| --- | --- | --- |
| iOS 26 or earlier | Runs centered in compatibility layout on the inner display; outer display avoids side system regions | Capture production screenshots as a baseline; do not treat compatibility mode as adapted |
| iOS 27.0 | Resizes dynamically; inner display still reserves space for a side status bar | Surface geometry, state, and navigation regressions early |
| iOS 27.1 or later | Uses the full display area on both screens; system toolbars and tab bars can adopt vertical placement | Use Xcode 27.1+ as the adaptation baseline; verify vertical bars, asymmetric safe areas, and custom controls |

- Upgrading the **linked SDK** does not require raising the **Minimum Deployment Target**.
- Guard iOS 27.1 symbols with both a compile-time SDK flag (`#if IOS27_1_SDK`) and runtime availability (`if #available(iOS 27.1, *)` / `@available(iOS 27.1, *)`), keeping a working fallback on older runtimes. Xcode 27 and Xcode 27.1 both report Swift 6.4, so `#if compiler(>=6.4)` cannot detect the 27.1 SDK.
- Locking interface orientation does not lock window size, and `UIRequiresFullScreen` does not stop fold/unfold resizing. Outer-to-inner transitions are not a reason to spawn a second window.

Official sources: [Prepare for iPhone Duo](https://developer.apple.com/iphone-duo/prepare/) · [Prepare your app for iPhone Duo (Tech Talk 111461)](https://developer.apple.com/videos/play/tech-talks/111461/) · [Designing for iPhone Duo (HIG)](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo)

## 2. Official SwiftUI APIs

| Need | SwiftUI API & Minimum iOS | Guidance |
| --- | --- | --- |
| Measure available space | [`GeometryReader`](https://developer.apple.com/documentation/swiftui/geometryreader) / `GeometryProxy.size` (13+); [`onGeometryChange(for:of:action:)`](https://developer.apple.com/documentation/swiftui/view/ongeometrychange(for:of:action:)) (16+); [`horizontalSizeClass`](https://developer.apple.com/documentation/swiftui/environmentvalues/horizontalsizeclass), [`verticalSizeClass`](https://developer.apple.com/documentation/swiftui/environmentvalues/verticalsizeclass), [`displayScale`](https://developer.apple.com/documentation/swiftui/environmentvalues/displayscale) | Use size class for interaction pattern, local point size for layout, and environment scale for pixel math. Never equate `regular` with iPad |
| Reflow controls to fit | [`ViewThatFits`](https://developer.apple.com/documentation/swiftui/viewthatfits), [`AnyLayout`](https://developer.apple.com/documentation/swiftui/anylayout) (16+) | `ViewThatFits` selects the first fitting candidate; `AnyLayout` changes layout without replacing child view identity. Keep business state above layout branches |
| List -> Detail navigation | [`NavigationStack`](https://developer.apple.com/documentation/swiftui/navigationstack), [`NavigationSplitView`](https://developer.apple.com/documentation/swiftui/navigationsplitview) (16+) | Let the system collapse/expand columns; own `selection`/`path` above column branches; prefer system `TabView`, `toolbar`, and standard sheet/alert/menu |
| Vertical toolbars & overflow | System `toolbar` with `Label`; [`ToolbarOverflowMenu`](https://developer.apple.com/documentation/swiftui/toolbaroverflowmenu) and [`ToolbarItemVisibilityPriority`](https://developer.apple.com/documentation/swiftui/toolbaritemvisibilitypriority) (27.0+); [`toolbarVerticalEdge`](https://developer.apple.com/documentation/swiftui/environmentvalues/toolbarverticaledge), `toolbarVerticalBehavior(_:)`, and [`toolbarVerticalCompressionBehavior`](https://developer.apple.com/documentation/swiftui/environmentvalues/toolbarverticalcompressionbehavior) (27.1+) | `toolbarVerticalEdge` reports the preferred edge (`HorizontalEdge?`), not whether a vertical bar is currently visible. Intervene in ordering only when real priority conflicts occur |
| Local bar / keyboard avoidance | [`safeAreaInset`](https://developer.apple.com/documentation/swiftui/view/safeareainset(edge:alignment:spacing:content:)) (15+); [`safeAreaPadding`](https://developer.apple.com/documentation/swiftui/view/safeareapadding(_:_:)) (17+) | Avoid hardcoded bar heights; let scrollable content clear floating controls; full-bleed backgrounds may ignore safe areas, interactive controls should not |
| Two related content panes | [`ArrangementView`](https://developer.apple.com/documentation/swiftui/arrangementview), `.arrangementViewStyle(.split / .overlay)`, [`overlayArrangementZIndex`](https://developer.apple.com/documentation/swiftui/environmentvalues/overlayarrangementzindex) (27.1+) | Layout container for related content, not a navigation container; system reflows on fold without model checks |
| Manual fold / cutout avoidance | [`ReservedRegion`](https://developer.apple.com/documentation/swiftui/reservedregion/) and [`GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)`](https://developer.apple.com/documentation/swiftui/geometryproxy/reservedregions(kind:options:layoutdirectionbehavior:)) (27.1+) | Reserve for custom canvases, grids, and floating controls; `.division` (fold) and `.occlusion` (camera/cutout) have different semantics |
| Hinge-driven interaction | [`onHingeChange(isEnabled:_:)`](https://developer.apple.com/documentation/swiftui/view/onhingechange(isenabled:_:)) (27.1+) with `DeviceHingeContext` | Use for physical effects or gesture-like input, never for primary layout; handle `context.hinge == nil` and posture exit cleanly |
| Outer-display accessories | [`sceneAccessory(content:)`](https://developer.apple.com/documentation/swiftui/view/sceneaccessory(content:)) (27.0+), [`CameraCaptureAccessory`](https://developer.apple.com/documentation/swiftui/cameracaptureaccessory) (27.1+) | Optional and dynamically available; primary flows must remain complete when outer accessory is unavailable |

## 3. Migration Path

### Step 0: Pick Three High-Risk User Journeys

Baseline (1) list-to-detail navigation, (2) compose/edit with keyboard and save, and (3) your most complex media or custom canvas screen. Track each item as *Screen · Observed issue · File/line · Chosen change · Verification scenario*.

Run Apple's App Resizability skill (`xcrun agent skills export`) or the bundled read-only scanner [audit_swiftui.py](../scripts/audit_swiftui.py):

```bash
python3 scripts/audit_swiftui.py /path/to/MyApp
python3 scripts/audit_swiftui.py /path/to/MyApp --json > duo-swiftui-audit.json
```

Also inspect manually: hardcoded point dimensions, mirrored left/right insets, one-shot startup size caching, custom navigation bars replacing hidden system bars, `.id(...)` keyed by window size, `.task` modifiers attached inside alternating layout branches (re-firing network requests on fold), and mixed `UIHostingController` stacks where both UIKit and SwiftUI add safe-area insets.

### Step 1: Fix Layout Data Sources

Read the view's actual proposal or local geometry—never whole-device screen width. An app that fits two columns full-screen on the inner display may be narrow in Split View. Emit only a `Bool` or a small enum from `onGeometryChange`; do not write raw pixel widths into a shared model that feeds back into the same container. Derive breakpoints from content minimum readable width, spacing, Dynamic Type, and localization rather than copying device widths.

### Step 2: Separate Navigation, Content Layout, and Business State

- **Navigation:** Prefer `NavigationSplitView` for list/detail; keep `selection`/`path` above column branches and verify deep links and back navigation.
- **Content:** Use `ArrangementView` for related content pairs that are not navigation hierarchies. Keep long-form articles, timelines, and feeds as a single continuous scroll flow; only locally adjust cells or CTAs that demonstrably straddle an active fold.
- **State:** Scope selection, drafts, and scroll anchors (by stable business ID, not pixel offset) per scene. Use `FocusState` so text is never lost and focus can recover without forcing the keyboard open on every resize. Keep network writes and media sessions in stable services independent of view recomputation. Do not stuff large binary drafts into `SceneStorage`.
- **Vertical toolbars:** Submit items to system `NavigationStack`, `NavigationSplitView`, or `TabView` toolbars using `Label("Title", systemImage: "...")` so horizontal bars, vertical bars, and overflow menus each render clearly and remain VoiceOver-accessible. Never assume a fixed vertical-bar width (e.g. "always subtract 56pt on the right"). Prioritize critical actions (Save, Close, Back) with group/item visibility priorities before reaching for `.axisBehavior(.verticalPreferred)`. Do not disable vertical bars globally for a single awkward button.

### Step 3: Choose Patterns by Screen Type

| Existing Screen | Preferred Pattern | Key Verification |
| --- | --- | --- |
| Inbox / Settings (list + detail) | `NavigationSplitView` | Same item and unsaved draft survive fold/unfold; compact back navigation works |
| Player + Queue / Video + Transcript | `ArrangementView` with `.split` | Panes do not overlap; secondary content stays reachable via toolbar/sheet when hidden |
| Video / Canvas + Compact Controls | `ArrangementView` with `.overlay` | Stacked when flat, separated when partially folded; background remains interactive |
| Custom Grid / Drawing / Camera UI | System containers first; `reservedRegions` only on verified collision | Usable across active fold, outer camera cutout, RTL, and Accessibility text sizes |
| Article / News Feed | Continuous scroll with readable width | No jarring column jump or lost scroll anchor; primary CTAs clear active folds |

### Strategy Trade-offs

- **Default to Apple's system containers and bars** ([Tech Talk 111463](https://developer.apple.com/videos/play/tech-talks/111463/), [ReservedRegion docs](https://developer.apple.com/documentation/swiftui/reservedregion/)). Still verify scrolling cells and custom views in Device Hub—system containers do not automatically split every custom grid around a fold.
- **Custom grids with asymmetric insets:** even an even column count can straddle a fold when leading/trailing safe areas are asymmetric, and `.scaledToFill()` images can overflow unclipped cells. Verify cell clipping, fold overlap, scroll anchors, and VoiceOver order instead of copying hardcoded coordinates from community prototypes.

## 4. Code Templates

### A. List-to-Detail with State Continuity (iOS 16+)

Keep selection and draft state above `NavigationSplitView` so compact/expanded transitions preserve the active item and unsaved text.

```swift
import SwiftUI

struct DuoInboxExample: View {
    private let ids = ["A-001", "A-002"]
    @State private var selectedID: String?
    @State private var drafts: [String: String] = [:]

    var body: some View {
        NavigationSplitView {
            List(ids, id: \.self, selection: $selectedID) { id in
                NavigationLink(value: id) { Text(id) }
            }
            .navigationTitle("Inbox")
        } detail: {
            if let selectedID {
                TextEditor(text: Binding(
                    get: { drafts[selectedID, default: ""] },
                    set: { drafts[selectedID] = $0 }
                ))
                .accessibilityLabel("Reply draft")
                .accessibilityIdentifier("duo.inbox.draft")
                .padding()
                .navigationTitle(selectedID)
            } else {
                Text("Select an item")
            }
        }
    }
}
```

### B. Adaptive Action Bar Sharing Identity (iOS 16+)

Use `AnyLayout` with a discrete `Bool` from `onGeometryChange` (and `dynamicTypeSize.isAccessibilitySize`) so controls switch between vertical and horizontal stacks without recreating child state.

```swift
import SwiftUI

struct DuoActions: View {
    @Environment(\.dynamicTypeSize) private var textSize
    @State private var compact = true
    let onSave: () -> Void
    let onCancel: () -> Void

    var body: some View {
        let layout = (compact || textSize.isAccessibilitySize)
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 12))
            : AnyLayout(HStackLayout(spacing: 16))

        layout {
            Button("Save Draft", action: onSave)
            Button("Discard", action: onCancel)
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .onGeometryChange(for: Bool.self) { proxy in
            proxy.size.width < 360 // Content-driven threshold, not a device width
        } action: { compact = $0 }
    }
}
```

### C. `ArrangementView` with Compile-Time + Runtime Guards and Fallback (iOS 27.1+)

Keep `NavigationStack` outside `ArrangementView` and always offer a toolbar/sheet entry to the secondary pane when `.axes(.horizontal)` or older runtimes show only the primary pane.

```swift
import SwiftUI

struct DuoNowPlayingExample: View {
    @State private var showQueue = false

    var body: some View {
        NavigationStack {
            Group {
                #if IOS27_1_SDK
                if #available(iOS 27.1, *) {
                    ArrangementView {
                        player
                    } secondary: {
                        queue
                    }
                    .arrangementViewStyle(.split.axes(.horizontal))
                } else {
                    player
                }
                #else
                player
                #endif
            }
            .navigationTitle("Now Playing")
            .toolbar {
                Button { showQueue = true } label: {
                    Label("Queue", systemImage: "list.bullet")
                }
                .accessibilityIdentifier("duo.player.queue")
            }
            .sheet(isPresented: $showQueue) {
                NavigationStack { queue.navigationTitle("Queue") }
            }
        }
    }

    private var player: some View {
        Text("Playback Surface")
            .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var queue: some View {
        List {
            Text("Up Next")
            Text("Play Later")
        }
    }
}
```

For overlay composition, use `.arrangementViewStyle(.overlay)` with primary controls over secondary content and read `@Environment(\.overlayArrangementZIndex)` to adjust control density—never as a device-type check. Hold media playback in a shared service outside both panes.

## 5. Custom Reserved Regions & Optional Capabilities

### Reserved Regions (`GeometryProxy.reservedRegions`)

`reservedRegions(kind:options:layoutDirectionBehavior:)` returns active regions by default. Pass `options: .includeInactive` only when pre-stabilizing a layout (and check `isActive` before treating a region as a hard blocker). `frame` is already in the reading view's local point coordinate space and includes system margins—do not add margins twice. Default `.mirrors` handles RTL automatically; only fixed physical layouts should consider `.fixed`.

When building a production custom layout around reserved regions:
1. Intersect each region `frame` with the local container bounds and ignore empty intersections.
2. For active `.division`, inspect the intersection's orientation (tall vs. wide) and compute available space on both sides from the clamped intersection rather than assuming the screen midpoint. If one side is too narrow, collapse to a single area while keeping all actions reachable.
3. For active `.occlusion`, shift high-priority controls locally on the same side first, or reflow the group together to avoid jarring jumps.
4. Unit-test pure geometry helpers across zero-width, out-of-bounds, horizontal/vertical division, stacked occlusions, RTL, and Accessibility Dynamic Type inputs.

### Optional Hinge & Multi-Scene Capabilities

- **`onHingeChange(isEnabled:_:)`**: suitable for angle-driven visual or interactive effects; reset when `context.hinge` is `nil`. Never use hinge angle for column counts or safe-area math.
- **Multi-window & scene accessories**: even single-window apps must resize cleanly in inner-display Split View. Multi-window apps must separate per-scene state from shared domain data and handle window-creation unavailability on the outer display. Treat `sceneAccessory(content:)` / `CameraCaptureAccessory` as optional, hardware-verified capabilities.

## 6. Validation & Rollout

Follow the build baseline, D01–D10 acceptance matrix, release gates, and verification record template in [acceptance-matrix.md](acceptance-matrix.md).

Official references: [ArrangementView](https://developer.apple.com/documentation/swiftui/arrangementview) · [ReservedRegion](https://developer.apple.com/documentation/swiftui/reservedregion/) · [Adaptive layouts (Tech Talk 111463)](https://developer.apple.com/videos/play/tech-talks/111463/) · [Displays and scenes (Tech Talk 111464)](https://developer.apple.com/videos/play/tech-talks/111464/)
