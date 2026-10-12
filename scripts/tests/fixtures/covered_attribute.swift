#if IOS27_1_SDK
@available(iOS 27.1, *)
private func statusName(_ status: UIHinge.Status) -> String {
    switch status {
    case .closed: return "closed"
    default: return "other"
    }
}
#endif
