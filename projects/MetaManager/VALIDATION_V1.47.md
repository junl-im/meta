# MetaManager v1.47 검증

- `python -m py_compile MetaManager_v1.47.py` 통과.
- `tests/test_sales_date_force.py` 통과: 지정 날짜 강제변경 재번호(연결 테이블·OS_ORDER_H PRE_SEQ 포함), 충돌 없을 때 무변경, 다중 자동보정 조회 범위가 대상 날짜를 포함할 때 충돌 감지.
- 실제 운영 DB와 Windows EXE 빌드는 이 환경(리눅스)에서 실행하지 않았습니다. `BUILD_EXE.bat` / `BUILD_WIN7.bat`로 빌드 후 DB 사본에서 먼저 확인하세요.
