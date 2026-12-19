# 곰같은여우의 자비스 V0.6.0 — Voice core

V0.5 adds a testable Korean command parser: YouTube/web search, timer and alarm setting, flashlight, volume/media control, spoken time/date/battery answers, generic launcher-app opening by spoken name, negation guard ("열지 마" never executes), and an 8-second command window after a bare "자비스".

Based on the earlier accessibility-free Voice Lite prototype.

## What has changed

- **Default digital assistant mode (new)**: the user explicitly selects JARVIS as the Android default assistant using `RoleManager.ROLE_ASSISTANT`.
- Then `VoiceWakeService` recognizes `자비스, 유튜브 열어줘`, checks a strict list of supported actions, and requests a system-mediated `VoiceInteractionService.showSession`. A `VoiceInteractionSession` starts a small transient assistant activity that forwards the intent to the requested app. **No notification tap is needed on Android devices that support this route.**
- Without that system role, or if the assistant isn't currently bound, the old **tap-to-open notification fallback** remains. No unauthorized background activity launching.
- No AccessibilityService, screen content read, gestures, screenshots, SMS, or remote AI endpoint.
- Screen off stops wake recognition; no lock-screen unlock, bypass, always-on audio service guarantees, or unreviewed actions.
- Spoken commands are limited to launching YouTube, KakaoTalk, camera, calculator, clock, settings, or a browser search. No payments, messages sent, purchases or account actions.
- Local Korean speech recognition via Android on-device recognizer, local TTS. No API key required.

## How to use

1. Install V0.6.0 APK. Due to CI-generated debug signing keys, **you may need to remove the old JARVIS Voice Lite 0.3.1** before installation. This doesn't modify the blocked Freedive Control app.
2. Open **곰같은여우의 자비스**.
3. Tap **① 기본 디지털 어시스턴트로 자비스 지정**. Android may warn that JARVIS replaces Bixby or Gemini as the default assistant; **confirm only if you want that change**. You can revert it any time under Android Settings → Apps → Default apps → Digital assistant app (path varies by One UI version).
4. Confirm the status reads `기본 어시스턴트: 자비스 ✓`. If it doesn't, the device didn't assign the role and the app will keep the notification fallback.
5. Tap **② 음성 호출 대기 시작**, allow microphone and optional notification permission.
6. The app minimizes. With the phone **screen on and unlocked**, say `자비스, 유튜브 열어줘` or `자비스, 계산기 열어줘`.
7. If a supported assistant session starts, the target app should open without any notification tap. If the OS rejects or the assistant hasn't fully connected, the notification fallback can occur.
8. To stop the microphone, use the persistent JARVIS notification's **중지** action. Turning off the screen also stops listening.

## Implementation / caveats

- Code files: `JarvisAssistantService.kt`, `JarvisAssistantSessionService.kt`, `JarvisAssistantSession.kt`, `JarvisAssistantLaunchActivity.kt`, `JarvisRecognitionService.kt`, `JarvisIntentRouter.kt`.
- All activities triggered from the voice session use **only fixed, safe action types**, never an externally provided arbitrary Intent or shell command.
- The assistant session requests **no assist screenshots or app content**.
- Direct launch uses the system's selected-assistant route, NOT a background launch or Play Protect bypass.
- `SpeechRecognizer` is not a power-efficient always-on wake-word detector. Background recognition can fail on particular Android / One UI devices.
- This is an experimental debug build and may not be selectable as the default assistant on every firmware, or may fail to open some apps via OEM restrictions.
- Granting the assistant role affects what happens when using Android's assistant shortcut; users can switch back.
- The full Freedive Control prototype, which can read and tap other apps' screens, **remains separate and still faces Play Protect distribution checks**.
- Status: source integration; first CI compile + package inspection pending. A successful build by itself does not prove a real Galaxy launch.

## Verifiable acceptance tests

- Play Protect stays enabled, no Accessibility declarations in APK.
- On device, JARVIS appears in default assistant selection UI (if system supports).
- Selecting JARVIS changes role check status to ✓.
- With voice foreground service started, saying `자비스, 유튜브 열어줘` opens YouTube with **no notification tap**.
- App doesn't launch if locked, screen off, role revoked, or unsupported command.
- Removing role produces notification fallback.
- TTS announces a supported request.

## V0.6.0 두뇌 선택
- 무료 로컬 명령이 항상 먼저 실행되고, 못 알아들은 말만 선택한 AI에게 묻습니다.
- ③ 자비스 두뇌 설정: 무료 로컬 / Gemini API / OpenAI 호환 API(OpenRouter 등).
- API 키는 Android Keystore로 암호화해 기기 안에만 저장합니다. APK에 키를 넣지 않습니다.
- AI는 허용된 액션 목록 안에서만 실행할 수 있습니다. 결제·전송·삭제·로그인은 AI가 실행할 수 없습니다.
- ChatGPT 계정 로그인과 온디바이스(Gemini Nano)는 준비 중으로 표시만 하고 가짜로 구현하지 않았습니다.
