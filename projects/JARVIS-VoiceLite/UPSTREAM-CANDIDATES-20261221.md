# Jarvis 화면 제어 오픈소스 후보 (2026-12-21)

기존 [UPSTREAM-REVIEW-20261220.md](UPSTREAM-REVIEW-20261220.md)의 Freefall 검토에 추가한 조사 기록이다. 이 문서는 후보 조사이며 코드를 복사하거나 앱에 통합한 결과가 아니다. 기능은 프로젝트 README 설명 기준이다. 실제 성능과 Galaxy 호환성은 별도 검증이 필요하다.

| 후보 | 형태와 검토 가치 | 라이선스·주의점 | 우선순위 |
| --- | --- | --- | --- |
| [MobileAgent-Android](https://github.com/GiggleWang/MobileAgent-Android) | 독립형 Android 앱. 스크린샷 → 시각 모델 판단 → 터치·스크롤·입력 루프. PC/ADB 없이 구동하는 구조 검토. | MIT. 시각 모델 호출 비용과 화면 정보 전송 확인 필요. | 1 |
| [Omni](https://github.com/stevancarlon/omni) | Kotlin 접근성 앱과 백엔드. 목표별 화면 관찰·동작·변경 화면 재평가 구조 참고. | Apache-2.0. 자체 백엔드와 모델 API 필요. | 1 |
| [Pony](https://github.com/KarlMagenDavid/pony) | 접근성 트리 + 스크린샷, 터치·스와이프·입력, 외부 에이전트 연결. 조작 계층 설계 참고. | MIT. 원격 연결 방식은 자비스 기본 로컬 설계와 별도. | 1 |
| [judejulius/jarvis](https://github.com/judejulius/jarvis) | 음성 호출부터 화면 읽기, 앱 조작까지 연결하는 Android 비서 UX 참고. | GPL-3.0. 코드 재사용 전 라이선스 검토 필요. | 2 |
| [OpenDroid](https://github.com/Silung/OpenDroid) | 접근성 화면 읽기와 필요 시 스크린샷, 재사용 가능한 스킬 개념. | GPL-3.0. 클라우드 모델 API 사용. | 2 |
| [PrivateAgent](https://github.com/AbuZar-Ansarii/PrivateAgent) | 관찰→판단→한 동작→재관찰 루프, 단계 제한·같은 동작 반복 감지·성공 경로 매크로 저장 아이디어. | README에 All rights reserved. 코드 복사 대상 아님. | 개념 참고 |
| [X-PLUG/MobileAgent](https://github.com/X-PLUG/MobileAgent) | 시각 기반 위치 파악, 긴 작업의 계획·회고 연구 자료. | MIT. 주 구현은 ADB/PC와 모델을 요구해 모바일 앱에 그대로 넣기 어려움. | 연구 |
| [MadeAgents/mobile-use](https://github.com/MadeAgents/mobile-use) | 긴 작업의 단계 분해와 회고, AndroidWorld/AndroidLab 평가 구성 참고. | PC/ADB 기반. 모바일 독립 구동용 직접 통합 대상 아님. | 연구 |
| [openatx/uiautomator2](https://github.com/openatx/uiautomator2) | UI 요소 선택자, 화면 구조 검사, 자동화 테스트 설계 참고. | Python/HTTP와 장치측 서버가 필요한 테스트 도구. | QA |

## 자비스에 적용할 후보 기능

1. 접근성 노드의 텍스트·설명·경계·클릭 가능 여부를 구조화하고, 노드가 없는 곳만 스크린샷 인식으로 보완.
2. 매 단계 `화면 읽기 → 목표 후보 선택 → 한 동작 실행 → 새 화면에서 결과 확인`을 수행. 화면이 바뀌지 않거나 같은 동작이 반복되면 중단하고 보고.
3. 스크롤 탐색은 목표 발견, 끝 도달, 단계 제한을 명시. 고정 좌표 매크로보다 텍스트/설명/화면 맥락으로 재탐색.
4. 반복 작업은 성공한 단계와 사후 조건을 저장하고 다음 실행 때 각 단계 성공 여부를 재확인.
5. 민감 동작은 사용자가 최종 확인할 수 있게 설계. 화면 데이터의 외부 전송 여부를 모델별로 표시.

## 검증 계획

- 현재 자비스의 접근성 노드 파서와 터치·스크롤 구현을 위 1~4와 비교.
- 에뮬레이터에서 설치 앱 목록, 앱 내부 검색, 스크롤 뒤 목표 버튼, 뒤로 가기, 실패 복구 순서로 실험.
- Galaxy 실기기에서는 화면 꺼짐·잠금 상태와 앱별 접근성 노드 차이 확인.
- 코드 도입 전 후보별 LICENSE와 의존성을 다시 확인. 이 조사만으로 기능 완료로 표시하지 않음.
