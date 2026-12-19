# 곰같은여우의 자비스 — Android product and release plan (2026-12-19)

## Product identity
- Visible app name: **곰같은여우의 자비스**
- Internal application ID for the safe installable core: `dev.jarvis.voicelite`. Existing Voice Lite data/build identity is preserved.
- Original cyan fox + orbit vector icon. No licensed Iron Man or Marvel branding.
- Long-term goal: Korean wake phrase + optional ChatGPT / Gemini Nano / phone-based GGUF + visual inspection and gestures + background-friendly assistant UX.

## Release layers

### A. Installable core (V0.4.1; separate VoiceLite source)
- No AccessibilityService, remote account data or screenshot access.
- Explicit foreground mic activation / persistent notification / screen-off stop.
- Korean on-device Android SpeechRecognizer + TTS.
- Default assistant selection is an explicit Android RoleManager user action.
- When Android has selected JARVIS and binds the VoiceInteractionService, launch safe built-in app intents via VoiceInteractionSession; otherwise present an action notification.
- Play Protect stays enabled. Play Protect acceptance must be verified on physical devices.
- This binary deliberately CANNOT read/tap other apps.

### B. Full Control / R&D (existing Freedive extension, preserved)
- Accessibility permissions are inherent to arbitrary third-party UI tree reading and gesture dispatch.
- The app must transparently disclose what screen data is read, request appropriate consent and stop on revocation.
- Screen recordings and secure windows may be inaccessible by Android design.
- Cloud AI cannot silently take credential, payment, deletion or messaging actions.
- User-personal R&D and Play Store automated-agent publishing have different policy limits.
- Do not mislabel app as a disability accessibility tool, rename to fool scanning, or instruct disabling Play Protect.

## Stages
1. Confirm core V0.4.1 APK build, manifest permission assertions and debug signature.
2. Install with Play Protect ON; check assistant role selection, device binding and one-tap-free YouTube intent on Galaxy.
3. On failure, collect settings UI and bug reports; adjust session routing or fall back to notification.
4. Stabilize on-device speech: retire repeated SpeechRecognizer for real wake-word detector; measure battery and error rate.
5. Add in-app local GGUF runner only when memory/battery budget and model license are understood. Keep cloud accounts optional and explicit.
6. Separately package a legitimate policy-reviewed advanced control mode. Reuse upstream Freedive agent's safety checks, but do not assume Play Store acceptance.
7. Set up stable release signing before distribution. Do not store private signing keys in the public repository.

## Explicit tests
- Install without turning off Play Protect; UI title must match Korean name.
- Check V0.4.1 access rights: microphone, foreground service, notification (optional), assistant role.
- Check no AccessibilityService, no SMS/notification listener, no SYSTEM_ALERT_WINDOW in merged manifest.
- Default assistant button must require user's Android consent; choosing Bixby/Gemini again must restore original behavior.
- Voice-only commands must not control unrelated app screens; only safe launching of explicitly named apps.
- Screen off must stop microphone service.
