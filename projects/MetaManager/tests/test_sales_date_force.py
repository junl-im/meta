# -*- coding: utf-8 -*-
"""강제변경 SEQ 재번호 로직 단위 테스트 (Qt/DB 없이 실행 가능).

실행: python tests/test_sales_date_force.py
"""
import ast
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_force_methods():
    source = open(os.path.join(ROOT, "MetaManager_v1.47.py"), encoding="utf-8").read()
    tree = ast.parse(source)
    wanted = {"_force_single_date_sequences", "_force_multi_date_sequences", "_force_sequences"}
    namespace = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "AdminToolsPanel":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name in wanted:
                    code = compile(ast.Module(body=[item], type_ignores=[]), "<force>", "exec")
                    exec(code, namespace)
    assert wanted <= set(namespace), namespace.keys()
    return {name: namespace[name] for name in wanted}


class FakeCursor:
    """필요한 SQL 패턴만 흉내 내는 인메모리 커서."""

    def __init__(self, tables):
        self.tables = tables  # {table: [dict, ...]}
        self.rowcount = 0
        self._rows = []

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def execute(self, sql, params=()):
        sql = " ".join(sql.split())
        self.rowcount = 0
        self._rows = []
        if "RDB$FIELD_TYPE" in sql:
            self._rows = [(8, 4)]  # INTEGER
            return
        m = re.match(r"SELECT SAL_YMD, SAL_SEQ FROM OS_MASTER WHERE SAL_YMD = \?", sql)
        if m:
            self._rows = [(r["SAL_YMD"], r["SAL_SEQ"]) for r in self.tables["OS_MASTER"]
                          if r["SAL_YMD"] == params[0]]
            return
        m = re.match(r"SELECT SAL_YMD, SAL_SEQ, SAL_DT FROM OS_MASTER WHERE SAL_YMD BETWEEN \? AND \?", sql)
        if m:
            self._rows = [(r["SAL_YMD"], r["SAL_SEQ"], r["SAL_DT"]) for r in self.tables["OS_MASTER"]
                          if params[0] <= r["SAL_YMD"] <= params[1]]
            return
        m = re.match(r"SELECT SAL_YMD, SEQ, POS_NO, SAL_SEQ, UPD_DT FROM OS_ORDER_H WHERE SAL_YMD IN \((.*)\)", sql)
        if m:
            self._rows = [(r["SAL_YMD"], r["SEQ"], r["POS_NO"], r["SAL_SEQ"], r.get("UPD_DT"))
                          for r in self.tables.get("OS_ORDER_H", []) if r["SAL_YMD"] in params]
            return
        m = re.match(r"SELECT SAL_SEQ FROM OS_MASTER WHERE SAL_YMD = \?", sql)
        if m:
            self._rows = [(r["SAL_SEQ"],) for r in self.tables["OS_MASTER"] if r["SAL_YMD"] == params[0]]
            return
        m = re.match(r"SELECT SEQ, POS_NO FROM OS_ORDER_H WHERE SAL_YMD = \?", sql)
        if m:
            self._rows = [(r["SEQ"], r["POS_NO"]) for r in self.tables.get("OS_ORDER_H", [])
                          if r["SAL_YMD"] == params[0]]
            return
        m = re.match(r"SELECT DISTINCT SEQ FROM OS_ORDER_H WHERE SAL_YMD = \?", sql)
        if m:
            self._rows = [(seq,) for seq in sorted({r["SEQ"] for r in self.tables.get("OS_ORDER_H", [])
                                                     if r["SAL_YMD"] == params[0]})]
            return
        m = re.match(r"UPDATE (\w+) SET (\w+) = \? WHERE SAL_YMD = \? AND (\w+) = \?", sql)
        if m:
            table, set_col, where_col = m.groups()
            new_value, day, old_value = params
            for row in self.tables.get(table, []):
                if row["SAL_YMD"] == day and str(row.get(where_col)).strip() == str(old_value).strip():
                    row[set_col] = new_value
                    self.rowcount += 1
            return
        raise AssertionError("지원하지 않는 SQL: " + sql)


class Panel:
    DATE_TABLES_WITH_TIMESTAMP = [("OS_ORDER", "UPD_DT"), ("OS_ORDER_H", "UPD_DT"), ("OS_PAY", "UPD_DT")]
    DATE_TABLES_WITHOUT_TIMESTAMP = ["OS_PAY_INFO"]
    MULTI_DATE_CHILD_TABLES = ["OS_PAY_INFO", "OS_ORDER", "OS_ORDER_H"]

    def __init__(self, tables):
        self.tables = tables
        for name, fn in load_force_methods().items():
            setattr(self, name, fn.__get__(self))

    def relation_exists(self, cur, table):
        return table in self.tables

    def field_exists(self, cur, table, field):
        return any(field in row for row in self.tables.get(table, [])) or field in ("SAL_YMD", "SAL_SEQ")


