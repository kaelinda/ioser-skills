import UIKit

/// G8. `UIBackgroundExtensionView` keeps `contentView` in the safe area and fills the rest from the content edges.
final class G8BackgroundExtensionController: StackPageController {
    init() { super.init(pageTitle: "G8 Background extension") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 11",
            summary: "Put artwork in UIBackgroundExtensionView.contentView when it should run under a sidebar or inspector."
        )
        body("automaticallyPlacesContentView stays at its default, so the extension view places the content. The gray strip is only a stand-in for a sidebar sitting on top.")

        let stage = UIView()
        stage.translatesAutoresizingMaskIntoConstraints = false
        stage.heightAnchor.constraint(equalToConstant: 180).isActive = true
        stack.addArrangedSubview(stage)

        if #available(iOS 26.0, *) {
            let extensionView = UIBackgroundExtensionView()
            extensionView.translatesAutoresizingMaskIntoConstraints = false
            let artwork = UILabel()
            artwork.text = "Artwork"
            artwork.textAlignment = .center
            artwork.backgroundColor = .systemTeal
            extensionView.contentView = artwork
            stage.addSubview(extensionView)
            NSLayoutConstraint.activate([
                extensionView.leadingAnchor.constraint(equalTo: stage.leadingAnchor),
                extensionView.trailingAnchor.constraint(equalTo: stage.trailingAnchor),
                extensionView.topAnchor.constraint(equalTo: stage.topAnchor),
                extensionView.bottomAnchor.constraint(equalTo: stage.bottomAnchor)
            ])
        } else {
            body("UIBackgroundExtensionView needs iOS 26.")
        }

        let sidebar = UIView()
        sidebar.backgroundColor = UIColor.systemGray.withAlphaComponent(0.45)
        sidebar.translatesAutoresizingMaskIntoConstraints = false
        stage.addSubview(sidebar)
        NSLayoutConstraint.activate([
            sidebar.leadingAnchor.constraint(equalTo: stage.leadingAnchor),
            sidebar.topAnchor.constraint(equalTo: stage.topAnchor),
            sidebar.bottomAnchor.constraint(equalTo: stage.bottomAnchor),
            sidebar.widthAnchor.constraint(equalToConstant: 56)
        ])
    }
}
