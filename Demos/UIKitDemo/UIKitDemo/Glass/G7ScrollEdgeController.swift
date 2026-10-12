import UIKit

/// G7. Scroll-edge effect plus a container interaction for controls that overlay the edge.
final class G7ScrollEdgeController: StackPageController {
    init() { super.init(pageTitle: "G7 Scroll edge") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-liquid-glass/SKILL.md",
            rule: "Rule 8",
            summary: "Use UIScrollEdgeEffect and UIScrollEdgeElementContainerInteraction instead of a custom scrim over the scroll view."
        )

        let stage = UIView()
        stage.translatesAutoresizingMaskIntoConstraints = false
        stage.heightAnchor.constraint(equalToConstant: 320).isActive = true
        stack.addArrangedSubview(stage)

        let scroller = UIScrollView()
        scroller.translatesAutoresizingMaskIntoConstraints = false
        scroller.backgroundColor = .secondarySystemBackground
        let text = UILabel()
        text.numberOfLines = 0
        text.text = (1...24).map { "Row \($0)" }.joined(separator: "\n")
        text.translatesAutoresizingMaskIntoConstraints = false
        scroller.addSubview(text)

        let bar: UIView
        if #available(iOS 26.0, *) {
            scroller.topEdgeEffect.style = .soft
            let glassBar = UIVisualEffectView(effect: UIGlassEffect(style: .regular))
            let interaction = UIScrollEdgeElementContainerInteraction()
            interaction.scrollView = scroller
            interaction.edge = .bottom
            glassBar.addInteraction(interaction)
            let title = UILabel()
            title.text = "Edge controls"
            title.translatesAutoresizingMaskIntoConstraints = false
            glassBar.contentView.addSubview(title)
            NSLayoutConstraint.activate([
                title.centerXAnchor.constraint(equalTo: glassBar.contentView.centerXAnchor),
                title.centerYAnchor.constraint(equalTo: glassBar.contentView.centerYAnchor)
            ])
            bar = glassBar
        } else {
            let plain = UIView()
            plain.backgroundColor = .systemFill
            bar = plain
        }
        bar.translatesAutoresizingMaskIntoConstraints = false
        stage.addSubview(scroller)
        stage.addSubview(bar)

        let content = scroller.contentLayoutGuide
        let frame = scroller.frameLayoutGuide
        NSLayoutConstraint.activate([
            scroller.leadingAnchor.constraint(equalTo: stage.leadingAnchor),
            scroller.trailingAnchor.constraint(equalTo: stage.trailingAnchor),
            scroller.topAnchor.constraint(equalTo: stage.topAnchor),
            scroller.bottomAnchor.constraint(equalTo: stage.bottomAnchor),
            text.topAnchor.constraint(equalTo: content.topAnchor, constant: 12),
            text.leadingAnchor.constraint(equalTo: content.leadingAnchor, constant: 12),
            text.trailingAnchor.constraint(equalTo: content.trailingAnchor, constant: -12),
            text.bottomAnchor.constraint(equalTo: content.bottomAnchor, constant: -64),
            text.widthAnchor.constraint(equalTo: frame.widthAnchor, constant: -24),
            bar.leadingAnchor.constraint(equalTo: stage.leadingAnchor, constant: 12),
            bar.trailingAnchor.constraint(equalTo: stage.trailingAnchor, constant: -12),
            bar.bottomAnchor.constraint(equalTo: stage.bottomAnchor, constant: -8),
            bar.heightAnchor.constraint(equalToConstant: 44)
        ])
    }
}
