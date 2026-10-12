import SwiftUI

/// S-D4. Uses Apple's View.onHingeChange(isEnabled:_:) in the iOS 27.1 SDK.
struct SD4Hinge: View {
    var body: some View {
        DemoPage(
            title: "S-D4 Hinge",
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 8",
            summary: "SwiftUI uses onHingeChange and DeviceHinge.angle (an Angle). UIKit reads UIHinge.angle in radians. There is no hingeAngle property. Neither angle chooses the number of columns."
        ) {
            #if IOS27_1_SDK
            if #available(iOS 27.1, *) {
                SwiftUIHingeReadout()
            } else {
                RequiresXcode271View(page: "S-D4 Hinge", reason: .runtime)
            }
            #else
            RequiresXcode271View(page: "S-D4 Hinge", reason: .sdk)
            #endif
        }
    }
}

#if IOS27_1_SDK
@available(iOS 27.1, *)
private struct SwiftUIHingeReadout: View {
    // DeviceHinge.angle is SwiftUI.Angle. DeviceHingeContext.hinge is DeviceHinge?.
    // UIKit UIHinge.angle is a CGFloat in radians.
    @State private var hinge: DeviceHinge?

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if let hinge {
                Text("Angle: \(hinge.angle.degrees, specifier: "%.1f")°")
                Text("Status: \(String(describing: hinge.status))")
            } else {
                ContentUnavailableView("Hinge unavailable", systemImage: "rectangle.split.2x1")
            }
            Text("Hinge data is for physical interaction. Layout still uses geometry, size classes and reserved regions.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .onHingeChange { _, newContext in
            hinge = newContext.hinge
        }
    }
}
#endif
