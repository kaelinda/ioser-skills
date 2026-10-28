import UIKit

// This function records a physical-device analytics dimension, not layout.
func recordDeviceFamily(send: (UIUserInterfaceIdiom) -> Void) {
    send(UIDevice.current.userInterfaceIdiom)
}

// A recording pipeline requires physical orientation, not an aspect ratio.
func orientationForRecording() -> UIDeviceOrientation {
    UIDevice.current.orientation
}

// This is intentional design spacing, not a status-bar or home-indicator size.
let illustrationPadding = UIEdgeInsets(top: 44, left: 12, bottom: 12, right: 12)

final class LocalLayout: UIView {
    override func layoutSubviews() {
        super.layoutSubviews()
        let contentFrame = bounds.inset(by: safeAreaInsets)
        _ = contentFrame
    }
}
