import SwiftUI

/// S-G2. `PrimitiveButtonStyle.glass` and `.glassProminent` are iOS 26. `buttonBorderShape` is iOS 15.
struct SG2Buttons: View {
    var body: some View {
        DemoPage(
            title: "S-G2 Buttons",
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 6",
            summary: "The UIKit counterparts are UIButton.Configuration.glass() and prominentGlass(). Here the SwiftUI styles are PrimitiveButtonStyle.glass and .glassProminent."
        ) {
            if #available(iOS 26.0, *) {
                GlassButtons()
            } else {
                Button("Bordered fallback") {}
                    .buttonStyle(.borderedProminent)
                    .buttonBorderShape(.capsule)
            }
        }
    }
}

@available(iOS 26.0, *)
private struct GlassButtons: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Button("Glass") {}
                .buttonStyle(.glass)
            Button("Prominent") {}
                .buttonStyle(.glassProminent)
            Button("Tinted glass") {}
                .buttonStyle(.glass(.regular.tint(.blue).interactive()))
                .buttonBorderShape(.roundedRectangle(radius: 16))
            Text("The retrieved buttonStyle(_:) page constrains the argument to ButtonStyle, while GlassButtonStyle conforms to PrimitiveButtonStyle. A second overload is what makes .buttonStyle(.glass) type-check. If this target’s SDK only has the ButtonStyle overload, that is a doc/SDK mismatch to fix locally.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
    }
}
