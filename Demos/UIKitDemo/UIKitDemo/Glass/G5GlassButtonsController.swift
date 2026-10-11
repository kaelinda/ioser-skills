import UIKit

/// G5. All four glass configuration factories are on the UIButton.Configuration pages (iOS 26).
final class G5GlassButtonsController: StackPageController {
    init() { super.init(pageTitle: "G5 Glass buttons") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 6",
            summary: "glass(), prominentGlass(), clearGlass(), and prominentClearGlass() assign to UIButton.configuration."
        )
        if #available(iOS 26.0, *) {
            body("Checked on the iOS 26 symbol pages: these four static methods exist. They are not marked unverified.")
            add(make("Glass", .glass()))
            add(make("Prominent", .prominentGlass()))
            add(make("Clear", .clearGlass()))
            add(make("Prominent clear", .prominentClearGlass()))
        } else {
            body("Glass configurations need iOS 26. This build shows borderedProminent() instead.")
            var config = UIButton.Configuration.borderedProminent()
            config.title = "Prominent fallback"
            add(UIButton(configuration: config))
        }
    }

    @available(iOS 26.0, *)
    private func make(_ title: String, _ configuration: UIButton.Configuration) -> UIButton {
        var configuration = configuration
        configuration.title = title
        return UIButton(configuration: configuration)
    }

    private func add(_ button: UIButton) {
        button.contentHorizontalAlignment = .leading
        stack.addArrangedSubview(button)
    }
}
