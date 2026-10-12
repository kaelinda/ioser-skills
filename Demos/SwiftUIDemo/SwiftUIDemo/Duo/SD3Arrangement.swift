import SwiftUI

/// S-D3. `ArrangementView` and `arrangementViewStyle` are iOS 27.1 beta.
struct SD3Arrangement: View {
    var body: some View {
        DemoPage(
            title: "S-D3 Arrangement",
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 4",
            summary: "ArrangementView is the SwiftUI counterpart of UIArrangementViewController. .split and .overlay are ArrangementViewStyle values, and axes(_:) limits them."
        ) {
            // Explicit SDK opt-in; see DuoCompilerGuardNote.
            #if IOSER_DUO_SDK_27_1
            if #available(iOS 27.1, *) {
                ArrangementSamples()
            } else {
                RequiresXcode271View(page: "S-D3 Arrangement", reason: .runtime)
            }
            #else
            RequiresXcode271View(page: "S-D3 Arrangement", reason: .sdk)
            #endif
        }
    }
}

#if IOSER_DUO_SDK_27_1
@available(iOS 27.1, *)
private struct ArrangementSamples: View {
    @State private var overlay = false

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(DuoCompilerGuardNote.text)
                .font(.footnote)
                .foregroundStyle(.secondary)
            arranged
                .frame(height: 240)
            Button(overlay ? "Use split" : "Use overlay") {
                overlay.toggle()
            }
        }
    }

    @ViewBuilder
    private var arranged: some View {
        if overlay {
            ArrangementView(primary: {
                label("Primary", .indigo)
            }, secondary: {
                label("Secondary", .orange)
            })
            .arrangementViewStyle(OverlayArrangementViewStyle().axes(.horizontal))
        } else {
            ArrangementView(primary: {
                label("Primary", .indigo)
            }, secondary: {
                label("Secondary", .orange)
            })
            .arrangementViewStyle(SplitArrangementViewStyle().axes([.horizontal, .vertical]))
        }
    }

    private func label(_ title: String, _ color: Color) -> some View {
        Text(title)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(color.opacity(0.8))
    }
}
#endif
