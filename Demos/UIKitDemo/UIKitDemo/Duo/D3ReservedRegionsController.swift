import UIKit

enum D3ReservedRegionsPage {
    static func make() -> UIViewController {
        // SDK opt-in requires Xcode 27.1. See DuoCompilerGuard.
        #if IOSER_DUO_SDK_27_1
        if #available(iOS 27.1, *) {
            return ReservedRegionsController()
        } else {
            return RequiresXcode271Controller(page: "D3 Reserved regions", reason: .runtime)
        }
        #else
        return RequiresXcode271Controller(page: "D3 Reserved regions", reason: .sdk)
        #endif
    }
}

#if IOSER_DUO_SDK_27_1
@available(iOS 27.1, *)
final class ReservedRegionsController: StackPageController {
    private let readout = UILabel()

    init() { super.init(pageTitle: "D3 Reserved regions") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "Rule 3",
            summary: "Query occlusion and division with reservedRegions(kind:options:). Keep controls outside each region’s frame."
        )
        body(DuoCompilerGuard.note)
        readout.numberOfLines = 0
        readout.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(readout)
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        let divisions = view.reservedRegions(kind: .division, options: .includeInactive)
        let occlusions = view.reservedRegions(kind: .occlusion)
        func describe(_ region: UIView.ReservedRegion) -> String {
            let frame = region.frame
            return String(
                format: "active=%@ frame=(%.0f,%.0f %.0f×%.0f) margins included",
                region.isActive ? "yes" : "no",
                frame.origin.x, frame.origin.y, frame.width, frame.height
            )
        }
        let divisionLines = divisions.map(describe).joined(separator: "\n")
        let occlusionLines = occlusions.map(describe).joined(separator: "\n")
        readout.text = """
        Division (\(divisions.count))
        \(divisionLines.isEmpty ? "none" : divisionLines)
        Occlusion (\(occlusions.count))
        \(occlusionLines.isEmpty ? "none" : occlusionLines)
        """
    }
}
#endif
