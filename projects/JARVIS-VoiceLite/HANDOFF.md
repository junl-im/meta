# 곰같은여우의 자비스 — 이어서 개발하기 / V1.5.0
- 기준: V1.4.0 (GitHub 2b7da9d3b2ab1e67452b761333b2672408358100); applicationId dev.jarvis.voicelite; versionCode 17; 고정 테스트용 서명키 유지(출시 전 교체).
- GitHub: junl-im/meta, branch feature/jarvis-mobile-freedive-v0-1, path projects/JARVIS-VoiceLite. 빌드: 기존 .github/workflows/jarvis-voice-lite.yml의 Android 35 CI. 로컬은 JDK17, Android SDK35+Gradle 8.x 필요; ./gradlew assembleDebug (wrapper는 현재 CI가 복원).
- Notion MASTER: https://app.notion.com/43bfff243ec9819a844bc582b7e8e20a
- Drive 버전별 보존: https://drive.google.com/drive/folders/13486PYQ8DRJ_7qqGdK4WiPJLLMzoYXK8
- 개발 규칙: 전체 소스 ZIP, APK, 변경/QA를 매번 저장. 사용량 종료 등으로 인계 시 마지막 커밋/빌드 상태/실기기 미검증 항목 기록. 기존 기능 유지, UI 먼저 검증, API 키 입력 금지, 시스템 권한 우회 금지.
## V1.5.0 수정
- MainActivity + OrbitView: 전체 화면 하나의 네이티브 캔버스. 전체 배경 radial gradient, 기존 투명 WebP atlas SRC_OVER, 코어 288개 입자, 외곽 광선/별먼지, 전경 텍스트/버튼 별도. 백그라운드 HUD는 여전히 투명.
- HudUi + BrainSettingsActivity: 통일된 HUD 카드, 실제 콘텐츠 높이 wrap_content(최대 높이 스크롤), 선택 두뇌 상세만 표시, 종료 팝업 같은 스타일. 기본 어시스턴트 지정, HUD 토글, 이어말하기 시간.
- VoiceTiming/VoiceWakeService: 기본 10초, 5/10/15/30초 설정, TTS 종료 후 260ms 목표로 인식 재개. 명령 창은 실제 발화 종료 후 시간 시작. 주변 음성 partial은 시각 효과만, 최종 결과에서 명령 확정. Android 인식기 silence 요청값은 기기마다 무시될 수 있음. 호출어 대기 자체는 음성 모드 종료까지 지속. 화면 꺼지면 중지.
- JarvisBrain: ChatGPT 공식 open-source SIWC. V1.4에서 새 등록 callback client_id를 버리고 dynamic_agent_client로 토큰 교환한 오류 수정. 루프백 전용 127.0.0.1 자동 포트 선바인딩, state/nonce/PKCE, 발급 client ID, JWKS 서명/iss/aud/exp/nonce/subject 검증, 동의 scope 체크, Keystore 저장 검증, refresh 직렬화, 실제 Responses API 연결 테스트. 과거 미검증 인증 레코드는 재로그인 필요. 토큰/사용자 계정 값 로그·백업 금지. Browser 완료는 OAuth 교환 및 저장 완료 후만 표시.
- GeminiHandoff: 앱 또는 공식 웹 열기. 백그라운드에서 직접 실행은 선택된 디지털 어시스턴트 경로, 미지정은 사용자 알림 탭. 질문 복사 및 붙여넣기 수동, Gemini response를 자비스로 읽어오는 기능 없음.
- NanoBrain: Google ML Kit Gemini Nano 모델 확인/사용자 요청 다운로드/실제 텍스트 추론. 기본 로컬 명령과 분리. 기기·언어·AICore·모델 파일 조건, 백그라운드 추론 AICore 제한 가능. 네트워크 AI 자동 전환 없음. 모델 미설치시 명시적으로 안내.
## 참고 공식 문서
- https://developers.openai.com/siwc/token-sharing-open-source/sign-in
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- https://developers.openai.com/siwc/token-sharing-open-source/profiles-and-sessions
- https://developers.google.com/ml-kit/genai/prompt/android/get-started
- https://developers.google.com/ml-kit/genai/
## 실기기 QA (필수)
1. V1.4.0 위 덮어쓰기 설치, 모든 화면 크기/글꼴에서 배경 경계 없는지, 노치/내비바와 버튼 겹침 없는지, 팝업 내용 높이 및 닫기.
2. ChatGPT 설정 선택 → Continue with ChatGPT → 브라우저 승인 → 앱으로 돌아오기 → 계정 인증 및 저장 상태, 실제 AI 응답 테스트. 실패 시 앱의 단계별 오류만 기록, 인증 코드/토큰 절대 공유하지 말 것. 앱 강제 종료 후 인증 재사용 확인. 
3. Gemini 앱 설치/미설치, 자비스 기본 어시스턴트 설정 후 일반 질문 → 앱 열기/붙여넣기, 미설정 시 알림 탭.
4. 무료 기본 명령(시간/배터리/타이머): 별도 설치 없이 실행. Nano 선택 → 모델 상태 → 필요한 경우 Wi-Fi에서 모델 다운로드 → 실제 AI 응답 테스트 → 자비스 백그라운드에서 다시 확인. 제한되면 지원 여부 및 상태 기록.
5. 호출 후 명령, 답변 후 10초 이어말하기, 10초 후 다시 호출어 요구, 음성 종료 후 실제 재개 지연 및 인식 정확도. 잠금/화면 꺼짐/정지. 긴 발화 잘리지 않는지.
6. 다른 앱 중 투명 HUD 표시, 보안 화면 제한, 터치/포커스 유지 여부. 실제 Galaxy 설치가 필요, CI 성공만으로 실기기 성공 단정 금지.


## Next development — V1.6.0 (user-approved plan, not implemented)
Read V1.6.0-NEXT-DEVELOPMENT.md before starting Codex work. Prioritize JARVIS MEMORY ENGINE, then investigate optional screen-off hotword support via official Android APIs. Existing V1.5.0 APK/code behavior unchanged.
