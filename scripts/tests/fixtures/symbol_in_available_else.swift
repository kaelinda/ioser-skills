#if IOS27_1_SDK
if #available(iOS 27.1, *) {
    let ready = true
} else {
    UIHingeInteraction()
}
#endif
