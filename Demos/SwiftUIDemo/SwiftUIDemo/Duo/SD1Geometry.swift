import SwiftUI

/// S-D1. `onGeometryChange(for:of:action:)` is iOS 16. `containerRelativeFrame(_:alignment:)` is iOS 17. Size class is older. Deployment is iOS 18, so none of these need a runtime gate.
struct SD1Geometry: View {
    @Environment(\.horizontalSizeClass) private var horizontal
    @Environment(\.verticalSizeClass) private var vertical
    @State private var size = CGSize.zero

    var body: some View {
        DemoPage(
            title: "S-D1 Geometry",
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 1",
            summary: "Measure the container you have. onGeometryChange is iOS 16, containerRelativeFrame is iOS 17, and horizontalSizeClass does not require iOS 27."
        ) {
            VStack(alignment: .leading, spacing: 12) {
                Text("horizontalSizeClass: \(name(horizontal))")
                Text("verticalSizeClass: \(name(vertical))")
                Text("onGeometryChange size: \(Int(size.width))×\(Int(size.height))")
                Color.indigo
                    .frame(height: 28)
                    .containerRelativeFrame(.horizontal)
                    .frame(height: 28)
            }
            .onGeometryChange(for: CGSize.self, of: { $0.size }, action: { size = $0 })
        }
    }

    private func name(_ sizeClass: UserInterfaceSizeClass?) -> String {
        if sizeClass == .compact { return "compact" }
        if sizeClass == .regular { return "regular" }
        return "unspecified"
    }
}
