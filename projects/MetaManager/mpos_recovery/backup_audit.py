"""Compare gbak verbose row counts without querying a damaged source DB."""
import re
from pathlib import Path

TABLE = {
    "backup": re.compile(r"gbak:\s*writing data for table\s+(\S+)", re.IGNORECASE),
    "restore": re.compile(r"gbak:\s*restoring data for table\s+(\S+)", re.IGNORECASE),
}
COUNT = {
    "backup": re.compile(r"gbak:\s*(\d+)\s+records written", re.IGNORECASE),
    "restore": re.compile(r"gbak:\s*(\d+)\s+records restored", re.IGNORECASE),
}
KEY_TABLES = ("OS_MASTER", "OS_PAY", "OS_ORDER", "OS_ORDER_H", "OS_TRANS")


def parse_counts(path, kind):
    counts = {}
    current = None
    with Path(path).open("r", encoding="cp949", errors="replace") as stream:
        for line in stream:
            match = TABLE[kind].search(line)
            if match:
                current = match.group(1).upper()
                counts[current] = 0
                continue
            match = COUNT[kind].search(line)
            if match and current:
                counts[current] = int(match.group(1))
    return counts


def compare_counts(backup_log, restore_log):
    backup = parse_counts(backup_log, "backup")
    restored = parse_counts(restore_log, "restore")
    if not backup or not restored:
        return {"state": "UNAVAILABLE", "reason": "gbak 행 수 로그가 부족함"}
    mismatches = {name: {"backup": count, "restored": restored.get(name, 0)}
                  for name, count in backup.items() if count != restored.get(name, 0)}
    extra = {name: count for name, count in restored.items() if name not in backup and count > 0}
    return {"state": "MISMATCH" if mismatches or extra else "COUNTS_MATCH",
            "backup_table_count": len(backup), "restored_table_count": len(restored),
            "mismatches": mismatches, "unexpected_restored_tables": extra,
            "key_table_counts": {name: {"backup": backup.get(name, 0),
                                        "restored": restored.get(name, 0)} for name in KEY_TABLES},
            "limit": "백업 단계에서 이미 누락된 행이나 거래 금액 차이는 이 비교로 검출할 수 없음"}
