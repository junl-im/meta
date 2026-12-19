# JARVIS Voice Lite V0.3.1 — permission-minimized test

A separate **original, accessibility-free** Android prototype to validate basic wake, voice and UI functionality on a device that blocks installation of the full Freedive Control APK.

## Security
- NO AccessibilityService / BIND_ACCESSIBILITY_SERVICE.
- NO screen capture, notification listener, SMS access, overlay over other apps, remote AI login or network permission.
- RECORD_AUDIO only after a user button tap; foreground microphone notification and stop action always available.
- Screen off stops the service. Android may terminate background recognition; SpeechRecognizer is not a true low-power hotword engine.
- Simple hard-coded intent actions. Background app launch is done **only by user tapping a notification**, respecting Android's background activity policy.
- Does not silently downgrade Android security, request removal of Play Protect, or masquerade as a full-screen automation app.

## Test
1. Install the Lite APK, launch **JARVIS Voice Lite**.
2. Tap '호출 대기 시작' and grant mic permission.
3. On-device recognition must be available on your phone for Korean.
4. Say '자비스', then say '유튜브 열어줘', or say '자비스, 설정 열어줘' in one phrase.
5. The spoken confirmation and action notification are issued; tap notification to open.
6. Stop using notification or re-open the app. Switching the screen off also stops listening.

## Limitations
- No autonomous taps, input, screen reading, ChatGPT/Ollama/Gemini integration, or full JARVIS task agent.
- Full Freedive-based Control remains a **separate** project that needs policy-compliant review and an appropriate distribution path. Play Protect blocking cannot be guaranteed to disappear merely by renaming or signing an APK.
- Never declare isAccessibilityTool=true for an app not meant to assist people with disabilities.

The full project remains in projects/JARVIS-Mobile-Freedive-V0.1. This Lite package ID is unique, so it does not overwrite the full app.
