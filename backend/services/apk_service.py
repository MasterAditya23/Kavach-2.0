from androguard.core.apk import APK

# Permissions that often matter in scam or spyware apps
SENSITIVE_PERMISSIONS = {
    "android.permission.READ_SMS": "Can read your SMS messages (OTP theft risk)",
    "android.permission.RECEIVE_SMS": "Can intercept incoming SMS (OTP theft risk)",
    "android.permission.SEND_SMS": "Can send SMS without you knowing",
    "android.permission.READ_CONTACTS": "Can read your contacts",
    "android.permission.READ_CALL_LOG": "Can read your call history",
    "android.permission.RECORD_AUDIO": "Can record audio through the microphone",
    "android.permission.ACCESS_FINE_LOCATION": "Can track your exact location",
    "android.permission.CAMERA": "Can use the camera",
    "android.permission.READ_EXTERNAL_STORAGE": "Can read files on your phone",
    "android.permission.REQUEST_INSTALL_PACKAGES": "Can install other apps",
    "android.permission.BIND_ACCESSIBILITY_SERVICE": "Can control other apps (common in banking trojans)",
    "android.permission.SYSTEM_ALERT_WINDOW": "Can draw over other apps (fake login screens)",
    "android.permission.BIND_DEVICE_ADMIN": "Can lock or control your device",
}


def analyze_apk_bytes(apk_bytes: bytes) -> dict:
    apk = APK(apk_bytes, raw=True)

    package_name = apk.get_package() or "unknown"
    permissions = sorted(set(apk.get_permissions()))

    findings = []
    for perm in permissions:
        if perm in SENSITIVE_PERMISSIONS:
            findings.append({"permission": perm, "meaning": SENSITIVE_PERMISSIONS[perm]})

    # Dangerous combinations are stronger warning signs than single permissions
    names = set(permissions)
    if "android.permission.RECEIVE_SMS" in names and "android.permission.SEND_SMS" in names:
        findings.append({"permission": "SMS combo", "meaning": "Can read and send SMS, a strong OTP-theft pattern"})
    if "android.permission.BIND_ACCESSIBILITY_SERVICE" in names and "android.permission.SYSTEM_ALERT_WINDOW" in names:
        findings.append({"permission": "Overlay combo", "meaning": "Can control screens and draw fake login pages"})

    count = len(findings)
    if count >= 4:
        risk_level = "High"
    elif count >= 2:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "package_name": package_name,
        "total_permissions": len(permissions),
        "permissions": permissions,
        "risk_level": risk_level,
        "findings": findings,
    }