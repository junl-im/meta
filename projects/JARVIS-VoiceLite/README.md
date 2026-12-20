# 곰같은여우의 자비스 V0.7.0 — Voice core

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

1. Install V0.7.0 APK. Due to CI-generated debug signing keys, **you may need to remove the old JARVIS Voice Lite 0.3.1** before installation. This doesn't modify the blocked Freedive Control app.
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

## V0.7.0 두뇌 선택 (API 키 없음)
- API 키는 절대 쓰지 않습니다. 기본 명령은 무료 로컬로 먼저 실행됩니다.
- ChatGPT: "Sign in with ChatGPT" 공식 흐름으로 계정 로그인만 하면 구독 사용량으로 답합니다.
- Gemini: Google이 구독 로그인을 외부 앱에 열어주지 않아, 질문을 복사해 Gemini 앱을 여는 연동 방식입니다.
- 온디바이스 무료 AI 모델은 다음 버전에서 다운로드 방식으로 추가 예정입니다.

## V1.3.0 — Cyberpunk Reactor HUD
- Selected design 2, "사이버펑크 아크 리액터 HUD 애니메이션.gif": 16 source frames, 309×309, original preview retained in Library. Embedded as a WebP 4×4 atlas (1236×1236); no external asset request or extra microphone recording.
- Native OrbitView interpolates frames with GPU screen compositing and adds separate ambient bloom, rings and sparks. Idle runs at ~30fps; active mode requests display vsync. Stops scheduling frames when window is hidden.
- Listening animation reacts to existing SpeechRecognizer RMS; processing and speaking use distinct tempo/pulse. Speaking pulse is not a measured TTS waveform.
- Responsive core uses available main-screen space. Existing assistant, local commands, settings, Gemini handoff, ChatGPT sign-in code, application ID and fixed **test-only** signing config retained.
- Build/version: 1.3.0, code 15. Real Galaxy install, frame pacing, app state transitions and microphone response must be verified separately. Existing ChatGPT connection issue is outside this HUD update.

## V1.4.0 — Transparent response HUD
- Selected default-assistant system session displays a compact HUD over the current app while responding to an accepted wake/command. No SYSTEM_ALERT_WINDOW permission, accessibility service, app screenshot or screen inspection. This is a system-managed assistant surface; actual device support, focus and underlying interaction remain to be verified.
- A wake or accepted follow-up starts the HUD; an idle microphone does not. The session hides after the response/short listening window, when app settings/main screen opens, upon lock/display-off or when disabled. Existing app-launch session path preserved. User dismissal suppresses re-opening until another accepted wake/command.
- Settings include a background HUD toggle. The main settings gear has no surrounding border or fill.
- Original 16-frame source converted to transparent RGBA WebP atlas. 144 outer and 96 inner ticks, deterministic micro-particle fields (196 main / 148 compact), layered emissive rails and RMS-reactive energy pulses. Shared bitmap keeps main/session memory use low.
- TTS progress callbacks track speech completion with a bounded watchdog; no new microphone usage. AI processing state remains tied to the existing local/remote routing.
- Package/signing retained; versionCode 16. Real Galaxy checks: foreground follow-up and wake, underlying app touch/focus, no dim or black field, session hide, app launch, lock/off, preference disable, existing voice mode. The Android system can withhold assistant UI on protected surfaces; do not bypass.

## V1.5.0 — Unified reactor & brain connectivity
See HANDOFF.md for implementation, user decisions, test checklist, and resumption instructions.

