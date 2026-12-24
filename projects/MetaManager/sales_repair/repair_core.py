"""MPOS split-payment repair rules. No database or GUI dependencies."""

import hashlib
import hmac
import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


class RepairRefused(ValueError):
    """Ambiguous data must be reviewed by a human."""


RECEIPT_RE = re.compile(r"^(\d{6}-\d{4}-\d{4})(?:-(\d{2}))?$")
PAY_KIND_TO_MASTER = {"01": "CASH", "02": "CARD", "03": "CRE_AMT", "04": "GCARD"}
MONEY_FIELDS = ("CASH", "CARD", "CRE_AMT", "GCARD")
OTHER_PAYMENT_FIELDS = ("GC_REP", "SIKGWON", "CASHBEE")
_REPAIR_PIN_SHA256 = "2e8dc7a001a107c61282df6b5e3f0695a0dd04efbdbd6976ed005ffb10472a15"


def verify_repair_pin(value):
    """Four-digit operator confirmation, not a replacement for OS/DB security."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}", value):
        return False
    return hmac.compare_digest(hashlib.sha256(value.encode("ascii")).hexdigest(),
                               _REPAIR_PIN_SHA256)


def decimal(value):
    try:
        result = Decimal(str(value if value is not None else 0))
    except (InvalidOperation, TypeError):
        raise RepairRefused("금액 필드에 숫자가 아닌 값이 있습니다.")
    if not result.is_finite():
        raise RepairRefused("금액 필드에 정상적인 숫자가 없습니다.")
    return result


def money_text(value):
    number = decimal(value)
    return format(number, ",.0f" if number == number.to_integral_value() else ",.2f")


def parse_receipt(receipt):
    value = (receipt or "").strip()
    match = RECEIPT_RE.fullmatch(value)
    if not match:
        raise RepairRefused("영수증 번호 형식은 261031-0102-0003-01 입니다. 뒤의 -01은 생략 가능합니다.")
    root = match.group(1)
    yy, mm, dd = root[:2], root[2:4], root[4:6]
    try:
        from datetime import date
        date(2000 + int(yy), int(mm), int(dd))
    except ValueError:
        raise RepairRefused("영수증 번호의 날짜가 올바르지 않습니다.")
    return root, "20" + yy + mm + dd


def _safe_text(value):
    return str(value if value is not None else "").strip()


def _as_payment(row):
    return {
        "SAL_YMD": _safe_text(row["SAL_YMD"]),
        "BILL_NO": _safe_text(row["BILL_NO"]),
        "POS_NO": _safe_text(row["POS_NO"]),
        "SAL_SEQ": int(row["SAL_SEQ"]),
        "PAY_SEQ": int(row["PAY_SEQ"]),
        "PAY_KIND": _safe_text(row["PAY_KIND"]),
        "CANCEL_YN": _safe_text(row["CANCEL_YN"]),
        "PAY_AMT": decimal(row["PAY_AMT"]),
        "VAT": decimal(row["VAT"]),
        "SVC": decimal(row["SVC"]),
    }


@dataclass
class RepairPlan:
    root: str
    sal_ymd: str
    sal_seq: int
    pos_no: str
    master_before: dict
    master_after: dict
    normal: list
    canceled: list
    change_fields: dict
    fingerprint: str
    trans_count: int = 0
    order_summary: dict = None

    @property
    def total_before(self):
        return decimal(self.master_before["SAL_AMT"])

    @property
    def total_after(self):
        return decimal(self.master_after["SAL_AMT"])


def build_plan(receipt, master_rows, payment_rows, trans_count=0, order_summary=None):
    """Derive totals from N payments; refuse ambiguous or inconsistent sales."""
    root, sal_ymd = parse_receipt(receipt)
    if len(master_rows) != 1:
        raise RepairRefused("매출 마스터가 정확히 한 건이 아닙니다. DB 구조를 수동 확인하세요.")
    m = dict(master_rows[0])
    m["SAL_YMD"] = _safe_text(m["SAL_YMD"])
    m["POS_NO"] = _safe_text(m["POS_NO"])
    m["SAL_SEQ"] = int(m["SAL_SEQ"])
    if m["SAL_YMD"] != sal_ymd:
        raise RepairRefused("영수증 날짜와 마스터 날짜가 일치하지 않습니다.")
    if _safe_text(m.get("USE_YN")) != "Y" or _safe_text(m.get("CAL_YN")) != "Y":
        raise RepairRefused("마스터가 정상 사용/계산완료 상태가 아닙니다.")
    if not payment_rows:
        raise RepairRefused("연결된 결제 내역이 없습니다.")

    payments = [_as_payment(x) for x in payment_rows]
    if len(payments) > 100:
        raise RepairRefused("동일 매출에 결제 행이 100건을 초과합니다. 수동 검사가 필요합니다.")
    expected_prefix = root + "-"
    seen = set()
    for p in payments:
        identity = (p["SAL_YMD"], p["BILL_NO"], p["PAY_SEQ"], p["POS_NO"])
        if identity in seen:
            raise RepairRefused("중복된 결제 식별자가 있어 자동 처리를 중단합니다.")
        seen.add(identity)
        if (p["SAL_YMD"], p["SAL_SEQ"], p["POS_NO"]) != (
            m["SAL_YMD"], m["SAL_SEQ"], m["POS_NO"]
        ):
            raise RepairRefused("서로 다른 매출 SEQ/POS가 섞여 있습니다.")
        if not re.fullmatch(re.escape(expected_prefix) + r"\d{2}", p["BILL_NO"]):
            raise RepairRefused("동일 SEQ에 다른 영수증 묶음이 연결되어 있습니다. 수동 점검이 필요합니다.")
        if p["CANCEL_YN"] not in ("N", "Y"):
            raise RepairRefused("취소 상태가 N/Y 이외입니다. 수동 점검이 필요합니다.")
        if p["PAY_KIND"] not in PAY_KIND_TO_MASTER:
            raise RepairRefused("지원하지 않는 결제 수단이 포함되어 있습니다.")
        if p["PAY_AMT"] <= 0 or p["VAT"] < 0 or p["SVC"] < 0:
            raise RepairRefused("결제금액이 0/음수이거나 세금·서비스에 음수가 있습니다.")
        if p["VAT"] > p["PAY_AMT"]:
            raise RepairRefused("부가세가 결제금액보다 큽니다: {}".format(p["BILL_NO"]))
        if p["VAT"] != p["VAT"].to_integral_value():
            raise RepairRefused("부가세에 원 미만 소수가 있습니다: {}".format(p["BILL_NO"]))
        if p["PAY_AMT"].as_tuple().exponent < -2 and (
            p["PAY_AMT"] * 100 != (p["PAY_AMT"] * 100).to_integral_value()
        ):
            raise RepairRefused("결제금액에 소수점 셋째 자리 이하가 있습니다.")

    normal = [p for p in payments if p["CANCEL_YN"] == "N"]
    canceled = [p for p in payments if p["CANCEL_YN"] == "Y"]
    if not normal:
        raise RepairRefused("남길 정상 결제가 한 건도 없습니다.")
    if not canceled:
        raise RepairRefused("삭제할 취소 결제가 없습니다.")

    # Retained order discounts are already reflected in PAY_AMT. Add their
    # verified total once to derive gross SAL_AMT; never subtract them again.
    retained_discount = Decimal(0)
    if order_summary is not None:
        if int(order_summary.get("ORDER_ROW_COUNT", 0)) < 1:
            raise RepairRefused("주문 원장 OS_ORDER가 없어 자동 복구를 중단합니다.")
        if decimal(order_summary.get("SERVICE_AMOUNT")) != decimal(m.get("SVC")):
            raise RepairRefused("서비스 제공 금액이 OS_ORDER와 OS_MASTER에서 일치하지 않습니다.")
        for field in ("MENU_DC", "POINT_DC", "CODE_DC", "PROM_DC"):
            amount = decimal(order_summary.get(field))
            if amount < 0:
                raise RepairRefused("주문 할인 {}에 음수가 있어 수동 검토가 필요합니다.".format(field))
            retained_discount += amount
        for field in ("MENU_DC", "POINT_DC"):
            if decimal(order_summary.get(field)) != decimal(m.get(field)):
                raise RepairRefused("OS_ORDER와 OS_MASTER의 {} 할인이 일치하지 않습니다.".format(field))
        if not retained_discount and any(decimal(m.get(field)) != 0
                                         for field in ("DC_AMT", "BALANCE_DC")):
            raise RepairRefused("마스터 할인 원장과 주문 할인 합계가 일치하지 않아 수동 검토가 필요합니다.")

    totals_normal = {k: Decimal(0) for k in MONEY_FIELDS}
    totals_all = {k: Decimal(0) for k in MONEY_FIELDS}
    normal_amount = Decimal(0)
    all_amount = Decimal(0)
    normal_vat = Decimal(0)
    all_vat = Decimal(0)
    for p in payments:
        bucket = PAY_KIND_TO_MASTER[p["PAY_KIND"]]
        totals_all[bucket] += p["PAY_AMT"]
        all_amount += p["PAY_AMT"]
        all_vat += p["VAT"]
        if p["CANCEL_YN"] == "N":
            totals_normal[bucket] += p["PAY_AMT"]
            normal_amount += p["PAY_AMT"]
            normal_vat += p["VAT"]

    for key in OTHER_PAYMENT_FIELDS:
        if decimal(m.get(key)) != 0:
            raise RepairRefused("추가 결제수단 {} 값이 0이 아니므로 자동 수정할 수 없습니다.".format(key))

    if retained_discount:
        order_gross = decimal(order_summary.get("ORDER_GROSS"))
        if order_gross != all_amount + retained_discount:
            raise RepairRefused("주문 총액과 취소 포함 결제·할인 합계가 일치하지 않아 수동 검토가 필요합니다.")

    desired = {"SAL_AMT": normal_amount + retained_discount, "VAT": normal_vat}
    desired.update(totals_normal)
    possible = {"SAL_AMT": all_amount + retained_discount, "VAT": all_vat}
    possible.update(totals_all)
    changes = {}
    for field, target in desired.items():
        current = decimal(m.get(field))
        if current != target and current != possible[field]:
            raise RepairRefused(
                "{} 금액 불일치: 현재 {}, 정상 합 {}, 취소 포함 합 {}".format(
                    field, money_text(current), money_text(target), money_text(possible[field])
                )
            )
        if current != target:
            changes[field] = target
    if desired["VAT"] > desired["SAL_AMT"]:
        raise RepairRefused("정상 결제 부가세 합계가 총매출보다 큽니다.")

    # SVC is sometimes complimentary-menu value, not a payment surcharge.
    # Preserve SVC/SVC_CHARGE and item tables; flag the item-total difference.
    for field in ("SAL_AMT", "VAT", "CASH", "CARD", "CRE_AMT", "GCARD"):
        m[field] = decimal(m.get(field))
    after = dict(m)
    after.update(desired)
    signature_source = {
        "master": {key: str(m.get(key)) for key in sorted(m)},
        "payments": [
            {key: str(p[key]) for key in sorted(p)}
            for p in sorted(payments, key=lambda x: (x["BILL_NO"], x["PAY_SEQ"]))
        ],
        "trans_count": int(trans_count),
        "order_summary": {key: str(value) for key, value in sorted((order_summary or {}).items())},
    }
    signature = hashlib.sha256(
        json.dumps(signature_source, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return RepairPlan(root, sal_ymd, m["SAL_SEQ"], m["POS_NO"], m,
                      after, normal, canceled, changes, signature, int(trans_count), order_summary)
