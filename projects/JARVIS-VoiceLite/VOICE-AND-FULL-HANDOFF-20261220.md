# 자비스 음성 이해 및 Full 개발 인계 — 2026-12-20

## 사용자 의도
- 최근 실제 명령: “음악 틀어줘”는 인식, “내폰속 앱 이름으로 네비 틀어줘”, “앱 뮤즈 열어줘”는 실패. 발화와 화면 표시 전사 차이는 아직 받지 못함.
- 최종 목표: Skydive/Freedive 같은 범용 화면 읽기, 승인 후 자동 터치, 여러 앱에 걸친 반복 작업. 특정 반복 작업 하나로 범위를 제한하지 말 것.

## VoiceLite 완료한 소스 변경
- `5c4e157`: 단순 앱·소리 언급을 잘못 실행하던 파서를 조정하고 Android 33+ 인식 힌트에 호출어·저장한 앱 이름을 넣음. 힌트 적용 여부는 인식기마다 다름.
- `553cfbc`: “앱 뮤즈 열어줘”에서 접두어 ‘앱’을 앱 이름에서 제거. “네비 틀어줘”, “내폰속 앱 이름으로 네비 틀어줘”를 내비 범주 요청으로 처리. 기억한 내비 앱이 없으면 명시 등록 안내. 기존 “음악 틀어줘”는 기억이 없어도 미디어 동작으로 돌아가게 해 회귀 방지.
- CI `50567382064`: JUnit, APK 빌드, 기존 위험 권한·서명 검사 성공. 실제 갤럭시 음성 전사/앱 실행 QA는 미검증.
- 개발용 APK: https://drive.google.com/file/d/1u8OuYybwbG_giR_swfaaK6EXjrlEeq1V/view?usp=drivesdk
- 전체 VoiceLite 소스 ZIP: https://drive.google.com/file/d/1pERm35lWKhxrsRSSd6TeQhOUHJ1O7hcp/view?usp=drivesdk
- APK Manifest는 기존 V1.5.0/versionCode 17. V1.6.0 출시로 표시하지 말 것.

## Full 진행
- `45b7353`: MIT Freedive 원본 `33231ca05b46cc7ea52a3a6c2f59757785710fe6`에 자비스 Full overlay를 재현 가능하게 적용하는 `integrate_full.py` 추가. 이 코어에는 Accessibility 화면 노드/조건부 스크린샷, 승인 후 제스처, 결과 확인과 중지 흐름이 있음.
- `a56e6cb`: 기존 Full CI 하나로 통합, upstream Python/JUnit·APK 빌드·manifest/권한/서명 검사 추가.
- Full 소스 patch 적용 및 CI `50567797537`, `50567797663` 성공. 최신 CI `50567947601` 진행 중. 실기기 화면 읽기·터치·반복 작업은 검증되지 않았으며 범용 반복 작업 기능은 아직 완료되지 않음.
- Android/Google Play 정책상 자율적으로 임의의 화면 조작을 기획·실행하는 Accessibility 사용에는 제한이 있다. 사용자 승인, Android 권한, 중지/결과 확인을 유지한다. 개인 테스트용 Full과 권한 최소화 VoiceLite를 구분한다.

## 바로 이어 할 일
1. Full 최신 CI 결과 확인, Full APK와 재현 가능한 전체 소스 ZIP 및 QA를 Drive에 보존.
2. VoiceLite 실기기에서 사용자 예시 3개를 발화→표시 전사→동작으로 테스트, 설치된 ‘뮤즈’ 앱 라벨·패키지 확인.
3. Full에서 자비스 호출→Freedive 화면 관찰→터치 승인→결과 확인을 실기기에서 검증. 모델 연결은 API 키 없이 사용자가 선택한 공식 경로만.
4. 여러 앱 반복 작업은 사용자 정의 단계/범위/중단 조건 및 매 반복 결과 확인을 갖춘 기능으로 구현하고 테스트. 기존 V1.5.0 기능과 개인 기억 데이터 보존.
5. 화면 꺼짐 호출은 공식 시스템 핫워드의 해당 Galaxy/Android 지원을 확인하기 전 미구현 상태 유지.