def base_tables():
    return {
        # 2026-12-23 기존 매출 SEQ 1,2 / 2030-01-23 으로 틀어진 매출 SEQ 1,2
        "OS_MASTER": [
            {"SAL_YMD": "20261223", "SAL_SEQ": 1, "SEQ": 1, "SAL_DT": "2026-12-23 12:00:00"},
            {"SAL_YMD": "20261223", "SAL_SEQ": 2, "SEQ": 2, "SAL_DT": "2026-12-23 13:00:00"},
            {"SAL_YMD": "20300123", "SAL_SEQ": 1, "SEQ": 1, "SAL_DT": "2030-01-23 12:30:00"},
            {"SAL_YMD": "20300123", "SAL_SEQ": 2, "SEQ": 2, "SAL_DT": "2030-01-23 13:30:00"},
        ],
        "OS_ORDER": [
            {"SAL_YMD": "20300123", "SAL_SEQ": 1},
            {"SAL_YMD": "20300123", "SAL_SEQ": 2},
        ],
        "OS_ORDER_H": [
            {"SAL_YMD": "20261223", "SEQ": 1, "POS_NO": "01", "SAL_SEQ": 1, "PRE_SEQ": None, "PRE_SAL_SEQ": None},
            {"SAL_YMD": "20300123", "SEQ": 1, "POS_NO": "01", "SAL_SEQ": 1, "PRE_SEQ": None, "PRE_SAL_SEQ": None},
            {"SAL_YMD": "20300123", "SEQ": 2, "POS_NO": "01", "SAL_SEQ": 2, "PRE_SEQ": 1, "PRE_SAL_SEQ": 1},
        ],
        "OS_PAY": [{"SAL_YMD": "20300123", "SAL_SEQ": 1}],
        "OS_PAY_INFO": [{"SAL_YMD": "20300123", "SAL_SEQ": 2}],
        "OS_PAY_DETAIL": [{"SAL_YMD": "20300123", "SAL_SEQ": 1}],
    }


def test_single_date_force():
    tables = base_tables()
    panel = Panel(tables)
    days, changes = panel._force_single_date_sequences(
        FakeCursor(tables), "20300123", "20261223", ["OS_PAY_DETAIL"])
    assert days == 1 and changes > 0, (days, changes)
    moved = sorted(r["SAL_SEQ"] for r in tables["OS_MASTER"] if r["SAL_YMD"] == "20300123")
    assert moved == ["1001", "1002"], moved
    assert sorted(r["SAL_SEQ"] for r in tables["OS_ORDER"]) == ["1001", "1002"]
    assert tables["OS_PAY_DETAIL"][0]["SAL_SEQ"] == "1001"
    hist = [r for r in tables["OS_ORDER_H"] if r["SAL_YMD"] == "20300123"]
    assert sorted(r["SEQ"] for r in hist) == ["1001", "1002"], hist
    assert hist[1]["PRE_SEQ"] == "1001" and hist[1]["PRE_SAL_SEQ"] == "1001", hist
    # 기존 2026-12-23 매출은 건드리지 않는다
    assert sorted(r["SAL_SEQ"] for r in tables["OS_MASTER"] if r["SAL_YMD"] == "20261223") == [1, 2]


def test_single_date_no_collision():
    tables = base_tables()
    tables["OS_MASTER"] = [r for r in tables["OS_MASTER"] if r["SAL_YMD"] == "20300123"]
    tables["OS_ORDER_H"] = [r for r in tables["OS_ORDER_H"] if r["SAL_YMD"] == "20300123"]
    panel = Panel(tables)
    days, changes = panel._force_single_date_sequences(FakeCursor(tables), "20300123", "20261223")
    assert (days, changes) == (0, 0), (days, changes)


def test_multi_range_includes_target_day():
    # 조회 범위가 대상 날짜(2026-12-23)까지 포함해도 충돌을 놓치지 않는다
    tables = base_tables()
    for row in tables["OS_MASTER"]:
        if row["SAL_YMD"] == "20300123":
            row["SAL_DT"] = row["SAL_DT"].replace("2030-01-23", "2026-12-23")
    panel = Panel(tables)
    days, changes = panel._force_multi_date_sequences(FakeCursor(tables), "20261223", "20300123")
    assert days == 1 and changes > 0, (days, changes)
    moved = sorted(str(r["SAL_SEQ"]) for r in tables["OS_MASTER"] if r["SAL_YMD"] == "20300123")
    assert moved == ["1001", "1002"], moved


if __name__ == "__main__":
    test_single_date_force()
    test_single_date_no_collision()
    test_multi_range_includes_target_day()
    print("sales date force tests OK")
