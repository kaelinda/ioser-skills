# Demo validation plan

CI checks exact Skill/mirror equality, metadata, SDK guards and compilation settings. The macOS job builds both Demo apps without Duo-only symbols, smoke-launches them on an available iPhone simulator, and compiles Duo-only paths **only if the runner has an iOS 27.1 SDK**. A skipped 27.1 path is not a pass for those symbols.

## State continuity: R1 and S-R1 (iOS 18 or later)

The new pages are in the normal `Debug` build. Run the following steps separately in **UIKitDemo → App Resizability → R1 Keep your place** and **SwiftUIDemo → App Resizability → S-R1 Keep your place**. All boxes below are pending manual checks; adding this plan or passing CI does not mark them complete. The Linux authoring environment cannot run Xcode builds or these UI interactions.

- [ ] Start at **Full width**, tap **Jump to item 30**, then select **Item 32**. Enter `draft-32` in the draft field and dismiss the keyboard with Return/Done. Verify `Selected item 32`, the checkmark, and `Draft: 8 characters`.
- [ ] Select **Item 31**, enter `draft-31`, then select **Item 32** again. Verify its text is still `draft-32`; drafts belong to item IDs rather than the current visual row.
- [ ] Manually scroll the item list to a middle position (for example, item 25). Stop scrolling and record the **Top item** indicator and a screenshot. Keep Item 32 selected even if its row scrolls out of view.
- [ ] Alternate **Narrow → Full width** five times. Verify the displayed container width actually changes, Item 32 remains selected, its draft is unchanged, and the recorded top item stays visible. Pixel offsets need not match when row height changes; a list at either end may clamp to its valid range. This middle-list test must not jump back to Item 1 or jump to the selected row.
- [ ] In a window with at least 600 points of content width, verify **Full width** says **Side by side** and **Narrow** says **Stacked**. Repeat the selection/draft/position checks across this axis change. On a small phone both widths may remain **Stacked**; that verifies width changes but not the axis-change case.
- [ ] At **Full width**, resize the actual app window (iPad multitasking or a resizable simulator), and rotate where supported. Verify the same state while the container passes through the 600-point content breakpoint. Use the actual container width, not a device model, to decide whether the two-pane case was exercised.
- [ ] Repeat while the draft field is being edited, with the software keyboard shown. The editing field must stay reachable, text must remain unchanged, and no duplicate editor or reset draft may appear. If the page is taller than the viewport, scroll the surrounding page to reach its controls.
- [ ] Repeat with a larger Dynamic Type size and VoiceOver. Confirm the selected row is identifiable, the draft field has a label, and both preview controls remain reachable. Recheck list position after the row heights change.
- [ ] Record Xcode version, build SDK, simulator/device and runtime, observed container widths, text size, before/after screenshots, and any failure. Build success and a screenshot without performing a transition are not proof of state preservation.

**Scope:** these controls simulate container width changes only. They do not replace Device Hub/real-device fold, safe-area, reserved-region, or vertical-bar tests. Leaving this page or relaunching the app creates a new demo session; persistence across process termination or scene reconstruction is outside this example. There is currently no XCUITest target: CI compiles the new pages and smoke-launches the apps, but does not navigate to them or assert their selection, drafts, or scroll position.

## Manual testing with Xcode 27.1 + Device Hub

- [ ] Build both projects as `Debug` and as `Debug-27.1` (target xcconfig appends `IOS27_1_SDK` onto `DEBUG`); verify runtime and SDK-required placeholders give distinct messages.
- [ ] Use the iPhone Duo Simulator and Device Hub to test closed/outer screen, open/inner screen, partial fold, continuous resizing and orientation changes.
- [ ] Verify UIKit D3 and SwiftUI S-D2 read division/occlusion regions; no tappable content is covered by an active region.
- [ ] Verify UIKit D4/D5 and SwiftUI S-D3 split/overlay rearrange with available size.
- [ ] Verify UIKit D6 and SwiftUI S-D5 vertical-bar edge and compression/axis behaviors.
- [ ] Verify UIKit D8 and SwiftUI S-D4 report hinge availability and state without using hinge angle to select columns.
- [ ] Exercise Liquid Glass demos on iOS 26+, including Reduce Transparency, Reduce Motion, Increase Contrast, VoiceOver and Dynamic Type.
- [ ] Test both demos on pre-27.1 iOS runtimes to confirm older-OS fallbacks.
- [ ] Separately test a real UIKit camera capture accessory with an active capture session. D7 only demonstrates AVCaptureDevice.RotationCoordinator and explains UISceneAccessory; it does not register a working camera accessory.

CI does not currently automate physical fold/hinge transitions or camera accessory lifecycle. Native build and Device Hub testing require a macOS environment with appropriate Xcode and Simulator runtimes.
