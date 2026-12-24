"""Local Firebird 2.5 incident knowledge base. Rules classify; they never mutate."""

import re
import sqlite3
from contextlib import closing
from pathlib import Path


RULES = (
    ("TX_LIMIT", r"transactions count exceeded|transaction id overflow|tra_num_exc|implementation limit exceeded", "높음",
     "Firebird 2.5 트랜잭션 번호 한도. 운영 DB를 직접 읽기 전용으로 바꾸지 말고 오프라인 사본의 TX 재설정 복구를 사용하세요."),
    ("INVALID_TRANSACTION_HANDLE", r"invalid transaction handle", "중간",
     "트랜잭션 시작 실패. 다음 트랜잭션 번호와 다른 오류를 함께 확인하며 이 문구만으로 TX 한도를 단정하지 않습니다."),
    ("BAD_CHECKSUM", r"bad checksum|checksum error|checksum.*incorrect", "높음",
     "페이지 체크섬 손상. 일반 백업 후 실패 시 긴급 후보를 만들고 누락 가능성을 확인하세요."),
    ("CORRUPT_PAGE", r"wrong page type|page type unknown|database file appears corrupt|corrupt database|bad page type", "높음",
     "DB 페이지 손상. 운영 원본을 보존하고 오프라인 사본 작업본에서만 추가 복구를 시도하세요."),
    ("TIP_PAGE_LOST", r"wrong page type[\s\S]{0,200}expected\s*3\b|cannot find tip page|transaction inventory page.*corrupt", "높음",
     "거래 상태(TIP) 페이지 손상. 이전 정상 백업이 우선입니다. 확인된 사례와 해시가 일치할 때만 격리 추출을 검토하고 결과를 운영 DB로 사용하지 마세요."),
    ("ORPHAN_BACKVERSION", r"\borphan backversions?\b", "중간",
     "연결되지 않은 이전 레코드 버전이 보고됐습니다. 해당 DB와 테이블을 확인하고 일반 백업·복원 결과를 검사합니다."),
    ("RECORD_ERROR", r"record level errors?\s*[:=]\s*[1-9]|record fragment|damaged record", "높음",
     "레코드 오류가 발견됐습니다. 일부 자료가 누락됐을 수 있습니다."),
    ("DATABASE_PAGE_ERROR", r"database page errors?\s*[:=]\s*[1-9]", "높음",
     "DB 페이지 오류가 발견됐습니다. 종료 코드가 0이어도 물리 오류로 처리합니다."),
    ("BLOB_MISSING", r"blob not found|invalid blob id|blob.*corrupt", "높음",
     "BLOB 데이터 손상 가능성. 일반 백업이 실패하면 과거 백업을 복구 DB로 복원하고 손상된 항목의 손실 범위를 확인하세요."),
    ("INDEX_ERROR", r"index page errors?\s*[:=]\s*[1-9]|index.*corrupt|duplicate values.*index", "중간",
     "인덱스 오류. 복구 FDB 복원에서 인덱스 재생성이 가능한지 확인하세요."),
    ("LIMBO", r"limbo transaction|transaction.*limbo|transactions in limbo", "중간",
     "미결 트랜잭션. 긴급 백업의 -limbo는 해당 거래를 생략할 수 있습니다."),
    ("RESTORE_INDEX", r"activating.*index.*failed|failed.*index|violation of primary or unique key", "높음",
     "복원 중 인덱스 또는 제약조건 생성 실패. 원본과 후보의 중복 데이터 원인을 확인해야 합니다."),
    ("MALFORMED_TEXT", r"malformed string|invalid string length|cannot transliterate character", "중간",
     "문자 인코딩 오류. Firebird 2.5의 FIX_FSS 복원 옵션은 문자셋을 확인한 뒤 별도 후보에서만 사용해야 합니다."),
    ("DB_FORMAT", r"not a valid database|wrong ods|unsupported on-disk structure|database format.*too old", "높음",
     "FDB 형식 또는 Firebird 버전이 맞지 않습니다. 설치 버전과 백업 출처를 확인하세요."),
    ("LOCK_CONFLICT", r"deadlock|lock conflict|object.*in use|database.*in use", "중간",
     "동시 접속 또는 잠금 충돌. POS·전송 프로그램 종료 상태를 확인한 뒤 다시 점검하세요."),
    ("BACKUP_READ", r"gbak:.*(error reading|read error|unexpected end of file)|unexpected end of file", "높음",
     "백업 중 읽기 실패. 원본을 보존하고 디스크 상태와 과거 백업을 확인하세요."),
    ("ATTACH", r"unavailable database|cannot attach|unable to complete network request|connection refused", "중간",
     "먼저 Firebird 서비스·별칭·파일 권한을 확인하세요. 이 문구만으로 DB 손상이라 단정할 수 없습니다."),
    ("SERVER_CONNECTION_LOST", r"connection lost to database|fbserver\.exe.*terminated abnormally", "높음",
     "검사 중 Firebird 연결이 끊겼습니다. 서비스 비정상 종료 여부를 로그로 확인하고 같은 운영 서비스에서 연속 재검사하지 마세요."),
    ("SQL_SYNTAX", r"sql error code\s*=\s*-104|token unknown|column unknown", "낮음",
     "SQL 구문 또는 프로그램과 DB 스키마의 불일치입니다. DB 물리 복구 대상으로 분류하지 않습니다."),
    ("DISK", r"disk full|no space left|i/o error|input/output error|access is denied", "높음",
     "디스크 공간·입출력·권한을 먼저 점검하세요. 복구 작업 전 원본 보존이 필요합니다."),
    ("BACKUP_FORMAT", r"expected backup version|expected backup description record|backup file.*(corrupt|invalid)|gbak:.*wrong backup", "높음",
     "백업 파일 형식·완전성 문제. 백업 생성 버전, 파일 크기와 분할 백업 조각을 확인하세요."),
    ("METADATA_DAMAGE", r"corrupt system table|system table.*corrupt|no table name for data", "높음",
     "메타데이터 손상 가능성. 원본 보존 후 이전 정상 백업과 격리 사본을 조사하세요."),
    ("RESTORE_RECORD_SKIPPED", r"(?:warning\s*[-—:]\s*)?record could not be restored", "높음",
     "복원 과정에서 레코드가 복원되지 않았습니다. 후보를 정상으로 판정하지 말고 누락 범위와 이전 백업을 확인하세요."),
)


