"""Firebird 2.5 access, backup, guarded one-transaction repair.

Connection discovery and login follow MetaManager_v1.30m's fixed policy.
There is intentionally NO field in the UI to override DB credentials/path.
"""

import ctypes
import datetime
import json
import os
import re
import socket
import subprocess
import sys
import threading
import unicodedata
import uuid

from .repair_core import RepairRefused, build_plan, decimal, parse_receipt


DB_ALIAS = "MPOS_SVR"
FB_PORT = 3050
FB_CHARSET = "WIN1252"
DB_USER = "SYSDBA"
DB_PASSWORD = "masterkey"

_CONNECT_LOCK = threading.RLock()
_IDENTITY_KEYS = ("USERNAME", "USER", "LOGNAME", "COMPUTERNAME", "HOSTNAME")


def firebird_base_dirs():
    """Exactly the same fixed installed-Firebird location candidates as MetaManager."""
    candidates = [
        r"C:\Program Files\Firebird\Firebird_2_5",
        r"C:\Program Files (x86)\Firebird\Firebird_2_5",
    ]
    for name in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
        base = os.environ.get(name)
        if base:
            candidates.append(os.path.join(base, r"Firebird\Firebird_2_5"))
    result = []
    seen = set()
    for path in candidates:
        normalized = os.path.normpath(path)
        if normalized.lower() not in seen:
            seen.add(normalized.lower())
            result.append(normalized)
    return result


def _read_text_lines(path):
    for encoding in ("utf-8-sig", "cp949", "cp1252"):
        try:
            with open(path, "r", encoding=encoding) as stream:
                return stream.readlines()
        except UnicodeError:
            continue
    raise RepairRefused("Firebird aliases.conf 파일의 인코딩을 읽지 못했습니다.")


def find_mpos_db_info():
    """Only accept MPOS_SVR from Firebird 2.5 aliases.conf, never guess path."""
    for base in firebird_base_dirs():
        conf = os.path.join(base, "aliases.conf")
        if not os.path.isfile(conf):
            continue
        for line in _read_text_lines(conf):
            raw = line.strip()
            if not raw or raw.startswith(("#", ";")) or "=" not in raw:
                continue
            name, raw_value = raw.split("=", 1)
            if name.strip().upper() != DB_ALIAS:
                continue
            value = raw_value.strip().strip('"').strip("'").strip()
            for marker in (" #", "\t#", " ;", "\t;"):
                if marker in value:
                    value = value.split(marker, 1)[0].strip()
            value = os.path.expandvars(value.strip('"').strip("'"))
            if not value:
                raise RepairRefused("aliases.conf에 MPOS_SVR 경로가 비어 있습니다.")
            path = os.path.normpath(value if os.path.isabs(value) else os.path.join(base, value))
            if not os.path.isfile(path):
                raise RepairRefused("aliases.conf의 MPOS_SVR DB 파일이 존재하지 않습니다: {}".format(path))
            return base, path
    raise RepairRefused("Firebird 2.5 aliases.conf에서 MPOS_SVR 절대경로를 찾지 못했습니다.")


def _short_path_name(long_name):
    try:
        path = os.path.abspath(long_name)
        prefix = "\\\\?\\"
        in_path = path if path.startswith(prefix) else prefix + path
        size = 300
        buffer = ctypes.create_unicode_buffer(size)
        getter = ctypes.windll.kernel32.GetShortPathNameW
        result = getter(in_path, buffer, size)
        if result > size:
            buffer = ctypes.create_unicode_buffer(result + 1)
            getter(in_path, buffer, result + 1)
        text = buffer.value
        return text[4:] if text.startswith(prefix) else text or long_name
    except Exception:
        return long_name


def _path_bytes(path):
    if not path:
        return None
    short = _short_path_name(path)
    if short != path:
        try:
            return short.encode("ascii")
        except UnicodeError:
            pass
    try:
        return path.encode("mbcs", errors="replace")
    except LookupError:
        return path.encode("utf-8", errors="replace")


def _ascii_value(value, fallback, limit=63):
    candidate = unicodedata.normalize("NFKD", str(value or ""))
    candidate = candidate.encode("ascii", "ignore").decode("ascii")
    candidate = re.sub(r"[^A-Za-z0-9._-]+", "_", candidate).strip("._-")
    return (candidate or fallback)[:limit]


