import SwiftUI

/// S-G3. `GlassEffectContainer.init(spacing:content:)` and `glassEffectID(_:in:)` are iOS 26.
struct SG3Container: View {
    var body: some View {
        DemoPage(
            title: "S-G3 Container",
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 4",
            summary: "GlassEffectContainer is the SwiftUI counterpart of UIGlassContainerEffect. glassEffectID associates an identity so effects can morph."
        ) {
            if #available(iOS 26.0, *) {
                Cluster()
            } else {
                Text("GlassEffectContainer needs iOS 26.")
            }
        }
    }
}

@available(iOS 26.0, *)
private struct Cluster: View {
    @Namespace private var glassNamespace
    @State private var merged = false

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            GlassEffectContainer(spacing: 12) {
                HStack {
                    chip("One", id: "one")
                    if !merged {
                        chip("Two", id: "two")
                    }
                }
            }
            Button(merged ? "Separate" : "Use one identity") {
                merged.toggle()
            }
            Text("spacing is an optional CGFloat on the container initializer. The page does not define a numeric merge threshold beyond that.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
    }

    private func chip(_ title: String, id: String) -> some View {
        Text(title)
            .padding(.horizontal, 16)
            .padding(.vertical, 10)
            .glassEffect(.regular, in: Capsule())
            .glassEffectID(merged ? "one" : id, in: glassNamespace)
    }
}
