"""Firebird 2.5 recovery workflow. Never mend or restore over the live DB."""

import datetime
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from .recovery_rules import classify_log, classify_log_file, recommend_next
from .incident_safety import known_server_crash_sample
from .incident_knowledge import load_auto_policies
from .backup_audit import compare_counts


ALIAS = "MPOS_SVR"
USER = "SYSDBA"
PASSWORD = "masterkey"
MIN_BACKUP_BYTES = 1024


class RecoveryError(RuntimeError):
    pass


def discover_install():
    for base in (Path(r"C:\Program Files (x86)\Firebird\Firebird_2_5"),
                 Path(r"C:\Program Files\Firebird\Firebird_2_5")):
        conf = base / "aliases.conf"
        if not conf.is_file():
            continue
        for encoding in ("utf-8-sig", "cp949", "cp1252"):
            try:
                lines = conf.read_text(encoding=encoding).splitlines()
                break
            except UnicodeError:
                continue
        else:
            raise RecoveryError("aliases.conf 인코딩을 읽을 수 없습니다.")
        for line in lines:
            raw = line.strip()
            if not raw or raw.startswith(("#", ";")) or "=" not in raw:
                continue
            key, value = raw.split("=", 1)
            if key.strip().upper() != ALIAS:
                continue
            value = value.strip().strip('"').strip("'")
            for marker in (" #", " ;", "\t#", "\t;"):
                value = value.split(marker, 1)[0].strip()
            db = Path(os.path.expandvars(value))
            if not db.is_absolute():
                db = base / db
            if not db.is_file():
                raise RecoveryError("MPOS_SVR DB 파일이 없습니다: {}".format(db))
            tools = {name: base / "bin" / (name + ".exe")
                     for name in ("gfix", "gbak", "isql", "gstat")}
            for name, path in tools.items():
                if not path.is_file():
                    raise RecoveryError("Firebird 2.5 {}.exe가 없습니다.".format(name))
            return db.resolve(), tools
    raise RecoveryError("Firebird 2.5 aliases.conf에서 MPOS_SVR을 찾지 못했습니다.")


def _same_file(a, b):
    try:
        if os.path.samefile(str(a), str(b)):
            return True
    except OSError:
        pass
    return os.path.normcase(os.path.abspath(str(a))) == os.path.normcase(os.path.abspath(str(b)))


def ensure_output_safe(output_root, live_db):
    root = Path(output_root).resolve()
    if _same_file(root, live_db) or _same_file(root, live_db.parent):
        raise RecoveryError("결과 폴더는 운영 DB 파일 및 데이터 폴더와 달라야 합니다.")
    if str(root).lower().startswith(str(live_db.parent.resolve()).lower() + os.sep.lower()):
        raise RecoveryError("결과 폴더를 운영 DB 데이터 폴더 밖으로 지정하세요.")
    root.mkdir(parents=True, exist_ok=True)
    return root


def create_dated_result_folder(output_root):
    root = Path(output_root)
    date_name = datetime.datetime.now().strftime("%Y_%m_%d")
    for number in range(1, 10000):
        folder = root / (date_name if number == 1 else
                         "{}_{:02d}".format(date_name, number))
        try:
            folder.mkdir()
            (folder / "Log").mkdir()
            return folder
        except FileExistsError:
            continue
    raise RecoveryError("해당 날짜의 결과 폴더 번호를 모두 사용했습니다.")


def copy_exclusive_snapshot(source, destination):
    """Copy while holding an exclusive Windows file handle; never copy an active DB."""
    if os.name != "nt":
        raise RecoveryError("DB 사본 생성은 Windows에서만 지원합니다.")
    import ctypes
    import msvcrt
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    handle = create(str(source), 0x80000000, 0, None, 3, 0x08000000, None)
    if handle == wintypes.HANDLE(-1).value:
        raise RecoveryError("DB를 단독으로 열 수 없습니다. 모든 MPOS 연결을 종료하고 Firebird에서 DB 연결을 해제한 뒤 다시 시도하세요. (Windows 오류 {})".format(ctypes.get_last_error()))
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except Exception:
        kernel.CloseHandle(handle)
        raise
    with os.fdopen(fd, "rb") as src, open(destination, "xb") as dst:
        shutil.copyfileobj(src, dst, 1024 * 1024)
    if Path(source).stat().st_size != Path(destination).stat().st_size:
        raise RecoveryError("DB 작업본 복사 크기가 다릅니다.")


