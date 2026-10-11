import SwiftUI

/// S-D4. `onHingeChange` was not in the SwiftUI documentation retrieved on 11 October 2026.
/// The page is marked unverified and does not call an invented modifier.
struct SD4Hinge: View {
    var body: some View {
        DemoPage(
            title: "S-D4 Hinge",
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 8",
            summary: "UIKit’s documented observer is UIHingeInteraction. This SwiftUI page does not call onHingeChange because that modifier was not found."
        ) {
            VStack(alignment: .leading, spacing: 12) {
                Text("Unverified API")
                    .font(.headline)
                Text("Tried SwiftUI paths for onHingeChange and the SwiftUI symbol index. None listed the modifier, so this demo does not invent a signature. The UIKit demo D8 hosts a SwiftUI view with UIHostingController and uses UIHingeInteraction when the iOS 27.1 SDK is compiled in.")
                Text("Layout should keep using size class and reserved regions. A hinge angle, once an API is confirmed, is for physical interaction only.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
    }
}
