"""Bundled, evidence-labeled incident knowledge without customer data rows."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def load_cases(path=None):
    if path is None:
        database = Path(__file__).with_name("recovery_knowledge.sqlite")
        if database.is_file():
            with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as connection:
                scope = connection.execute("SELECT value FROM meta WHERE key='scope'").fetchone()[0]
                rows = connection.execute("SELECT id,name,sha256,next_transaction,validation,category,verified_path,limitation FROM cases ORDER BY id").fetchall()
                workflows = connection.execute("SELECT mode,title,safety,steps,limitation FROM workflows ORDER BY rowid").fetchall()
                strategies = connection.execute("SELECT code,title,status,guidance,limitation,source FROM strategies ORDER BY rowid").fetchall()
                playbooks = connection.execute("SELECT code,title,triggers,status,checks,action,limitation,source FROM playbooks ORDER BY code").fetchall()
                policies = connection.execute("SELECT code,action,required_failed_step,trigger_codes,block_codes,reason,source FROM auto_policies ORDER BY rowid").fetchall()
            return {"scope": scope, "strategies": [dict(zip(("code", "title", "status", "guidance", "limit", "source"), row)) for row in strategies],
                    "auto_policies": [dict(zip(("code", "action", "required_failed_step", "trigger_codes", "block_codes", "reason", "source"),
                                           (row[0], row[1], row[2], json.loads(row[3]), json.loads(row[4]), row[5], row[6])))
                                      for row in policies],
                    "playbooks": [dict(zip(("code", "title", "triggers", "status", "checks", "action", "limit", "source"),
                                       (row[0], row[1], json.loads(row[2]), *row[3:]))) for row in playbooks],
                    "workflows": [dict(zip(("mode", "title", "safety", "steps", "limit"), row)) for row in workflows],
                    "cases": [dict(zip(("id", "name", "sha256",
                       "next_transaction", "validation", "category", "verified_path",
                       "limit"), row)) for row in rows]}
    source = Path(path) if path else Path(__file__).with_name("incident_cases.json")
    return json.loads(source.read_text(encoding="utf-8"))


def format_cases(knowledge):
    lines = [knowledge["scope"], ""]
    for case in knowledge["cases"]:
        lines.extend(("{} · {} · {}".format(case["id"], case["name"], case["category"]),
                      "검사: " + case["validation"],
                      "확인된 경로: " + case["verified_path"],
                      "주의: " + case["limit"], ""))
    if knowledge.get("workflows"):
        lines.extend(("===== 내장 복구 절차 =====", ""))
        for item in knowledge["workflows"]:
            lines.extend(("{} · {} [{}]".format(item["mode"], item["title"], item["safety"]),
                          "진행: " + item["steps"], "한계: " + item["limit"], ""))
    if knowledge.get("strategies"):
        lines.extend(("===== 확장 복구 지식 =====", ""))
        for item in knowledge["strategies"]:
            lines.extend(("{} · {} [{}]".format(item["code"], item["title"], item["status"]),
                          "대응: " + item["guidance"], "한계: " + item["limit"],
                          "근거: " + item["source"], ""))
    if knowledge.get("playbooks"):
        lines.extend(("===== 증상별 대응 절차 =====", ""))
        for item in knowledge["playbooks"]:
            lines.extend(("{} · {} [{}]".format(item["code"], item["title"], item["status"]),
                          "증상 코드: " + (", ".join(item["triggers"]) or "공통 점검"),
                          "확인: " + item["checks"], "대응: " + item["action"],
                          "한계: " + item["limit"], "근거: " + item["source"], ""))
    if knowledge.get("auto_policies"):
        lines.extend(("===== 자동 경로 선택 정책 =====", ""))
        for item in knowledge["auto_policies"]:
            lines.extend(("{} · {}".format(item["code"], item["action"]),
                          "필요 증상: " + ", ".join(item["trigger_codes"]),
                          "중단 증상: " + ", ".join(item["block_codes"]),
                          "근거: " + item["source"], ""))
    return "\n".join(lines)


def load_auto_policies():
    database = Path(__file__).with_name("recovery_knowledge.sqlite")
    if database.is_file():
        return load_cases()["auto_policies"]
    return json.loads(Path(__file__).with_name("auto_decision_rules.json").read_text(
        encoding="utf-8"))["policies"]


def match_playbooks(findings, knowledge=None):
    """Return symptom-linked guidance only; never infer a repair command."""
    knowledge = knowledge if knowledge is not None else load_cases()
    codes = {finding["code"] for finding in findings}
    return [item for item in knowledge.get("playbooks", [])
            if codes.intersection(item["triggers"])]
