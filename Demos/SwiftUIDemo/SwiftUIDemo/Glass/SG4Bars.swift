import SwiftUI

/// S-G4. `safeAreaBar` retrieved here takes `HorizontalEdge`. `sharedBackgroundVisibility` is on `ToolbarContent` and takes `Visibility`.
struct SG4Bars: View {
    var body: some View {
        DemoPage(
            title: "S-G4 Bars",
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rules 7 and 8",
            summary: "sharedBackgroundVisibility(.hidden) is the SwiftUI counterpart of hidesSharedBackground. The safeAreaBar overload on the retrieved page takes a horizontal edge, not a bottom edge."
        ) {
            if #available(iOS 26.0, *) {
                BarSample()
            } else {
                Text("safeAreaBar and sharedBackgroundVisibility need iOS 26.")
            }
        }
    }
}

@available(iOS 26.0, *)
private struct BarSample: View {
    var body: some View {
        VStack(alignment: .leading) {
            Text("Filter leaves the shared toolbar background. The side bar uses safeAreaBar(edge: .leading).")
                .font(.footnote)
            Color.clear
                .frame(height: 160)
                .safeAreaBar(edge: .leading) {
                    Text("Side")
                        .padding()
                }
        }
        .toolbar {
            ToolbarItem(placement: .confirmationAction) {
                Button("Save") {}
            }
            ToolbarItem(placement: .primaryAction) {
                Button("Filter") {}
            }
            .sharedBackgroundVisibility(.hidden)
        }
    }
}
