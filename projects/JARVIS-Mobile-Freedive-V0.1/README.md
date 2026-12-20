# JARVIS Mobile — Freedive extension V0.1

초기 Android 12+ 실험 개발본. 갤럭시 실기기 미검증.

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
1. Freedive 공식 소스의 `33231ca05b46cc7ea52a3a6c2f59757785710fe6` 커밋을 깨끗한 별도 디렉터리에 체크아웃한다.
2. `python3 integrate_full.py <Freedive 경로>`로 JARVIS 소스와 패치를 적용한다. 다른 커밋 또는 변경된 소스에는 적용하지 않는다.
3. JDK17, Android SDK35에서 `./gradlew testControlDebugUnitTest assembleControlDebug`를 실행한다. 별도 CI 워크플로도 같은 절차를 검증한다.
4. Freedive Control의 Accessibility와 모델/Agent mode를 사용자가 직접 활성화하고, JARVIS 호출 아이콘으로 대기를 시작한다.

## Full 화면 작업 범위

- 화면의 접근성 노드 읽기, Android가 허용한 경우의 화면 캡처, 사용자 승인 후 터치/제스처, 중지 버튼과 결과 확인은 검토한 Freedive Control 코어가 담당한다.
- JARVIS overlay는 호출어·설정·연결 UI를 추가한다. 기존 VoiceLite APK와 별개인 개발용 Full APK로 빌드한다.
- 반복 작업은 사용자 정의·검토 가능한 단계, 중단 및 결과 확인을 먼저 갖춘 뒤 연결해야 한다. 무제한 자율 실행이나 잠금 우회는 구현하지 않는다.
- ChatGPT·온디바이스 모델 지원은 실제 계정·기기에서 검증해야 한다. API 키 입력을 요구하는 upstream 경로를 JARVIS 기본 흐름으로 지정하지 않는다.

## 한계
- '자비스' 한 번 감지하면 대기가 멈춘다. 연속 호출은 다음 버전.
- 화면이 꺼진 상태에서 빅스비처럼 호출하는 것은 **이 버전에서 구현하지 않음**.
- 한국어 온디바이스 음성 인식이 기기에서 가능해야 함.
- API 권한/런타임 오류, 배터리 소모, 오인식 및 실제 APK 빌드 미검증.
- 결제/개인정보/삭제/메시지 전송 등은 사용자 확인이 필요.

다음 단계: openWakeWord 계열 실제 음향 모델, VoiceInteractionService 조건부 잠금 호출, TTS 및 연속 대화, 기기별 측정.
