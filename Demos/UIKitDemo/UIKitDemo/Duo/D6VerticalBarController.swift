import UIKit

enum D6VerticalBarPage {
    static func make() -> UIViewController {
        // SDK opt-in requires Xcode 27.1. See DuoCompilerGuard.
        #if IOS27_1_SDK
        if #available(iOS 27.1, *) {
            return VerticalBarMenuController()
        } else {
            return RequiresXcode271Controller(page: "D6 Vertical bar", reason: .runtime)
        }
        #else
        return RequiresXcode271Controller(page: "D6 Vertical bar", reason: .sdk)
        #endif
    }
}

#if IOS27_1_SDK
@available(iOS 27.1, *)
final class VerticalBarMenuController: StackPageController {
    init() { super.init(pageTitle: "D6 Vertical bar") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rules 5, 6, and 7",
            summary: "Leave preferredVerticalBarBehavior on .automatic unless the whole screen should stay on horizontal bars. Read verticalBarEdge from traits. Set UIBarButtonItem.axisBehavior per item."
        )
        body("UINavigationController forwards childForPreferredVerticalBarBehavior to the top child, so these screens do not override that property. Use UINavigationItem.verticalBarCompressionBehavior to choose nav/tab compression priority. For custom bars, UIView.LayoutRegion.bar(onEdge:extent:) with view.layoutGuide(for:) is the documented alternative to an invented view-controller method.")
        body(DuoCompilerGuard.note)

        addLink("Automatic bar") { VerticalBarScreenController(behavior: .automatic) }
        addLink("Playback chrome (disabled)") { VerticalBarScreenController(behavior: .disabled) }
    }

    private func addLink(_ title: String, make: @escaping () -> UIViewController) {
        let button = UIButton(type: .system)
        button.setTitle(title, for: .normal)
        button.addAction(UIAction { [weak self] _ in
            self?.navigationController?.pushViewController(make(), animated: true)
        }, for: .touchUpInside)
        stack.addArrangedSubview(button)
    }
}

@available(iOS 27.1, *)
final class VerticalBarScreenController: StackPageController {
    private let behavior: UIVerticalBarBehavior
    private let edgeLabel = UILabel()

    init(behavior: UIVerticalBarBehavior) {
        self.behavior = behavior
        super.init(pageTitle: behavior == .disabled ? "Playback chrome" : "Automatic bar")
    }

    override var preferredVerticalBarBehavior: UIVerticalBarBehavior { behavior }

    override func viewDidLoad() {
        super.viewDidLoad()
        body(behavior == .disabled
            ? "disabled is a stable choice for this playback-style screen. It is not toggled from view state."
            : "automatic is the default. The system chooses whether a vertical bar is used.")
        edgeLabel.numberOfLines = 0
        stack.addArrangedSubview(edgeLabel)

        let automatic = UIBarButtonItem(title: "Auto", image: nil, primaryAction: nil, menu: nil)
        let horizontal = UIBarButtonItem(title: "Horizontal", image: nil, primaryAction: nil, menu: nil)
        let vertical = UIBarButtonItem(title: "Vertical", image: nil, primaryAction: nil, menu: nil)
        horizontal.axisBehavior = .horizontalOnly
        vertical.axisBehavior = .verticalPreferred
        navigationItem.rightBarButtonItems = [automatic, horizontal, vertical]
        // UIVerticalBarCompressionBehavior.prefersBarItems is a documented case (iOS 27.1 beta).
        navigationItem.verticalBarCompressionBehavior = .prefersBarItems

        registerForTraitChanges(UITraitCollection.systemTraitsAffectingVerticalBarEdge) {
            (self: Self, _: UITraitCollection) in
            self.refreshEdge()
        }
        refreshEdge()

        let notify = UIButton(type: .system)
        notify.setTitle("setNeedsUpdateOfVerticalBarConfiguration()", for: .normal)
        notify.addAction(UIAction { [weak self] _ in
            self?.setNeedsUpdateOfVerticalBarConfiguration()
        }, for: .touchUpInside)
        stack.addArrangedSubview(notify)
    }

    private func refreshEdge() {
        switch traitCollection.verticalBarEdge {
        case .leading: edgeLabel.text = "verticalBarEdge: leading"
        case .trailing: edgeLabel.text = "verticalBarEdge: trailing"
        case .unspecified: edgeLabel.text = "verticalBarEdge: unspecified"
        default: edgeLabel.text = "verticalBarEdge: other"
        }
    }
}
#endif
