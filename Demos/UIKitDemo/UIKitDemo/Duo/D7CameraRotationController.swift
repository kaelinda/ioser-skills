import AVFoundation
import UIKit

/// D7. RotationCoordinator is iOS 17. Scene capture accessories are 27.1; no capture session is started.
final class D7CameraRotationController: StackPageController {
    private let readout = UILabel()

    init() { super.init(pageTitle: "D7 Camera rotation") }

    override func viewDidLoad() {
        super.viewDidLoad()
        cite(
            skill: "skills/uikit-iphone-duo/SKILL.md",
            rule: "SwiftUI mapping: CameraCaptureAccessory",
            summary: "UIKit provides UISceneAccessory.cameraCapture(sceneConfiguration:) and UIViewController.registerSceneAccessory(_:) on iOS 27.1. AVCaptureDevice.RotationCoordinator is a separate iOS 17 helper."
        )
        body("Apple documents UIKit camera-capture scene accessories. They require a scene configuration and an active capture session for system presentation. This page intentionally does not register an accessory or start a camera session; it only demonstrates the independent rotation coordinator without camera permission.")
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
