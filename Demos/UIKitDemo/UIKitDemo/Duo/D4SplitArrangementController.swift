import UIKit

enum D4SplitArrangementPage {
    static func make() -> UIViewController {
        // SDK opt-in requires Xcode 27.1. See DuoCompilerGuard.
        #if IOSER_DUO_SDK_27_1
        if #available(iOS 27.1, *) {
            return SplitArrangementController()
        } else {
            return RequiresXcode271Controller(page: "D4 Split arrangement", reason: .runtime)
        }
        #else
        return RequiresXcode271Controller(page: "D4 Split arrangement", reason: .sdk)
        #endif
    }
}

#if IOSER_DUO_SDK_27_1
@available(iOS 27.1, *)
final class SplitArrangementController: StackPageController {
    private let host = UIArrangementViewController()
    private let readout = UILabel()

    init() { super.init(pageTitle: "D4 Split arrangement") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 4",
            summary: "UIArrangementViewController with UISplitArrangement. axes(_:) limits the split. state(for:) reports the result."
        )
        body("The Swift ViewProperties concrete type was not named on the protocol page, so this demo builds a DimensionRange and does not pass it to setViewProperties. That assignment stays unverified.")
        body(DuoCompilerGuard.note)

        var range = UISplitArrangement.DimensionRange()
        range.minimum = .absolute(200)
        range.preferred = .fractional(0.4)
        range.maximum = .fractional(0.6)
        body("Range is a documented API, but view-properties bridging remains to be checked in the 27.1 SDK. Preferred fraction: \(describe(range.preferred)). Host height adjusts with width.")

        let primary = coloredController(.systemIndigo, title: "Primary")
        let secondary = coloredController(.systemOrange, title: "Secondary")
        host.setViewController(primary, for: .primary)
        host.setViewController(secondary, for: .secondary)
        host.updateArrangement(UISplitArrangement().axes(.horizontal), animated: false)
        addChild(host)
        host.view.translatesAutoresizingMaskIntoConstraints = false
        host.view.heightAnchor.constraint(equalTo: host.view.widthAnchor, multiplier: 0.6).isActive = true
        host.view.heightAnchor.constraint(greaterThanOrEqualToConstant: 220).isActive = true
        stack.addArrangedSubview(host.view)
        host.didMove(toParent: self)

        readout.numberOfLines = 0
        readout.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(readout)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        let state = host.state(for: .primary)
        readout.text = "Primary hidden=\(state?.isHidden == true) zIndex=\(state?.zIndex ?? -1)"
    }

    private func coloredController(_ color: UIColor, title: String) -> UIViewController {
        let controller = UIViewController()
        controller.view.backgroundColor = color
        controller.title = title
        return controller
    }

    private func describe(_ dimension: UISplitArrangement.Dimension) -> String {
        "\(dimension)"
    }
}
#endif
