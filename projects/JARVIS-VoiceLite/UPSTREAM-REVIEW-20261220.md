# Android 화면 에이전트 공개 소스 검토 — 2026-12-20

최신 기본 브랜치를 `D:\프로젝트` 아래 별도 폴더에 depth-1로 확보했다. 아래 SHA는 검토 시점 기준이며, 자비스 앱에 타 프로젝트의 코드·자산을 직접 복사하지 않았다.

| 프로젝트 | 로컬 폴더 | 검토 SHA | 주요 참고점 |
| --- | --- | --- | --- |
| [Freedive](https://github.com/LarryWg/freedive) (MIT) | `freedive-upstream-20261220` | `5eb6c7730e2d2f37c747ce27b9c1dc9cf32da945` | 보이는 항목에 근거한 단일 동작, 실행 전 대상 재확인, 결과 검증, 중지/거절 경로 |
| [MagicPhone](https://github.com/fazakis/magicphone) (MIT/Apache-2.0) | `magicphone-upstream-20261220` | `a3a02933e1eb214396261b5124c53c3369cb821f` | 앱별 허용, 승인 UI, 화면 변화 감지, 반복 단계 제한 |
| [Deft](https://github.com/bedda-tech/deft) (MIT) | `deft-upstream-20261220` | `9cb30f8b5e9f488cdeab187679169297416b2d68` | 화면 접근성 트리와 온디바이스 모델 결합 |
| [Freefall](https://github.com/colonelpanic8/freefall) (MIT) | `freefall-upstream-20261220` | `307976d87f968b4bf3e6aa1940c431041d6465f7` | 응답/대기/중지 상태 표시, 별도 Android 오버레이와 입력 경로 |

## 이번 자비스 반영

- 음성 답변 뒤 이어말하기 설정 시간 동안 HUD를 유지하고 시간이 끝나면 시스템 세션과 접근성 오버레이를 숨긴다. 다음 호출 때 새 HUD를 연다.
- 백그라운드가 아닐 때 접근성 오버레이가 겹치지 않도록 표시 조건을 공유한다.
- 터치 요청을 완료로 단정하지 않도록 음성 문구를 수정했다.

## 다음 구현 후보

1. 화면 스냅샷에 창 ID·대상 라벨·위치를 붙이고, 터치 직전 다시 확인한다.
2. 한 동작 후 화면 변화 또는 목적 결과를 확인해 성공/실패를 말한다.
3. 사용자가 검토하는 한 단계 미리보기, 즉시 중지, 최대 단계 수와 시간 제한을 둔 반복 작업.
4. 앱별 허용과 민감 동작 승인. 화면 텍스트를 외부 모델에 보내는 기능은 별도 동의로 제어.

Freefall의 비공식 Skydive 프로토콜, Shizuku/ADB 입력 경로와 다른 앱의 API 키 흐름은 현재 자비스의 공식 Android 권한·기존 계정 연결 설계와 맞지 않아 이번 버전에 통합하지 않았다. 실기기 호환성과 별도 기능 결정이 필요하다.