def _connect_ascii_safe(fb, config):
    with _CONNECT_LOCK:
        original_env = {key: os.environ.get(key) for key in _IDENTITY_KEYS}
        original_argv0 = sys.argv[0] if sys.argv else None
        try:
            source_user = (original_env.get("USERNAME") or original_env.get("USER") or
                           original_env.get("LOGNAME"))
            source_host = (original_env.get("COMPUTERNAME") or
                           original_env.get("HOSTNAME") or socket.gethostname())
            safe_user = _ascii_value(source_user, "MPOS_User")
            safe_host = _ascii_value(source_host, "MPOS-PC")
            for key in ("USERNAME", "USER", "LOGNAME"):
                os.environ[key] = safe_user
            for key in ("COMPUTERNAME", "HOSTNAME"):
                os.environ[key] = safe_host
            if sys.argv:
                process_name = str(original_argv0 or "").replace("\\", "/").rsplit("/", 1)[-1]
                sys.argv[0] = _ascii_value(process_name, "MetaSalesRepair.exe", 120)
            return fb.connect(**config)
        finally:
            if sys.argv:
                sys.argv[0] = original_argv0
            for key, value in original_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


def connect():
    try:
        import firebirdsql as fb
    except ImportError:
        raise RepairRefused("firebirdsql 1.2.0 패키지가 없습니다. EXE 빌드 안내를 확인하세요.")
    base, path = find_mpos_db_info()
    attempts = [("127.0.0.1", DB_ALIAS), ("localhost", DB_ALIAS),
                ("127.0.0.1", path), ("localhost", path)]
    short = _short_path_name(path)
    if short != path:
        attempts.append(("127.0.0.1", short))
    bytes_path = _path_bytes(path)
    if bytes_path:
        attempts.append(("127.0.0.1", bytes_path))
    last_error = ""
    seen = set()
    for host, database in attempts:
        identity = (host, repr(database))
        if identity in seen:
            continue
        seen.add(identity)
        try:
            con = _connect_ascii_safe(fb, dict(host=host, port=FB_PORT,
                                               database=database, user=DB_USER,
                                               password=DB_PASSWORD, charset=FB_CHARSET))
            return con, base, path
        except Exception as exc:
            last_error = str(exc).replace(DB_PASSWORD, "******").replace(DB_USER, "******")[:350]
    raise RepairRefused("MPOS_SVR 자동 접속에 실패했습니다. Firebird 서비스를 확인하세요.\n" + last_error)


def _rows(cursor):
    fields = [str(column[0]).strip().upper() for column in cursor.description]
    return [dict(zip(fields, values)) for values in cursor.fetchall()]


MASTER_SELECT = """
SELECT SAL_YMD, SAL_SEQ, POS_NO, TBL_NO, SAL_AMT, VAT, CASH, CARD, CRE_AMT,
       GCARD, GC_REP, SIKGWON, CASHBEE, SVC, SVC_CHARGE, USE_YN, CAL_YN,
       MENU_DC, POINT_DC, DC_AMT, BALANCE_DC
FROM OS_MASTER
WHERE SAL_YMD = ? AND SAL_SEQ = ? AND POS_NO = ?
"""
PAY_SELECT = """
SELECT SAL_YMD, BILL_NO, PAY_SEQ, PAY_KIND, PAY_AMT, VAT, SVC,
       CANCEL_YN, SAL_SEQ, POS_NO
FROM OS_PAY
WHERE SAL_YMD = ? AND SAL_SEQ = ? AND POS_NO = ?
ORDER BY BILL_NO, PAY_SEQ
"""


