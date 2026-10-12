import UIKit

enum D5OverlayArrangementPage {
    static func make() -> UIViewController {
        // SDK opt-in requires Xcode 27.1. See DuoCompilerGuard.
        #if IOSER_DUO_SDK_27_1
        if #available(iOS 27.1, *) {
            return OverlayArrangementController()
        } else {
            return RequiresXcode271Controller(page: "D5 Overlay arrangement", reason: .runtime)
        }
        #else
        return RequiresXcode271Controller(page: "D5 Overlay arrangement", reason: .sdk)
        #endif
    }
}

#if IOSER_DUO_SDK_27_1
@available(iOS 27.1, *)
final class OverlayArrangementController: StackPageController {
    init() { super.init(pageTitle: "D5 Overlay arrangement") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 4",
            summary: "UIOverlayArrangement layers primary over secondary and can move side by side when a foldable device folds. axes(_:) limits that."
        )
        body("UIOverlayArrangementViewProperties.edge is documented on the Objective-C class as NSDirectionalRectEdge. The Swift ViewProperties typealias was not confirmed, so this page does not set it.")
        body(DuoCompilerGuard.note)

        let host = UIArrangementViewController()
        host.setViewController(labeled(.systemBlue, "Primary"), for: .primary)
        host.setViewController(labeled(.systemGreen, "Secondary"), for: .secondary)
        host.updateArrangement(UIOverlayArrangement().axes([.horizontal, .vertical]), animated: false)
        addChild(host)
        host.view.translatesAutoresizingMaskIntoConstraints = false
        host.view.heightAnchor.constraint(equalTo: host.view.widthAnchor, multiplier: 0.6).isActive = true
        host.view.heightAnchor.constraint(greaterThanOrEqualToConstant: 220).isActive = true
        stack.addArrangedSubview(host.view)
        host.didMove(toParent: self)
    }

    private func labeled(_ color: UIColor, _ title: String) -> UIViewController {
        let controller = UIViewController()
        controller.view.backgroundColor = color
        let label = UILabel()
        label.text = title
        label.translatesAutoresizingMaskIntoConstraints = false
        controller.view.addSubview(label)
        NSLayoutConstraint.activate([
            label.centerXAnchor.constraint(equalTo: controller.view.centerXAnchor),
            label.centerYAnchor.constraint(equalTo: controller.view.centerYAnchor)
        ])
        return controller
    }
}
#endif
