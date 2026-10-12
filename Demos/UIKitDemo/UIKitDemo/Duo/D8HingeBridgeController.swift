import SwiftUI
import UIKit

/// D8. Explanation plus a UIHostingController bridge.
/// SwiftUI View.onHingeChange is documented for iOS 27.1. UIKit uses UIHingeInteraction.
final class D8HingeBridgeController: StackPageController {
    private let hingeStatus = UILabel()

    init() { super.init(pageTitle: "D8 Hinge") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 8",
            summary: "There is no UIKit method named onHingeChange. The documented observer is UIHingeInteraction. Layout still uses size and reserved regions, not the hinge angle."
        )
        heading("Official SwiftUI and UIKit hinge observers")
        body("Apple documents View.onHingeChange(isEnabled:_:) in SwiftUI and UIHingeInteraction in UIKit. This hosted SwiftUI explanation uses no new SDK symbol; the real SwiftUI observer is demonstrated in S-D4.")

        let host = UIHostingController(rootView: HingeBridgeExplanation())
        addChild(host)
        host.view.translatesAutoresizingMaskIntoConstraints = false
        host.view.heightAnchor.constraint(greaterThanOrEqualToConstant: 120).isActive = true
        stack.addArrangedSubview(host.view)
        host.didMove(toParent: self)

        heading("Verified UIKit observer")
        hingeStatus.numberOfLines = 0
        stack.addArrangedSubview(hingeStatus)
        installHingeObserver()
    }

    private func installHingeObserver() {
        // Explicit SDK opt-in; see DuoCompilerGuard.
        #if IOSER_DUO_SDK_27_1
        if #available(iOS 27.1, *) {
            hingeStatus.text = "Waiting for UIHingeInteraction."
            let interaction = UIHingeInteraction { [weak self] _, update in
                guard let hinge = update.hinge else {
                    self?.hingeStatus.text = "Hinge update is nil."
                    return
                }
                self?.hingeStatus.text = "status \(self?.statusName(hinge.status) ?? "")\nangle (radians) \(hinge.angle)"
            }
            view.addInteraction(interaction)
        } else {
            hingeStatus.text = "Requires iOS 27.1 runtime"
        }
        #else
        hingeStatus.text = "Requires Xcode 27.1\n\(DuoCompilerGuard.note)"
        #endif
    }

    #if IOSER_DUO_SDK_27_1
    @available(iOS 27.1, *)
    private func statusName(_ status: UIHinge.Status) -> String {
        switch status {
        case .closed: return "closed"
        case .partiallyOpen: return "partiallyOpen"
        case .fullyOpen: return "fullyOpen"
        case .unknown: return "unknown"
        default: return "other"
        }
    }
    #endif
}

private struct HingeBridgeExplanation: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("UIHostingController")
                .font(.headline)
            Text("The SwiftUI onHingeChange modifier is official in iOS 27.1. S-D4 demonstrates the real modifier; this UIKit page observes UIHingeInteraction.")
                .font(.body)
            Text("Framework-specific observers")
                .font(.caption)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding()
        .background(Color.secondary.opacity(0.12))
    }
}
