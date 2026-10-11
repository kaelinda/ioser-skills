import AVFoundation
import UIKit

/// D7. `AVCaptureDevice.RotationCoordinator` is iOS 17. This page does not start a capture session.
final class D7CameraRotationController: StackPageController {
    private let readout = UILabel()

    init() { super.init(pageTitle: "D7 Camera rotation") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "SwiftUI mapping: CameraCaptureAccessory",
            summary: "No UIKit CameraCaptureAccessory was found. This page shows AVCaptureDevice.RotationCoordinator, the documented iOS 17 helper for horizon-level preview and capture angles."
        )
        body("The coordinator is created with previewLayer: nil and the capture session is not started, so the page does not request camera permission.")
        readout.numberOfLines = 0
        readout.font = .preferredFont(forTextStyle: .callout)
        stack.addArrangedSubview(readout)

        let refresh = UIButton(type: .system)
        refresh.setTitle("Read angles", for: .normal)
        refresh.addTarget(self, action: #selector(readAngles), for: .touchUpInside)
        stack.addArrangedSubview(refresh)
        readAngles()
    }

    @objc private func readAngles() {
        guard let device = AVCaptureDevice.default(for: .video) else {
            readout.text = "No default video device. The coordinator API is still AVCaptureDevice.RotationCoordinator(device:previewLayer:)."
            return
        }
        let coordinator = AVCaptureDevice.RotationCoordinator(device: device, previewLayer: nil)
        readout.text = """
        videoRotationAngleForHorizonLevelPreview: \(coordinator.videoRotationAngleForHorizonLevelPreview)
        videoRotationAngleForHorizonLevelCapture: \(coordinator.videoRotationAngleForHorizonLevelCapture)
        The symbol pages call these angles. They do not state the unit on the abstracts used here, so no unit is shown.
        """
    }
}
