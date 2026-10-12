#if IOS27_1_SDK
func install() {
    guard #available(iOS 27.1, *) else { return }
    UIHingeInteraction()
}
#endif
