"""Quarantined extraction for one proven lost-TIP sample, not production repair."""
import hashlib
import json
import shutil
import struct
from pathlib import Path

from .recovery_core import (RecoveryEngine, RecoveryError, _same_file, _write_json,
                           create_dated_result_folder, discover_install, ensure_output_safe)

KNOWN_SHA256 = "807c840a91f5e229fc84cd4c143d74cec3fa17871e86cf63ab3c962630a3b711"
PAGE_SIZE = 16384
DAMAGED_PAGE = 2820
PREVIOUS_TIP_PAGE = 2818


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_quarantined_copy(source, working):
    """Accept only the exact archived specimen and verify its TIP chain."""
    source = Path(source).resolve()
    working = Path(working)
    if file_sha256(source) != KNOWN_SHA256:
        raise RecoveryError("이 방법은 확인된 '손상 MPOS_SVR' 사본에만 적용됩니다. 파일 해시가 다릅니다.")
    if working.exists():
        raise RecoveryError("이미 작업 파일이 있어 덮어쓰지 않습니다.")
    shutil.copy2(str(source), str(working))
    if file_sha256(working) != KNOWN_SHA256:
        raise RecoveryError("작업본 복사 검증에 실패했습니다.")
    with working.open("r+b") as stream:
        stream.seek(DAMAGED_PAGE * PAGE_SIZE)
        damaged = stream.read(PAGE_SIZE)
        stream.seek(PREVIOUS_TIP_PAGE * PAGE_SIZE)
        previous = stream.read(20)
        if len(damaged) != PAGE_SIZE or damaged[0] != 36 or \
                previous[0] != 3 or struct.unpack_from("<I", previous, 16)[0] != DAMAGED_PAGE:
            raise RecoveryError("검증된 TIP 페이지 구조와 달라 작업을 중단했습니다.")
        synthetic = struct.pack("<BBHIIII", 3, 0, 12345, 0, 0, 0, 0) + \
            b"\xff" * (PAGE_SIZE - 20)
        stream.seek(DAMAGED_PAGE * PAGE_SIZE)
        stream.write(synthetic)
    if file_sha256(source) != KNOWN_SHA256:
        raise RecoveryError("원본 사본의 해시가 변경됐습니다. 작업을 중단했습니다.")


def salvage_known_tip(source, output_root, notify=None):
    """Create an isolated *unverified* extraction candidate; never replace live DB."""
    source = Path(source).resolve()
    if not source.is_file() or source.suffix.lower() != ".fdb":
        raise RecoveryError("손상 FDB 사본을 선택하세요.")
    live_db, _ = discover_install()
    if _same_file(source, live_db) or source.parent == live_db.parent:
        raise RecoveryError("운영 DB 또는 데이터 폴더의 파일에는 격리 추출을 실행할 수 없습니다.")
    output = ensure_output_safe(output_root, live_db)
    ensure_output_safe(output, source)
    if file_sha256(source) != KNOWN_SHA256:
        raise RecoveryError("확인된 손상 사본과 해시가 달라 격리 추출을 실행하지 않습니다.")
    root = create_dated_result_folder(output)
    working = root / "Log" / "quarantined_working.FDB"
    build_quarantined_copy(source, working)
    engine = RecoveryEngine(output, notify=notify, source_db=working)
    result = engine.auto_recover(session_folder=root)
    if result["state"] not in ("CANDIDATE_REVIEW_REQUIRED", "HEALTHY_DB_REBUILT"):
        raise RecoveryError("격리 추출 후보의 물리 검사 또는 구조 검사가 통과하지 못했습니다.")
    result["state"] = "FORENSIC_CANDIDATE_UNVERIFIED"
    result["original_source"] = str(source)
    result["source_sha256"] = KNOWN_SHA256
    result["synthetic_tip_page"] = DAMAGED_PAGE
    result["transaction_assumption"] = "손실된 TIP 페이지의 거래 상태를 모두 커밋으로 가정함"
    result["data_loss_risk"] = "실제 커밋·취소 상태는 알 수 없음. 취소 거래가 되살아나거나 최근 거래가 잘못 표시될 수 있음."
    result["recommendation"] = "운영 DB로 자동·수동 교체하지 말고 거래 건수·금액·영수증을 외부 장부와 대조한 뒤 필요한 자료만 추출하세요."
    _write_json(result["report_path"], {k: v for k, v in result.items() if k != "report_path"})
    return result
