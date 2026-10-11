import SwiftUI

/// S-G5. `backgroundExtensionEffect()` is iOS 26.
struct SG5BackgroundExtension: View {
    var body: some View {
        DemoPage(
            title: "S-G5 Background extension",
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 11",
            summary: "backgroundExtensionEffect() is the SwiftUI counterpart of UIBackgroundExtensionView."
        ) {
            if #available(iOS 26.0, *) {
                ExtensionSample()
            } else {
                Text("backgroundExtensionEffect() needs iOS 26.")
            }
        }
    }
}

@available(iOS 26.0, *)
private struct ExtensionSample: View {
    var body: some View {
        ZStack(alignment: .leading) {
            LinearGradient(colors: [.teal, .blue], startPoint: .top, endPoint: .bottom)
                .frame(height: 180)
                .backgroundExtensionEffect()
            Text("Artwork")
                .padding(.leading, 72)
            Rectangle()
                .fill(.gray.opacity(0.45))
                .frame(width: 56)
                .frame(maxHeight: .infinity)
        }
        .frame(height: 180)
        .clipped()
    }
}