def _read_plan(cursor, receipt):
    root, sal_ymd = parse_receipt(receipt)
    cursor.execute("""SELECT SAL_YMD, BILL_NO, PAY_SEQ, PAY_KIND, PAY_AMT, VAT,
                            SVC, CANCEL_YN, SAL_SEQ, POS_NO
                     FROM OS_PAY WHERE SAL_YMD = ? AND BILL_NO STARTING WITH ?
                     ORDER BY BILL_NO, PAY_SEQ""", (sal_ymd, root + "-"))
    initial = _rows(cursor)
    if not initial:
        raise RepairRefused("입력한 영수증 묶음에 해당하는 OS_PAY 결제가 없습니다.")
    identities = {(str(row["POS_NO"]).strip(), int(row["SAL_SEQ"])) for row in initial}
    if len(identities) != 1:
        raise RepairRefused("영수증 묶음에 서로 다른 SEQ/POS가 포함되어 있습니다.")
    pos_no, sal_seq = identities.pop()
    # Existing transfer entries are preserved. The trigger may append more.
    cursor.execute("""SELECT COUNT(*) FROM OS_TRANS
                      WHERE (TB_ID = 'OS_PAY' AND KEY_VALUE STARTING WITH ?)
                         OR (TB_ID = 'OS_MASTER' AND KEY_VALUE = ?)""",
                   (sal_ymd + "," + root + "-", sal_ymd + "," + str(sal_seq)))
    trans_count = int(cursor.fetchone()[0])
    cursor.execute(MASTER_SELECT, (sal_ymd, sal_seq, pos_no))
    master_rows = _rows(cursor)
    if len(master_rows) != 1 or not str(master_rows[0].get("TBL_NO") or "").strip():
        raise RepairRefused("매출 마스터의 테이블 연결 정보를 확인할 수 없습니다.")
    table_no = str(master_rows[0]["TBL_NO"]).strip()
    cursor.execute(PAY_SELECT, (sal_ymd, sal_seq, pos_no))
    payment_rows = _rows(cursor)
    cursor.execute("""SELECT COUNT(*) AS ORDER_ROW_COUNT,
                            COALESCE(SUM(QTY * UNIT_PRICE), 0) ORDER_GROSS,
                            COALESCE(SUM(CASE WHEN ORD_GB = 'S' THEN QTY * UNIT_PRICE ELSE 0 END), 0) SERVICE_AMOUNT,
                            COALESCE(SUM(MENU_DC), 0) MENU_DC,
                            COALESCE(SUM(POINT_DC), 0) POINT_DC,
                            COALESCE(SUM(CODE_DC), 0) CODE_DC,
                            COALESCE(SUM(PROM_DC), 0) PROM_DC
                     FROM OS_ORDER
                     WHERE SAL_YMD = ? AND SAL_SEQ = ?
                       AND MAINPOS_NO = ? AND JOIN_PRE_TBL_NO = ?""",
                   (sal_ymd, sal_seq, pos_no, table_no))
    order_rows = _rows(cursor)
    if len(order_rows) != 1:
        raise RepairRefused("OS_ORDER 집계를 확인할 수 없습니다.")
    return build_plan(receipt, master_rows, payment_rows, trans_count, order_rows[0])


def preview(receipt):
    con, _, db_path = connect()
    try:
        plan = _read_plan(con.cursor(), receipt)
        return plan, db_path
    finally:
        try:
            con.rollback()
        finally:
            con.close()


def _backup_gbak(base, db_path, destination):
    executable = os.path.join(base, "bin", "gbak.exe")
    alternate = os.path.join(base, "gbak.exe")
    if not os.path.isfile(executable):
        executable = alternate
    if not os.path.isfile(executable):
        raise RepairRefused("Firebird 2.5 설치 폴더에 gbak.exe가 없어 안전 백업이 불가능합니다.")
    environment = dict(os.environ)
    environment["ISC_USER"] = DB_USER
    environment["ISC_PASSWORD"] = DB_PASSWORD
    # Firebird official gbak honors ISC_* env vars; never expose password in args.
    command = [executable, "-b", "-g", "127.0.0.1:" + DB_ALIAS, destination]
    try:
        result = subprocess.run(command, env=environment, capture_output=True,
                                timeout=1200, creationflags=0x08000000 if os.name == "nt" else 0)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RepairRefused("gbak 백업 실행 실패: {}".format(exc))
    if result.returncode != 0 or not os.path.isfile(destination) or os.path.getsize(destination) <= 1024:
        error = (result.stderr or result.stdout).decode("cp949", errors="replace")[-450:]
        raise RepairRefused("gbak 백업 확인에 실패했습니다. DB는 수정하지 않았습니다.\n" + error)


