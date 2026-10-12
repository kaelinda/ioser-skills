#!/usr/bin/env bash
set -euo pipefail
APP_PATH="$1"
BUNDLE_ID="$2"
[[ -d "$APP_PATH" ]] || { echo "Missing app: $APP_PATH" >&2; exit 1; }
[[ -f "$APP_PATH/Info.plist" ]] || { echo "Missing built Info.plist: $APP_PATH" >&2; exit 1; }
ACTUAL_BUNDLE_ID="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$APP_PATH/Info.plist")"
[[ "$ACTUAL_BUNDLE_ID" == "$BUNDLE_ID" ]] || {
    echo "Bundle ID mismatch: expected '$BUNDLE_ID', got '$ACTUAL_BUNDLE_ID'" >&2
    exit 1
}

DEVICE="$(xcrun simctl list devices available --json | python3 -c '
import json,re,sys
data=json.load(sys.stdin)
found=[]
for runtime, devices in data.get("devices",{}).items():
    if "iOS" not in runtime: continue
    version=tuple(map(int,re.findall(r"\d+",runtime)[-2:]))
    if version < (18,): continue
    for d in devices:
        if "iPhone" in d.get("name","") and d.get("isAvailable",True):
            found.append((version,d["udid"],d.get("state","Shutdown")))
if found:
    found.sort(reverse=True)
    print(found[0][1]+"|"+found[0][2])
')"
[[ -n "$DEVICE" ]] || { echo "No available iPhone simulator with iOS >= 18" >&2; exit 1; }
IFS='|' read -r UDID STATE <<< "$DEVICE"
BOOTED_BY_SCRIPT=0
cleanup() {
    if [[ "$BOOTED_BY_SCRIPT" == 1 ]]; then
        xcrun simctl shutdown "$UDID" || true
    fi
}
trap cleanup EXIT
if [[ "$STATE" != Booted ]]; then
    xcrun simctl boot "$UDID"
    BOOTED_BY_SCRIPT=1
fi
xcrun simctl bootstatus "$UDID" -b
xcrun simctl install "$UDID" "$APP_PATH"
xcrun simctl launch "$UDID" "$BUNDLE_ID"
sleep 3
xcrun simctl terminate "$UDID" "$BUNDLE_ID"
echo "PASS: simulator launch $BUNDLE_ID"