def _rules():
    database = Path(__file__).with_name("recovery_knowledge.sqlite")
    if not database.is_file():
        return RULES
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as connection:
        rows = connection.execute(
            "SELECT code,pattern,severity,advice FROM rules ORDER BY priority").fetchall()
    if not rows:
        raise RuntimeError("복구 지식 DB에 오류 규칙이 없습니다.")
    return rows


def classify_log(text, rules=None):
    findings = []
    for code, pattern, severity, advice in (rules if rules is not None else _rules()):
        if re.search(pattern, text, re.IGNORECASE):
            findings.append({"code": code, "severity": severity, "advice": advice})
    if not findings and re.search(r"\berror\b|failed|exception", text, re.IGNORECASE):
        findings.append({"code": "UNCLASSIFIED", "severity": "검토",
                         "advice": "알려진 오류 규칙과 일치하지 않습니다. 전체 로그와 원본 보존 상태를 검토하세요."})
    return findings


def classify_log_file(path):
    """Scan the complete log in bounded overlapping chunks for failure signals."""
    rules = _rules()
    findings = {}
    overlap = ""
    with Path(path).open("r", encoding="cp949", errors="replace") as stream:
        while True:
            chunk = stream.read(65536)
            if not chunk:
                break
            block = overlap + chunk
            for item in classify_log(block, rules):
                findings[item["code"]] = item
            overlap = block[-1024:]
    if len(findings) > 1:
        findings.pop("UNCLASSIFIED", None)
    return list(findings.values())


def recommend_next(findings):
    """Offer the next supported workflow without executing lossy recovery."""
    codes = {item["code"] for item in findings}
    if "TX_LIMIT" in codes:
        return "고급 작업 → TX 번호 한도 복구를 오프라인 FDB 사본에 실행하세요."
    if "TIP_PAGE_LOST" in codes:
        return "TIP 거래 상태를 원본만으로 복원할 수 없습니다. 이전 정상 백업을 확인하고, 정확히 일치하는 사례에 한해 격리 추출을 사용하세요."
    if "SERVER_CONNECTION_LOST" in codes:
        return "Firebird 서비스 상태와 firebird.log를 확인하세요. 서버가 비정상 종료됐다면 별도 격리 환경에서만 재검사하세요."
    if "LOCK_CONFLICT" in codes or "ATTACH" in codes:
        return "POS·전송 프로그램과 Firebird 접속 상태를 확인한 뒤 다시 검사하세요."
    if "DISK" in codes:
        return "저장 공간·디스크 상태·파일 권한을 확인하고 원본을 보존하세요."
    if "RESTORE_RECORD_SKIPPED" in codes:
        return "복원 레코드 누락 경고가 있습니다. 이전 정상 백업과 결과 로그를 대조하세요."
    if codes & {"BAD_CHECKSUM", "CORRUPT_PAGE", "RECORD_ERROR", "DATABASE_PAGE_ERROR", "BLOB_MISSING", "BACKUP_READ"}:
        return "고급 작업의 긴급 복구 또는 기존 백업 복원을 검토하세요. 데이터 누락 가능성을 확인해야 합니다."
    if "RESTORE_INDEX" in codes or "INDEX_ERROR" in codes:
        return "인덱스·제약조건 오류입니다. 이전 백업을 복구 FDB로 복원해 비교하세요."
    if "MALFORMED_TEXT" in codes:
        return "문자셋을 확인한 뒤 별도 복원 옵션을 검토해야 합니다. 임의 문자셋 적용은 중단하세요."
    if "DB_FORMAT" in codes:
        return "FDB와 Firebird 설치 버전이 맞는지 먼저 확인하세요."
    if "SQL_SYNTAX" in codes:
        return "프로그램 SQL과 DB 스키마를 확인하세요. 물리 DB 복구 작업은 필요하지 않을 수 있습니다."
    return "전체 오류 로그와 이전 백업 상태를 확인하세요."