def _run(executable, args, log_path, timeout=1800):
    """No shell and no password in command line or log."""
    env = dict(os.environ)
    env["ISC_USER"] = USER
    env["ISC_PASSWORD"] = PASSWORD
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    with open(log_path, "wb") as log:
        try:
            result = subprocess.run([str(executable)] + [str(x) for x in args],
                                    stdout=log, stderr=subprocess.STDOUT,
                                    env=env, timeout=timeout, creationflags=flags,
                                    check=False)
            return result.returncode
        except subprocess.TimeoutExpired:
            log.write(b"\nTIMEOUT: operation exceeded 30 minutes\n")
            raise RecoveryError("Firebird 도구 실행 시간이 30분을 초과했습니다. 로그를 확인하세요.")
        except OSError as exc:
            raise RecoveryError("Firebird 도구를 실행할 수 없습니다: {}".format(exc))


def _log_excerpt(path, limit=3000):
    with Path(path).open("rb") as stream:
        stream.seek(0, os.SEEK_END)
        stream.seek(max(0, stream.tell() - limit))
        data = stream.read(limit)
    for encoding in ("cp949", "utf-8", "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeError:
            continue
    return data.decode("cp949", errors="replace")


def validation_errors(code, log_text):
    """gfix may return zero while reporting nonzero validation error counts."""
    if code != 0:
        return True
    patterns = (r"Number of [^\r\n:]+ errors?\s*:\s*([0-9]+)",)
    for pattern in patterns:
        if any(int(value) > 0 for value in re.findall(pattern, log_text, re.IGNORECASE)):
            return True
    return bool(re.search(r"database file appears corrupt|bad checksum|checksum error|wrong page type",
                          log_text, re.IGNORECASE))


def validation_log_errors(code, log_path):
    """Check the entire validation log, including errors before the displayed excerpt."""
    if code != 0:
        return True
    with Path(log_path).open("rb") as stream:
        for line in stream:
            if validation_errors(0, line.decode("cp949", errors="replace")):
                return True
    return False


def restore_record_skipped(log_path):
    """Scan the complete gbak log without loading large restore output into memory."""
    with Path(log_path).open("rb") as stream:
        return any(b"record could not be restored" in line.lower() for line in stream)


def emergency_fallback_reason(failed_report, diagnosis):
    """Allow one automatic read-only backup retry only for recognized corruption."""
    if failed_report.get("state") != "FAILED":
        return None
    steps = failed_report.get("steps", [])
    if not steps:
        return None
    failed_codes = {item["code"] for item in failed_report.get("findings", [])}
    all_codes = failed_codes | {item["code"] for item in diagnosis.get("findings", [])}
    if diagnosis.get("transaction_limit_warning"):
        return None
    for policy in load_auto_policies():
        if policy["action"] != "emergency_backup":
            continue
        if steps[-1].get("name") != policy["required_failed_step"]:
            continue
        if all_codes & set(policy["block_codes"]):
            continue
        if failed_codes & set(policy["trigger_codes"]):
            return policy
    return None


def decide_backup_failure(failed_report, diagnosis):
    """Select a bounded retry using the failed step and corroborating evidence."""
    steps = failed_report.get("steps", [])
    failed_codes = {x["code"] for x in failed_report.get("findings", [])}
    diagnosis_codes = {x["code"] for x in diagnosis.get("findings", [])}
    all_codes = failed_codes | diagnosis_codes
    blockers = {"DISK", "ATTACH", "SERVER_CONNECTION_LOST", "DB_FORMAT", "LOCK_CONFLICT", "TIP_PAGE_LOST"}
    evidence = {"failed_step": steps[-1].get("name") if steps else None,
                "failed_codes": sorted(failed_codes), "diagnosis_codes": sorted(diagnosis_codes),
                "next_transaction": diagnosis.get("next_transaction"),
                "blockers": sorted(all_codes & blockers)}
    if failed_report.get("state") != "FAILED" or not steps or steps[-1].get("name") != "gbak_backup":
        return {"action": "stop", "reason": "일반 백업 단계의 실패가 확인되지 않았습니다.", "evidence": evidence}
    if steps[-1].get("return_code") in (None, 0) or steps[-1].get("error"):
        return {"action": "stop", "reason": "백업 종료 상태가 불명확해 자동 재시도를 중단했습니다.", "evidence": evidence}
    if evidence["blockers"]:
        return {"action": "stop", "reason": "별도 확인이 필요한 오류가 함께 발견됐습니다.", "evidence": evidence}
    next_tx = diagnosis.get("next_transaction")
    exhausted = isinstance(next_tx, int) and next_tx >= 2147483000
    tx_error = "TX_LIMIT" in failed_codes
    tx_corroborated = ("INVALID_TRANSACTION_HANDLE" in failed_codes and
                       (exhausted or "TX_LIMIT" in diagnosis_codes))
    if tx_error or tx_corroborated:
        return {"action": "tx_reset", "reason": "백업 실패와 TX 한도 징후가 함께 확인됐습니다.", "evidence": evidence}
    policy = emergency_fallback_reason(failed_report, diagnosis)
    if policy:
        return {"action": "emergency", "reason": policy["reason"], "policy_code": policy["code"], "evidence": evidence}
    return {"action": "stop", "reason": "확인된 증거로 자동 복구 경로를 선택할 수 없습니다.", "evidence": evidence}


def _write_json(path, payload):
    pending = Path(str(path) + ".pending")
    with pending.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(str(pending), str(path))


class RecoveryEngine:
    def __init__(self, output_root, notify=None, source_db=None):
        self.live_db, self.tools = discover_install()
        self.output_root = ensure_output_safe(output_root, self.live_db)
        self.source_db = Path(source_db).resolve() if source_db else self.live_db
        if not self.source_db.is_file() or self.source_db.suffix.lower() != ".fdb":
            raise RecoveryError("검사할 Firebird FDB 파일을 선택하세요.")
        if not _same_file(self.source_db, self.live_db) and known_server_crash_sample(self.source_db):
            raise RecoveryError("이 사본은 검사 중 Firebird Server가 비정상 종료된 사례입니다. "
                                "운영 Firebird 서비스에 연결하지 말고 별도 격리 환경에서 분석하세요.")
        if not _same_file(self.source_db, self.live_db):
            ensure_output_safe(output_root, self.source_db)
        self.source_identifier = ALIAS if _same_file(self.source_db, self.live_db) else str(self.source_db)
        self.notify = notify or (lambda message: None)

    def _session(self, mode, folder=None):
        now = datetime.datetime.now()
        stamp = now.strftime("%Y%m%d_%H%M%S")
        if folder is None:
            folder = create_dated_result_folder(self.output_root)
        else:
            folder = Path(folder)
            if folder.parent != self.output_root or not folder.is_dir():
                raise RecoveryError("기존 결과 폴더가 올바르지 않습니다.")
            (folder / "Log").mkdir(exist_ok=True)
        report = {"mode": mode, "state": "STARTED", "started_at": stamp,
                  "live_db": str(self.live_db), "source_db": str(self.source_db),
                  "run_dir": str(folder),
                  "steps": []}
        return folder, report

    def _step(self, folder, report, label, executable, args):
        path = folder / "Log" / ("{:02d}_{}.log".format(len(report["steps"]) + 1, label))
        self.notify(label + " 실행 중…")
        try:
            code = _run(executable, args, path)
        except Exception as exc:
            report["steps"].append({"name": label, "log": str(path),
                                    "error": str(exc)})
            raise
        report["steps"].append({"name": label, "log": str(path),
                                "return_code": code})
        self.notify("{} 종료 코드 {}".format(label, code))
        return code, path

    def _finish(self, folder, report, state, error=None):
        report["state"] = state
        report["finished_at"] = datetime.datetime.now().isoformat(timespec="seconds")
        if error:
            report["error"] = str(error)
        findings = {}
        for step in report["steps"]:
            log = Path(step["log"])
            if log.is_file():
                for finding in classify_log_file(log):
                    findings[finding["code"]] = finding
        if report.get("restore_record_warning"):
            for finding in classify_log("record could not be restored"):
                findings[finding["code"]] = finding
        report["findings"] = list(findings.values())
        report["recommendation"] = (
            recommend_next(report["findings"]) if report["findings"] else
            "복구 DB 생성을 완료했습니다." if state == "CANDIDATE_REVIEW_REQUIRED" else
            "점검 로그를 확인하세요."
        )
        path = folder / "Log" / "recovery_report.json"
        _write_json(path, report)
        report["report_path"] = str(path)
        return report

    def _schema_check(self, folder, report, database):
        """Compare MPOS critical metadata only; no user table records are read."""
        query = folder / "Log" / "schema_check.sql"
        output = folder / "Log" / "schema_check.out"
        query.write_text(
            "SET LIST ON;\n"
            "SELECT TRIM(R.RDB$RELATION_NAME) AS TABLE_NAME, "
            "TRIM(F.RDB$FIELD_NAME) AS COLUMN_NAME "
            "FROM RDB$RELATIONS R JOIN RDB$RELATION_FIELDS F "
            "ON F.RDB$RELATION_NAME = R.RDB$RELATION_NAME "
            "WHERE COALESCE(R.RDB$SYSTEM_FLAG, 0) = 0 "
            "AND R.RDB$VIEW_BLR IS NULL "
            "ORDER BY R.RDB$RELATION_NAME, F.RDB$FIELD_POSITION;\nQUIT;\n",
            encoding="ascii")
        try:
            code, _ = self._step(folder, report, "isql_schema", self.tools["isql"],
                                 [database, "-bail", "-i", query, "-o", output])
        except Exception as exc:
            return {"state": "UNAVAILABLE", "reason": str(exc)[:300]}
        if code != 0 or not output.is_file():
            return {"state": "UNAVAILABLE", "reason": "isql 구조 조회 실패"}
        output_text = output.read_text(encoding="cp949", errors="replace")
        if re.search(r"Statement failed|Dynamic SQL Error|SQLCODE|I/O error",
                     output_text, re.IGNORECASE):
            return {"state": "UNAVAILABLE", "reason": "isql 구조 조회 중 오류 발생"}
        found = {}
        table = None
        for line in output_text.splitlines():
            if line.startswith("TABLE_NAME"):
                table = line[len("TABLE_NAME"):].strip()
                found.setdefault(table, set())
            elif line.startswith("COLUMN_NAME") and table:
                found[table].add(line[len("COLUMN_NAME"):].strip())
        if not found:
            return {"state": "UNAVAILABLE", "reason": "isql 출력에서 테이블을 읽지 못함"}
        reference = json.loads(Path(__file__).with_name("schema_reference.json").read_text(
            encoding="utf-8"))["tables"]
        critical = ("OS_MASTER", "OS_PAY", "OS_ORDER", "OS_ORDER_H", "OS_TRANS")
        missing = {name: sorted(set(reference[name]) - found.get(name, set()))
                   for name in critical if name in reference}
        missing = {name: columns for name, columns in missing.items() if columns}
        return {"state": "CRITICAL_SCHEMA_MISMATCH" if missing else "CRITICAL_SCHEMA_MATCH",
                "reference_table_count": len(reference), "candidate_table_count": len(found),
                "missing_critical_columns": missing,
                "note": "참조 DB 버전 차이로 비핵심 테이블은 자동 판정하지 않음"}

    def _smoke_check(self, folder, report, database):
        """Read one row from each core table in the restored candidate only."""
        tables = ("OS_MASTER", "OS_PAY", "OS_ORDER", "OS_ORDER_H", "OS_TRANS")
        query = folder / "Log" / "readability_check.sql"
        output = folder / "Log" / "readability_check.out"
        query.write_text("SET TRANSACTION READ ONLY;\n" +
                         "".join("SELECT FIRST 1 1 FROM {};\n".format(name)
                                 for name in tables) +
                         "SELECT 'MPOS_SMOKE_OK' FROM RDB$DATABASE;\nROLLBACK;\nQUIT;\n",
                         encoding="ascii")
        try:
            code, log = self._step(folder, report, "isql_readability", self.tools["isql"],
                                   [database, "-bail", "-i", query, "-o", output])
        except Exception as exc:
            return {"state": "UNAVAILABLE", "reason": str(exc)[:300]}
        if not output.is_file():
            return {"state": "UNAVAILABLE", "reason": "isql 결과 파일이 없습니다"}
        combined = _log_excerpt(log, 100000)
        combined += "\n" + output.read_text(encoding="cp949", errors="replace")[-100000:]
        if code != 0 or re.search(r"Statement failed|Dynamic SQL Error|SQLCODE|I/O error",
                                  combined, re.IGNORECASE):
            return {"state": "UNAVAILABLE", "reason": "핵심 테이블 읽기 실패"}
        if "MPOS_SMOKE_OK" not in combined:
            return {"state": "UNAVAILABLE", "reason": "읽기 검사 완료 표식이 없습니다"}
        return {"state": "READABLE", "tables": list(tables),
                "limit": "첫 행 접근만 검사하며 POS 전체 기능은 검증하지 않음"}

    def _ensure_restored_writable(self, folder, report, restored):
        """Only modify the separately restored DB, then verify its header."""
        code, log = self._step(folder, report, "gfix_restored_read_write", self.tools["gfix"],
                               ["-mode", "read_write", restored])
        if code != 0:
            raise RecoveryError("복원 DB 읽기/쓰기 전환 실패. " + _log_excerpt(log, 700))
        code, log = self._step(folder, report, "gstat_restored_header", self.tools["gstat"],
                               ["-h", restored])
        header = _log_excerpt(log, 20000)
        match = re.search(r"^\s*Attributes\s*[:=]?\s*([^\r\n]*)", header, re.IGNORECASE | re.MULTILINE)
        if code != 0 or not match:
            raise RecoveryError("복원 DB 읽기/쓰기 상태를 확인하지 못했습니다. " + _log_excerpt(log, 700))
        if re.search(r"\bread[ _-]?only\b", match.group(1), re.IGNORECASE):
            raise RecoveryError("복원 DB가 읽기 전용 상태입니다. 로그를 확인하세요.")
        report["restored_access_mode"] = "READ_WRITE"

    def diagnose(self, session_folder=None):
        folder, report = self._session("read_only_diagnosis", session_folder)
        try:
            try:
                gstat_code, gstat_log = self._step(folder, report, "gstat_header", self.tools["gstat"],
                                                   ["-h", self.source_identifier])
                if gstat_code == 0:
                    match = re.search(r"Next transaction\s*[:=]?\s*(\d+)",
                                      _log_excerpt(gstat_log, 20000), re.IGNORECASE)
                    if match:
                        report["next_transaction"] = int(match.group(1))
                        report["transaction_limit_warning"] = int(match.group(1)) >= 2000000000
            except Exception as exc:
                report["gstat_header_error"] = str(exc)[:300]
            code, log = self._step(folder, report, "gfix_validate", self.tools["gfix"],
                                   ["-validate", "-full", "-no_update", self.source_identifier])
            report["validation_excerpt"] = _log_excerpt(log)
            state = "VALIDATION_ERRORS_REVIEW_LOG" if validation_log_errors(code, log) else "DIAGNOSTIC_COMPLETE_REVIEW_LOG"
            if report.get("transaction_limit_warning") and not validation_log_errors(code, log):
                state = "TX_LIMIT_NEAR_OR_EXCEEDED"
            return self._finish(folder, report, state)
        except Exception as exc:
            self._finish(folder, report, "FAILED", exc)
            raise RecoveryError("점검 실패: {}\n결과 폴더: {}".format(exc, folder))

    def recover(self, emergency=False, session_folder=None):
        """Logical backup of live alias, restore to a new file, validate read-only."""
        folder, report = self._session("emergency_logical_recovery" if emergency else
                                       "normal_logical_recovery", session_folder)
        backup = folder / "MPOS_SVR.fbk"
        restored = folder / "MPOS_SVR_RESTORE.FDB"
        report["backup"] = str(backup)
        report["restored_db"] = str(restored)
        try:
            args = ["-backup", "-verbose", "-garbage_collect"]
            if emergency:
                args += ["-ignore", "-limbo"]
            args += [self.source_identifier, backup]
            code, log = self._step(folder, report, "gbak_backup", self.tools["gbak"], args)
            if code != 0 or not backup.is_file() or backup.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("백업 실패 또는 크기 이상. 복원은 시작하지 않았습니다. " +
                                    _log_excerpt(log, 700))
            backup_log = log
            code, log = self._step(folder, report, "gbak_restore", self.tools["gbak"],
                                   ["-create_database", "-verbose", backup, restored])
            if code != 0 or not restored.is_file() or restored.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("복구 DB 복원에 실패했습니다. " + _log_excerpt(log, 700))
            report["row_count_audit"] = compare_counts(backup_log, log)
            report["restore_record_warning"] = restore_record_skipped(log)
            self._ensure_restored_writable(folder, report, restored)
            code, log = self._step(folder, report, "gfix_restored_validate", self.tools["gfix"],
                                   ["-validate", "-full", "-no_update", restored])
            report["validation_excerpt"] = _log_excerpt(log)
            report["schema_check"] = self._schema_check(folder, report, restored)
            report["readability_check"] = self._smoke_check(folder, report, restored)
            state = "RESTORED_VALIDATION_ERRORS" if validation_log_errors(code, log) else "CANDIDATE_REVIEW_REQUIRED"
            if report["row_count_audit"]["state"] == "MISMATCH":
                state = "RESTORED_ROW_COUNT_MISMATCH"
            if report["schema_check"]["state"] == "CRITICAL_SCHEMA_MISMATCH":
                state = "RESTORED_SCHEMA_MISMATCH"
            if report["schema_check"]["state"] == "UNAVAILABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_SCHEMA_UNVERIFIED"
            if report["readability_check"]["state"] != "READABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_READABILITY_UNVERIFIED"
            if report["restore_record_warning"]:
                state = "RESTORED_RECORD_WARNING"
            if emergency:
                report["data_loss_risk"] = "-ignore/-limbo 백업은 손상 데이터나 미결 트랜잭션을 생략할 수 있음"
            return self._finish(folder, report, state)
        except Exception as exc:
            finished = self._finish(folder, report, "FAILED", exc)
            raise RecoveryError("복구 후보 생성 실패: {}\n다음 단계: {}\n결과 폴더: {}".format(
                exc, finished["recommendation"], folder))

    def auto_recover(self, session_folder=None):
        """One-click path: diagnose, then normal backup and separate restore."""
        try:
            diagnosis = self.diagnose(session_folder=session_folder)
            diagnosis_summary = {"state": diagnosis["state"],
                                 "report_path": diagnosis["report_path"],
                                 "next_transaction": diagnosis.get("next_transaction"),
                                 "transaction_limit_warning": diagnosis.get("transaction_limit_warning", False),
                                 "findings": diagnosis.get("findings", [])}
        except RecoveryError as exc:
            diagnosis_summary = {"state": "DIAGNOSIS_FAILED", "error": str(exc)}
        if diagnosis_summary["state"] == "DIAGNOSIS_FAILED":
            raise RecoveryError("진단 실행에 실패해 자동 복구를 중단했습니다. " +
                                diagnosis_summary["error"])
        if any(item["code"] in ("SERVER_CONNECTION_LOST", "ATTACH") for item in
               diagnosis_summary.get("findings", [])):
            raise RecoveryError("진단 중 DB 연결 문제가 발생해 자동 복구를 중단했습니다. "
                                "Firebird 서비스와 로그를 확인하세요.\n진단 보고서: " +
                                diagnosis_summary.get("report_path", ""))
        session_folder = Path(diagnosis["run_dir"])
        diagnosis_report = session_folder / "Log" / "diagnosis_report.json"
        shutil.copy2(diagnosis["report_path"], diagnosis_report)
        diagnosis_summary["report_path"] = str(diagnosis_report)
        self.notify("일반 백업과 복구 DB 복원 시작…")
        try:
            result = self.recover(False, session_folder=session_folder)
        except RecoveryError as exc:
            failed_path = session_folder / "Log" / "recovery_report.json"
            failed_report = json.loads(failed_path.read_text(encoding="utf-8")) if failed_path.is_file() else {}
            decision = decide_backup_failure(failed_report, diagnosis_summary)
            failed_report["automatic_decision"] = decision
            if failed_path.is_file():
                _write_json(failed_path, failed_report)
            self.notify("자동 판단: " + decision["reason"])
            if decision["action"] == "tx_reset":
                self.notify("TX 작업본에서 자동 복구합니다…")
                try:
                    result = self.tx_reset_offline_copy(self.source_db)
                except RecoveryError as tx_error:
                    raise RecoveryError(str(exc) + "\n자동 TX 복구 실패: " + str(tx_error) +
                                        "\n진단 보고서: " + diagnosis_summary.get("report_path", ""))
                result["automatic_fallback"] = {"mode": "tx_reset", "reason": decision["reason"],
                                                "normal_attempt_report": str(failed_path), "decision": decision}
            elif decision["action"] == "emergency":
                try:
                    result = self.recover(True)
                except RecoveryError as fallback_error:
                    raise RecoveryError("일반 백업과 긴급 백업이 모두 실패했습니다.\n"
                                        "일반 경로: {}\n긴급 경로: {}".format(
                                            failed_path, fallback_error))
                result["automatic_fallback"] = {"mode": "emergency", "policy_code": decision["policy_code"],
                                                "reason": decision["reason"],
                                                "normal_attempt_report": str(failed_path), "decision": decision}
            else:
                raise RecoveryError(str(exc) + "\n자동 판단: " + decision["reason"] +
                                    "\n보고서: " + str(failed_path))
        result["diagnosis"] = diagnosis_summary
        if diagnosis_summary["state"] == "VALIDATION_ERRORS_REVIEW_LOG":
            result["source_validation_warning"] = (
                "원본 DB에서 물리 오류가 발견됐습니다. 일부 자료가 누락됐을 수 있습니다.")
            result["recommendation"] = result["source_validation_warning"]
        if result.get("restored_db"):
            source_bytes = self.source_db.stat().st_size
            restored_bytes = Path(result["restored_db"]).stat().st_size
            result["size_comparison"] = {
                "source_bytes": source_bytes,
                "restored_bytes": restored_bytes,
                "difference_bytes": source_bytes - restored_bytes}
        if (diagnosis_summary["state"] == "DIAGNOSTIC_COMPLETE_REVIEW_LOG"
                and diagnosis_summary.get("next_transaction") is not None
                and not diagnosis_summary.get("findings")
                and result["state"] == "CANDIDATE_REVIEW_REQUIRED"
                and not result.get("automatic_fallback")
                and result.get("row_count_audit", {}).get("state") == "COUNTS_MATCH"
                and result.get("schema_check", {}).get("state") == "CRITICAL_SCHEMA_MATCH"
                and result.get("readability_check", {}).get("state") == "READABLE"
                and not result.get("restore_record_warning")):
            result["state"] = "HEALTHY_DB_REBUILT"
            result["recommendation"] = "원본 DB에서 물리 오류가 검출되지 않았고 별도 DB를 재구성했습니다."
        _write_json(result["report_path"], {k: v for k, v in result.items()
                                            if k != "report_path"})
        return result

    def restore_existing_backup(self, backup_source):
        """A prior .gbk/.fbk can be used when the current database cannot be read."""
        source = Path(backup_source).resolve()
        if not source.is_file() or source.suffix.lower() not in (".gbk", ".fbk"):
            raise RecoveryError("기존 gbak 백업(.gbk/.fbk)을 선택하세요.")
        if source.stat().st_size <= MIN_BACKUP_BYTES:
            raise RecoveryError("선택한 백업 파일이 너무 작습니다.")
        folder, report = self._session("restore_prior_backup")
        backup_copy = folder / "MPOS_SVR.fbk"
        restored = folder / "MPOS_SVR_RESTORE.FDB"
        report.update(backup_source=str(source), backup_bytes=source.stat().st_size,
                      backup=str(backup_copy),
                      backup_modified_at=datetime.datetime.fromtimestamp(
                          source.stat().st_mtime).isoformat(timespec="seconds"),
                      restored_db=str(restored),
                      data_loss_risk="백업 시점 이후 거래는 이 후보에 포함되지 않음")
        try:
            shutil.copy2(str(source), str(backup_copy))
            if backup_copy.stat().st_size != source.stat().st_size:
                raise RecoveryError("기존 백업 복사 크기가 원본과 다릅니다.")
            code, log = self._step(folder, report, "gbak_prior_restore", self.tools["gbak"],
                                   ["-create_database", "-verbose", backup_copy, restored])
            if code != 0 or not restored.is_file() or restored.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("기존 백업 복원 실패. " + _log_excerpt(log, 700))
            report["restore_record_warning"] = restore_record_skipped(log)
            self._ensure_restored_writable(folder, report, restored)
            code, log = self._step(folder, report, "gfix_restored_validate", self.tools["gfix"],
                                   ["-validate", "-full", "-no_update", restored])
            report["validation_excerpt"] = _log_excerpt(log)
            report["schema_check"] = self._schema_check(folder, report, restored)
            report["readability_check"] = self._smoke_check(folder, report, restored)
            state = "RESTORED_VALIDATION_ERRORS" if validation_log_errors(code, log) else "CANDIDATE_REVIEW_REQUIRED"
            if report["schema_check"]["state"] == "CRITICAL_SCHEMA_MISMATCH":
                state = "RESTORED_SCHEMA_MISMATCH"
            if report["schema_check"]["state"] == "UNAVAILABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_SCHEMA_UNVERIFIED"
            if report["readability_check"]["state"] != "READABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_READABILITY_UNVERIFIED"
            if report["restore_record_warning"]:
                state = "RESTORED_RECORD_WARNING"
            return self._finish(folder, report, state)
        except Exception as exc:
            self._finish(folder, report, "FAILED", exc)
            raise RecoveryError("기존 백업 복원 실패: {}\n결과 폴더: {}".format(exc, folder))

    def mend_offline_copy(self, offline_source):
        """Mend only a second working copy of a user-supplied offline snapshot."""
        source = Path(offline_source).resolve()
        if not source.is_file() or source.suffix.lower() != ".fdb":
            raise RecoveryError("오프라인 FDB 사본 파일을 선택하세요.")
        if source.stat().st_size <= MIN_BACKUP_BYTES:
            raise RecoveryError("선택한 FDB 사본의 크기가 너무 작습니다.")
        folder, report = self._session("offline_copy_mend")
        working = folder / "Log" / "working_copy.FDB"
        backup = folder / "MPOS_SVR.fbk"
        restored = folder / "MPOS_SVR_RESTORE.FDB"
        report.update(offline_source=str(source), working_copy=str(working),
                      backup=str(backup), restored_db=str(restored))
        try:
            self.notify("오프라인 사본을 작업 폴더로 복사 중…")
            copy_exclusive_snapshot(source, working)
            if working.stat().st_size != source.stat().st_size:
                raise RecoveryError("작업본 복사 크기가 원본 사본과 다릅니다.")
            code, log = self._step(folder, report, "gfix_mend_working_copy", self.tools["gfix"],
                                   ["-mend", "-full", "-ignore", working])
            if code != 0:
                raise RecoveryError("작업본 mend 실패. " + _log_excerpt(log, 700))
            code, log = self._step(folder, report, "gbak_mended_backup", self.tools["gbak"],
                                   ["-backup", "-verbose", "-garbage_collect", "-ignore", "-limbo",
                                    working, backup])
            if code != 0 or not backup.is_file() or backup.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("mend 후 백업 실패. " + _log_excerpt(log, 700))
            backup_log = log
            code, log = self._step(folder, report, "gbak_mended_restore", self.tools["gbak"],
                                   ["-create_database", "-verbose", backup, restored])
            if code != 0 or not restored.is_file() or restored.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("mend 후 복구 DB 복원 실패. " + _log_excerpt(log, 700))
            report["row_count_audit"] = compare_counts(backup_log, log)
            report["restore_record_warning"] = restore_record_skipped(log)
            self._ensure_restored_writable(folder, report, restored)
            code, log = self._step(folder, report, "gfix_restored_validate", self.tools["gfix"],
                                   ["-validate", "-full", "-no_update", restored])
            report["validation_excerpt"] = _log_excerpt(log)
            report["schema_check"] = self._schema_check(folder, report, restored)
            report["readability_check"] = self._smoke_check(folder, report, restored)
            report["data_loss_risk"] = "mend/-ignore/-limbo 복구 후보는 일부 데이터가 누락될 수 있음"
            state = "RESTORED_VALIDATION_ERRORS" if validation_log_errors(code, log) else "CANDIDATE_REVIEW_REQUIRED"
            if report["row_count_audit"]["state"] == "MISMATCH":
                state = "RESTORED_ROW_COUNT_MISMATCH"
            if report["schema_check"]["state"] == "CRITICAL_SCHEMA_MISMATCH":
                state = "RESTORED_SCHEMA_MISMATCH"
            if report["schema_check"]["state"] == "UNAVAILABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_SCHEMA_UNVERIFIED"
            if report["readability_check"]["state"] != "READABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_READABILITY_UNVERIFIED"
            if report["restore_record_warning"]:
                state = "RESTORED_RECORD_WARNING"
            return self._finish(folder, report, state)
        except Exception as exc:
            self._finish(folder, report, "FAILED", exc)
            raise RecoveryError("오프라인 사본 복구 실패: {}\n결과 폴더: {}".format(exc, folder))

    def tx_reset_offline_copy(self, offline_source):
        """Reset Firebird 2.5 transaction counter through backup/restore of a copy."""
        source = Path(offline_source).resolve()
        if not source.is_file() or source.suffix.lower() != ".fdb":
            raise RecoveryError("오프라인 FDB 사본 파일을 선택하세요.")
        if source.stat().st_size <= MIN_BACKUP_BYTES:
            raise RecoveryError("선택한 FDB 사본의 크기가 너무 작습니다.")
        folder, report = self._session("offline_transaction_limit_reset")
        working = folder / "Log" / "tx_working_copy.FDB"
        backup = folder / "MPOS_SVR.fbk"
        restored = folder / "MPOS_SVR_RESTORE.FDB"
        report.update(offline_source=str(source), working_copy=str(working),
                      backup=str(backup), restored_db=str(restored),
                      note="운영 DB의 모드는 변경하지 않음. 작업본만 read_only로 전환")
        try:
            self.notify("오프라인 사본을 작업 폴더로 복사 중…")
            copy_exclusive_snapshot(source, working)
            if working.stat().st_size != source.stat().st_size:
                raise RecoveryError("TX 작업본 복사 크기가 원본 사본과 다릅니다.")
            code, log = self._step(folder, report, "gfix_working_read_only", self.tools["gfix"],
                                   ["-mode", "read_only", working])
            if code != 0:
                raise RecoveryError("작업본 읽기 전용 전환 실패. " + _log_excerpt(log, 700))
            code, log = self._step(folder, report, "gbak_tx_backup", self.tools["gbak"],
                                   ["-backup", "-verbose", "-garbage_collect", working, backup])
            if code != 0 or not backup.is_file() or backup.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("TX 백업 실패. " + _log_excerpt(log, 700))
            backup_log = log
            code, log = self._step(folder, report, "gbak_tx_restore", self.tools["gbak"],
                                   ["-create_database", "-verbose", backup, restored])
            if code != 0 or not restored.is_file() or restored.stat().st_size <= MIN_BACKUP_BYTES:
                raise RecoveryError("TX 복원 실패. " + _log_excerpt(log, 700))
            report["row_count_audit"] = compare_counts(backup_log, log)
            report["restore_record_warning"] = restore_record_skipped(log)
            self._ensure_restored_writable(folder, report, restored)
            code, log = self._step(folder, report, "gfix_restored_validate", self.tools["gfix"],
                                   ["-validate", "-full", "-no_update", restored])
            report["validation_excerpt"] = _log_excerpt(log)
            report["schema_check"] = self._schema_check(folder, report, restored)
            report["readability_check"] = self._smoke_check(folder, report, restored)
            state = "RESTORED_VALIDATION_ERRORS" if validation_log_errors(code, log) else "CANDIDATE_REVIEW_REQUIRED"
            if report["row_count_audit"]["state"] == "MISMATCH":
                state = "RESTORED_ROW_COUNT_MISMATCH"
            if report["schema_check"]["state"] == "CRITICAL_SCHEMA_MISMATCH":
                state = "RESTORED_SCHEMA_MISMATCH"
            if report["schema_check"]["state"] == "UNAVAILABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_SCHEMA_UNVERIFIED"
            if report["readability_check"]["state"] != "READABLE" and state == "CANDIDATE_REVIEW_REQUIRED":
                state = "RESTORED_READABILITY_UNVERIFIED"
            if report["restore_record_warning"]:
                state = "RESTORED_RECORD_WARNING"
            return self._finish(folder, report, state)
        except Exception as exc:
            self._finish(folder, report, "FAILED", exc)
            raise RecoveryError("TX 한도 사본 복구 실패: {}\n결과 폴더: {}".format(exc, folder))
