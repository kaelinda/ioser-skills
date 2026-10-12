import UIKit

enum D3ReservedRegionsPage {
    static func make() -> UIViewController {
        #if IOS27_1_SDK
        if #available(iOS 27.1, *) { return ReservedRegionsController() }
        return RequiresXcode271Controller(page: "D3 Reserved regions", reason: .runtime)
        #else
        return RequiresXcode271Controller(page: "D3 Reserved regions", reason: .sdk)
        #endif
    }
}

#if IOS27_1_SDK
@available(iOS 27.1, *)
final class ReservedRegionsController: StackPageController {
    private let stage = UIView()
    private let action = UIButton(type: .system)
    private let readout = UILabel()
    private var leading: NSLayoutConstraint!
    private var top: NSLayoutConstraint!

    init() { super.init(pageTitle: "D3 Reserved regions") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 3",
            summary: "UIView.reservedRegions(kind:options:) returns UIView.ReservedRegion values. Move custom controls out of the active rectangles."
        )
        body("The blue button picks an unobstructed corner of the stage. If no safe corner exists, it hides rather than overlap a camera or fold.")

        stage.translatesAutoresizingMaskIntoConstraints = false
        stage.backgroundColor = .secondarySystemBackground
        stage.heightAnchor.constraint(equalToConstant: 168).isActive = true
        stack.addArrangedSubview(stage)

        action.setTitle("Safe action", for: .normal)
        action.setTitleColor(.white, for: .normal)
        action.backgroundColor = .systemBlue
        action.layer.cornerRadius = 10
        action.accessibilityIdentifier = "reservedSafeAction"
        action.translatesAutoresizingMaskIntoConstraints = false
        stage.addSubview(action)
        leading = action.leadingAnchor.constraint(equalTo: stage.leadingAnchor, constant: 12)
        top = action.topAnchor.constraint(equalTo: stage.topAnchor, constant: 12)
        NSLayoutConstraint.activate([
            leading, top,
            action.widthAnchor.constraint(equalToConstant: 132),
            action.heightAnchor.constraint(equalToConstant: 44)
        ])
        readout.numberOfLines = 0
        readout.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(readout)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        guard stage.bounds.width >= 156, stage.bounds.height >= 80 else { return }
        let divisions: [UIView.ReservedRegion] = view.reservedRegions(kind: .division, options: .includeInactive)
        let occlusions: [UIView.ReservedRegion] = view.reservedRegions(kind: .occlusion, options: .includeInactive)
        let active = (divisions + occlusions).filter { $0.isActive }
        let blocked = active.map { stage.convert($0.frame, from: view) }
        let width = stage.bounds.width
        let height = stage.bounds.height
        let choices: [(CGFloat, CGFloat)] = [
            (12, 12), (width - 144, 12),
            (12, height - 56), (width - 144, height - 56)
        ]
        let safe = choices.first { candidate in
            let (x, y) = candidate
            let rect = CGRect(x: x, y: y, width: 132, height: 44)
            return blocked.allSatisfy { !$0.intersects(rect) }
        }

        action.isHidden = safe == nil
        if let (x, y) = safe {
            if abs(leading.constant - x) > 0.5 { leading.constant = x }
            if abs(top.constant - y) > 0.5 { top.constant = y }
        }
        let status = """
        Division regions: \(divisions.count); occlusion regions: \(occlusions.count)
        Active regions: \(active.count)
        Action: \(safe == nil ? "hidden; no free corner" : "placed outside active regions")
        Frames are converted from the controller view into the stage coordinates.
        """
        if readout.text != status { readout.text = status }
    }
}
#endif
