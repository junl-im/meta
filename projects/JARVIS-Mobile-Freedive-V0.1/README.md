# JARVIS Mobile — Freedive extension V0.1

초기 Android 12+ 실험 개발본 (2026-12-19). 완성 APK가 아니며 갤럭시 실기기 미검증.

Upstream: https://github.com/LarryWg/freedive (MIT).

## 목적
화면 켜짐 + 잠금 해제 시 '자비스', '헤이 자비스'라는 한국어 호출어를 감지한 후 Freedive Control 패널의 음성 입력을 연다.

## 범위
- Kotlin + Android on-device SpeechRecognizer 프로토타입 (하드웨어 저전력 wakeword 아님)
- 사용자가 명시적으로 켜는 마이크 foreground service, 지속 알림, 즉시 중지
- 화면 꺼짐 시 수신 중지 / 잠금 화면 우회 금지
- Freedive Accessibility 서비스와 연결
- 기존 AI 모델 연결 설정은 Freedive를 이용하며 API 키 내장 없음

## 설치
1. https://github.com/LarryWg/freedive 에서 공식 소스 확보.
2. `src/control/kotlin/dev/freedive/`의 Kotlin 파일을 upstream 동일 경로에 추가.
3. `patches/AndroidManifest-additions.xml`의 두 노드를 upstream `src/control/AndroidManifest.xml` application에 추가.
4. Android Studio, JDK17, Android SDK35에서 `./gradlew assembleControlDebug` 실행.
5. Freedive Control의 Accessibility와 모델/Agent mode를 활성화하고, JARVIS 호출 아이콘으로 대기를 시작.

## 한계
- '자비스' 한 번 감지하면 대기가 멈춘다. 연속 호출은 다음 버전.
- 화면이 꺼진 상태에서 빅스비처럼 호출하는 것은 **이 버전에서 구현하지 않음**.
- 한국어 온디바이스 음성 인식이 기기에서 가능해야 함.
- API 권한/런타임 오류, 배터리 소모, 오인식 및 실제 APK 빌드 미검증.
- 결제/개인정보/삭제/메시지 전송 등은 사용자 확인이 필요.

다음 단계: openWakeWord 계열 실제 음향 모델, VoiceInteractionService 조건부 잠금 호출, TTS 및 연속 대화, 기기별 측정.