def _json_safe(row):
    """Audit only non-card PII; full restoration lives in mandatory .fbk."""
    return {key: str(value) if value is not None else None for key, value in row.items()}


def _write_json_atomic(path, payload):
    pending = path + ".pending"
    with open(pending, "w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, sort_keys=True, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(pending, path)


def _audit_data(plan, backup_path, db_path):
    return dict(
        created_at=datetime.datetime.now().isoformat(timespec="seconds"),
        state="BACKUP_COMPLETE_REPAIR_PENDING",
        db_path=db_path,
        backup_path=backup_path,
        receipt_root=plan.root,
        sal_ymd=plan.sal_ymd,
        sal_seq=plan.sal_seq,
        pos_no=plan.pos_no,
        preview_digest=plan.fingerprint,
        normal_payments=[_json_safe(x) for x in plan.normal],
        canceled_payments=[_json_safe(x) for x in plan.canceled],
        master_before=_json_safe(plan.master_before),
        master_after=_json_safe(plan.master_after),
        affected_fields={key: str(value) for key, value in plan.change_fields.items()},
        os_trans_before=plan.trans_count,
        order_summary=_json_safe(plan.order_summary or {}),
        notes="OS_ORDER 및 OS_ORDER_H 상품 상세는 수정하지 않음. 서비스·할인 값 유지. 결제사 환불 취소/승인 작업은 수행하지 않음.",
    )


def repair(receipt, expected_fingerprint, feedback=None):
    """Backup, re-validate against preview, guard UPDATE+DELETE, commit once."""
    report = feedback or (lambda message: None)
    # Before touching disk, the receipt must pass a fresh DB preview.
    first_plan, db_path = preview(receipt)
    if first_plan.fingerprint != expected_fingerprint:
        raise RepairRefused("미리보기 이후 데이터가 바뀌었습니다. 다시 조회해주세요.")
    base, check_path = find_mpos_db_info()
    if os.path.normcase(check_path) != os.path.normcase(db_path):
        raise RepairRefused("작업 중 연결 DB 경로가 바뀌었습니다.")
    output_dir = os.path.join(os.path.expanduser("~"), "Documents", "MetaSalesRepair", "Backup")
    os.makedirs(output_dir, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    unique = uuid.uuid4().hex[:8]
    name = "{}_{}_{}".format(first_plan.root, stamp, unique)
    backup_path = os.path.join(output_dir, name + ".fbk")
    audit_path = os.path.join(output_dir, name + ".json")
    report("1/3  Firebird 전체 DB 백업 중입니다. 시간이 걸릴 수 있습니다.")
    _backup_gbak(base, db_path, backup_path)
    audit = _audit_data(first_plan, backup_path, db_path)
    _write_json_atomic(audit_path, audit)
    report("2/3  백업 완료. 변경 직전 데이터 재확인 중입니다.")

    con, _, connected_path = connect()
    committed = False
    try:
        if os.path.normcase(connected_path) != os.path.normcase(db_path):
            raise RepairRefused("백업 후 DB 경로가 변경되어 중단했습니다.")
        cur = con.cursor()
        current = _read_plan(cur, receipt)
        if current.fingerprint != expected_fingerprint:
            raise RepairRefused("백업 중 매출 데이터가 변경되었습니다. 다시 조회해주세요.")
        # WHERE conditions are fully keyed and guard all previous financial values.
        if current.change_fields:
            columns = ("SAL_AMT", "VAT", "CASH", "CARD", "CRE_AMT", "GCARD")
            update_sql = """UPDATE OS_MASTER SET SAL_AMT = ?, VAT = ?, CASH = ?,
                               CARD = ?, CRE_AMT = ?, GCARD = ?,
                               UPD_DT = SUBSTRING(CAST(CURRENT_TIMESTAMP AS VARCHAR(40)) FROM 1 FOR 19)
                            WHERE SAL_YMD = ? AND SAL_SEQ = ? AND POS_NO = ?
                              AND SAL_AMT = ? AND VAT = ? AND CASH = ? AND CARD = ? AND CRE_AMT = ? AND GCARD = ?"""
            params = [float(current.master_after[key]) for key in columns]
            params += [current.sal_ymd, current.sal_seq, current.pos_no]
            params += [float(current.master_before[key]) for key in columns]
            cur.execute(update_sql, tuple(params))
            if cur.rowcount != 1:
                raise RepairRefused("OS_MASTER 수정 대상이 정확히 한 건이 아니어서 롤백합니다.")

        report("3/3  취소 결제 삭제 및 정합성 검증 중입니다.")
        for payment in current.canceled:
            cur.execute("""DELETE FROM OS_PAY
                           WHERE SAL_YMD = ? AND BILL_NO = ? AND PAY_SEQ = ?
                             AND SAL_SEQ = ? AND POS_NO = ? AND CANCEL_YN = 'Y'
                             AND PAY_KIND = ? AND PAY_AMT = ? AND VAT = ? AND SVC = ?""",
                        (payment["SAL_YMD"], payment["BILL_NO"], payment["PAY_SEQ"],
                         payment["SAL_SEQ"], payment["POS_NO"], payment["PAY_KIND"],
                         payment["PAY_AMT"], payment["VAT"], payment["SVC"]))
            if cur.rowcount != 1:
                raise RepairRefused("취소 건 {}의 삭제 대상 수가 1이 아니어서 롤백합니다.".format(payment["BILL_NO"]))

        cur.execute(MASTER_SELECT, (current.sal_ymd, current.sal_seq, current.pos_no))
        masters_after = _rows(cur)
        cur.execute(PAY_SELECT, (current.sal_ymd, current.sal_seq, current.pos_no))
        pays_after = _rows(cur)
        expected_payments = {(p["BILL_NO"], p["PAY_SEQ"]) for p in current.normal}
        actual_payments = {(str(p["BILL_NO"]).strip(), int(p["PAY_SEQ"])) for p in pays_after}
        if actual_payments != expected_payments or len(pays_after) != len(current.normal):
            raise RepairRefused("삭제 후 정상 결제 건수가 예상과 다릅니다. 롤백합니다.")
        normal_map = {(p["BILL_NO"], p["PAY_SEQ"]): p for p in current.normal}
        for payment in pays_after:
            identity = (str(payment["BILL_NO"]).strip(), int(payment["PAY_SEQ"]))
            expected = normal_map[identity]
            if (str(payment["CANCEL_YN"]).strip() != "N" or
                    str(payment["PAY_KIND"]).strip() != expected["PAY_KIND"] or
                    any(decimal(payment[key]) != decimal(expected[key])
                        for key in ("PAY_AMT", "VAT", "SVC"))):
                raise RepairRefused("정상 결제의 금액·수단·상태가 달라졌습니다. 롤백합니다.")
        if len(masters_after) != 1:
            raise RepairRefused("수정 후 마스터 건수가 잘못되었습니다. 롤백합니다.")
        for key in ("SAL_AMT", "VAT", "CASH", "CARD", "CRE_AMT", "GCARD"):
            if decimal(masters_after[0][key]) != decimal(current.master_after[key]):
                raise RepairRefused("수정 후 {} 금액이 예상과 다릅니다. 롤백합니다.".format(key))
        for key in ("SVC", "SVC_CHARGE", "GC_REP", "SIKGWON", "CASHBEE", "MENU_DC", "POINT_DC", "DC_AMT", "BALANCE_DC"):
            if decimal(masters_after[0][key]) != decimal(current.master_before[key]):
                raise RepairRefused("서비스 {} 값이 변경되었습니다. 롤백합니다.".format(key))
        con.commit()
        committed = True
    except Exception:
        if not committed:
            try:
                con.rollback()
            except Exception:
                pass
        raise
    finally:
        try:
            con.close()
        except Exception:
            if not committed:
                raise

    audit["state"] = "COMMITTED"
    audit["committed_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    audit_warning = ""
    try:
        _write_json_atomic(audit_path, audit)
    except OSError as exc:
        audit_warning = " (처리 완료, 감사 JSON 최종 상태 기록 실패: {})".format(exc)
    return first_plan, backup_path, audit_path, audit_warning
