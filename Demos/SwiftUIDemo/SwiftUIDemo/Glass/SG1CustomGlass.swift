import SwiftUI

/// S-G1. `glassEffect(_:in:)` is iOS 26. `interactive` and `tint` are methods on `Glass`, not on `View`.
struct SG1CustomGlass: View {
    var body: some View {
        DemoPage(
            title: "S-G1 Custom glass",
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 2 (UIKit counterpart of a custom glass surface)",
            summary: "glassEffect(_:in:) applies Liquid Glass. Glass.regular, Glass.clear, tint(_:), and interactive(_:) are the documented configuration points."
        ) {
            if #available(iOS 26.0, *) {
                GlassSamples()
            } else {
                Text("glassEffect needs iOS 26. This OS gets a plain material instead.")
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(.regularMaterial)
            }
        }
    }
}

@available(iOS 26.0, *)
private struct GlassSamples: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Regular")
                .padding()
                .glassEffect(.regular, in: Capsule())
            Text("Clear, tinted, interactive")
                .padding()
                .glassEffect(.clear.tint(.orange).interactive(), in: RoundedRectangle(cornerRadius: 20))
        }
    }
}
