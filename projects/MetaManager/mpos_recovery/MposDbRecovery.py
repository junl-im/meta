"""Simple Windows GUI for guarded MPOS Firebird 2.5 recovery."""

import os
import sys
from pathlib import Path

from PyQt5.QtCore import Qt, QThread, QTime, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QTextCursor
from PyQt5.QtWidgets import (QActionGroup, QApplication, QComboBox, QDialog, QFileDialog, QFrame, QMenu,
                             QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
                             QPlainTextEdit, QProgressBar,
                             QPushButton, QVBoxLayout, QWidget)

from .recovery_core import RecoveryEngine, RecoveryError, discover_install
from .recovery_rules import classify_log
from .incident_knowledge import format_cases, load_cases, match_playbooks
from .known_tip_salvage import salvage_known_tip
from .service_control import (SERVER, GUARDIAN, ServiceError, force_restart,
                             get_snapshot)
from .ui_dialogs import ask_choice, show_alert


MODES = (
    ("auto", "검사 + 자동 복구 (권장)", "일반 복구 실패 시 손상 유형에 따라 긴급 경로를 시도합니다."),
    ("diagnose", "검사만", "DB를 점검하고 보고서만 저장합니다."),
    ("normal", "일반 백업·복원만", "검사를 건너뛰고 일반 백업으로 복구 DB를 만듭니다."),
    ("emergency", "긴급 복구", "손상·미결 거래를 건너뛸 수 있어 결과 검토가 필요합니다."),
    ("prior", "기존 백업 복원", ".gbk/.fbk 백업을 복구 DB로 복원합니다."),
    ("tx_reset", "TX 번호 한도 복구", "DB를 단독 확인하고 작업본에서 TX 한도를 복구합니다."),
    ("offline", "오프라인 사본 손상 복구", "DB를 단독 확인하고 작업본에서 손상을 복구합니다."),
    ("known_tip", "확인된 TIP 손상 격리 추출", "특정 손상 사본만 처리합니다. 결과는 거래 검증 전 자료 추출 후보입니다."),
)


def asset_path(name):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(__file__)), name)


class Job(QThread):
    message = pyqtSignal(str)
    result = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, mode, source, output_root, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.source = source
        self.output_root = output_root

    def run(self):
        try:
            source_db = self.source if self.mode in ("auto", "diagnose", "normal", "emergency") else None
            if self.mode == "known_tip":
                result = salvage_known_tip(self.source, self.output_root, self.message.emit)
            else:
                engine = RecoveryEngine(self.output_root, self.message.emit, source_db=source_db)
                if self.mode == "auto":
                    result = engine.auto_recover()
                elif self.mode == "diagnose":
                    result = engine.diagnose()
                elif self.mode == "normal":
                    result = engine.recover(False)
                elif self.mode == "emergency":
                    result = engine.recover(True)
                elif self.mode == "prior":
                    result = engine.restore_existing_backup(self.source)
                elif self.mode == "tx_reset":
                    result = engine.tx_reset_offline_copy(self.source)
                else:
                    result = engine.mend_offline_copy(self.source)
            self.result.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc).replace("masterkey", "******")[:1500])


class ServiceJob(QThread):
    message = pyqtSignal(str)
    snapshot = pyqtSignal(object)
    result = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, restart=False, parent=None):
        super().__init__(parent)
        self.restart = restart

    def run(self):
        try:
            result = force_restart(self.message.emit, self.snapshot.emit) if self.restart else get_snapshot()
            self.result.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc)[:600])


class MainWindow(QMainWindow):
    closed = pyqtSignal()

    def __init__(self, show_warning=True, monitor_services=True):
        super().__init__()
        self.setWindowTitle("MPOS DB 점검·복구 · Firebird 2.5")
        self.setWindowIcon(QIcon(asset_path("MetaManager.ico")))
        self.setFixedSize(608, 540)
        self.job = None
        self.service_job = None
        self._close_when_service_idle = False
        self.restart_succeeded = False
        self.restart_pending = False
        self.default_db = ""
        self._build()
        try:
            db, _ = discover_install()
            self.default_db = str(db)
            self.source.setText(self.default_db)
            self.source_hint.setText("기본 MPOS_SVR 자동 확인 완료")
        except RecoveryError as exc:
            self.source_hint.setText("자동 탐색 실패 · DB를 선택하세요")
            self.source_hint.setToolTip(str(exc))
        self.service_timer = QTimer(self)
        self.service_timer.setInterval(2000)
        self.service_timer.timeout.connect(self._refresh_services)
        if monitor_services:
            QTimer.singleShot(100, self._refresh_services)
            self.service_timer.start()
        if show_warning:
            QTimer.singleShot(0, self._show_startup_warning)

    def _build(self):
        page = QWidget()
        page.setObjectName("page")
        page.setStyleSheet("""
            QWidget#page {background:#f5f8fb;color:#22364a;font-family:'Malgun Gothic';}
            QFrame#card {background:white;border:1px solid #d9e4ed;border-radius:9px;}
            QLabel {background:transparent;}
            QLineEdit,QPlainTextEdit,QComboBox {background:white;border:1px solid #b9cddd;
                border-radius:6px;padding:6px;color:#1c344a;}
            QPushButton {background:#edf3f8;border:1px solid #c4d5e1;
                border-radius:6px;padding:7px 12px;color:#24445e;font-weight:600;}
            QPushButton:hover {background:#e0edf6;}
            QPushButton:disabled {background:#e5eaee;color:#93a2ad;}
            QPushButton#start {background:#176ca7;border:0;color:white;font-size:12pt;
                border-radius:8px;padding:10px;}
            QPushButton#start:hover {background:#12598c;}
            QPushButton#restart {background:#c62828;border:1px solid #a91d1d;
                color:white;font-weight:bold;}
            QPushButton#restart:hover {background:#a91d1d;}
            QPushButton#restart:disabled {background:#ebc9c9;border-color:#e6bcbc;
                color:#fff4f4;}
        """)
        self.setCentralWidget(page)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 5, 12, 7)
        layout.setSpacing(4)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        heading = QLabel("MPOS DB 점검·복구")
        heading.setFont(QFont("Malgun Gothic", 14, QFont.Bold))
        header.addWidget(heading)
        header.addStretch()
        self.advanced_btn = QPushButton("복구 옵션 · 자동 복구 ▾")
        self.advanced_btn.setStyleSheet("font-size:9pt;padding:5px 7px;")
        self.advanced_btn.setToolTip("복구 작업을 선택합니다")
        header.addWidget(self.advanced_btn)
        layout.addLayout(header)
        sub = QLabel("DB와 저장 폴더를 확인한 후 시작하세요.")
        sub.setStyleSheet("color:#60758a;")
        layout.addWidget(sub)

        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(142)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 7, 15, 7)
        card_layout.setSpacing(4)
        self.source_title = QLabel("1. 검사할 DB")
        self.source_title.setFont(QFont("Malgun Gothic", 10, QFont.Bold))
        source_header = QHBoxLayout()
        source_header.addWidget(self.source_title)
        source_header.addStretch()
        self.source_hint = QLabel("DB 자동 탐색 중…")
        self.source_hint.setStyleSheet("color:#527896;font-size:9pt;")
        source_header.addWidget(self.source_hint)
        card_layout.addLayout(source_header)
        source_row = QHBoxLayout()
        self.source = QLineEdit()
        self.source.setFixedHeight(34)
        self.source.setPlaceholderText("MPOS_SVR.FDB 파일")
        source_row.addWidget(self.source, 1)
        self.source_pick = QPushButton("DB 선택")
        self.source_pick.setFixedWidth(96)
        self.source_pick.setFixedHeight(34)
        self.source_pick.clicked.connect(self._choose_source)
        source_row.addWidget(self.source_pick)
        card_layout.addLayout(source_row)
        out_title = QLabel("2. 결과 저장 폴더")
        out_title.setFont(QFont("Malgun Gothic", 10, QFont.Bold))
        output_header = QHBoxLayout()
        output_header.addWidget(out_title)
        output_header.addStretch()
        output_note = QLabel("복구 DB와 보고서 저장 위치")
        output_note.setStyleSheet("color:#7a8e9e;font-size:9pt;")
        output_header.addWidget(output_note)
        card_layout.addLayout(output_header)
        output_row = QHBoxLayout()
        self.output = QLineEdit(r"C:\MPOS_restore")
        self.output.setFixedHeight(34)
        output_row.addWidget(self.output, 1)
        self.output_pick = QPushButton("폴더 선택")
        self.output_pick.setFixedWidth(96)
        self.output_pick.setFixedHeight(34)
        self.output_pick.clicked.connect(self._choose_output)
        output_row.addWidget(self.output_pick)
        card_layout.addLayout(output_row)
        layout.addWidget(card)

        self.mode = QComboBox(self)
        self.mode.hide()
        self.option_menu = QMenu(self)
        self.option_menu.setStyleSheet("QMenu {background:white; border:1px solid #b9cddd; padding:5px; font-family:'Malgun Gothic';} QMenu::item {padding:7px 30px 7px 24px;} QMenu::item:selected {background:#e0edf6; color:#17496c;}")
        self.option_group = QActionGroup(self.option_menu)
        self.option_group.setExclusive(True)
        self.option_actions = []
        for index, (key, title, description) in enumerate(MODES):
            self.mode.addItem(title, key)
            action = self.option_menu.addAction(title)
            action.setCheckable(True)
            action.setToolTip(description)
            self.option_group.addAction(action)
            action.triggered.connect(lambda checked, i=index: self.mode.setCurrentIndex(i))
            self.option_actions.append(action)
        self.option_actions[0].setChecked(True)
        self.mode.currentIndexChanged.connect(self._mode_changed)
        self.option_menu.addSeparator()
        self.log_analysis = self.option_menu.addAction("기존 오류 로그 분석")
        self.log_analysis.triggered.connect(self._analyze_log)
        self.knowledge_btn = self.option_menu.addAction("복구 사례 보기")
        self.knowledge_btn.triggered.connect(self._show_knowledge)
        self.advanced_btn.setMenu(self.option_menu)

        self.start_btn = QPushButton("검사 및 복구 시작")
        self.start_btn.setObjectName("start")
        self.start_btn.setMinimumHeight(40)
        self.start_btn.clicked.connect(self._start)
        start_row = QHBoxLayout()
        start_row.addStretch()
        self.start_btn.setFixedWidth(360)
        start_row.addWidget(self.start_btn)
        start_row.addStretch()
        layout.addLayout(start_row)
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(False)
        layout.addWidget(self.progress)
        self.status = QLabel("대기 중")
        self.status.setStyleSheet("color:#4e6579;")
        layout.addWidget(self.status)

        self.result_panel = QFrame()
        self.result_panel.setObjectName("card")
        self.result_panel.setMaximumHeight(80)
        result_layout = QVBoxLayout(self.result_panel)
        result_layout.setContentsMargins(12, 9, 12, 9)
        self.result_title = QLabel()
        self.result_title.setFont(QFont("Malgun Gothic", 10, QFont.Bold))
        result_layout.addWidget(self.result_title)
        self.result_path = QLabel()
        self.result_path.setWordWrap(True)
        self.result_path.setMaximumHeight(34)
        result_layout.addWidget(self.result_path)
        self.result_panel.setVisible(False)
        layout.addWidget(self.result_panel)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(82)
        self.log.setPlaceholderText("진행 기록과 오류 설명이 여기에 표시됩니다.")
        layout.addWidget(self.log)
        service_box = QFrame()
        service_box.setObjectName("card")
        service_layout = QHBoxLayout(service_box)
        service_layout.setContentsMargins(9, 5, 9, 5)
        indicators = QGridLayout()
        indicators.setContentsMargins(2, 0, 2, 0)
        indicators.setHorizontalSpacing(6)
        indicators.setVerticalSpacing(0)
        self.status_lights = {}
        self.status_labels = {}
        for row, col, key, title in (
                (0, 0, "server", "Server 서비스"),
                (1, 0, "fbserver", "fbserver 프로세스"),
                (0, 1, "guardian", "Guardian 서비스"),
                (1, 1, "fbguard", "fbguard 프로세스")):
            cell = QHBoxLayout()
            cell.setContentsMargins(0, 0, 0, 0)
            cell.setSpacing(4)
            dot = QLabel("●")
            dot.setFixedWidth(16)
            dot.setAlignment(Qt.AlignCenter)
            dot.setStyleSheet("color:#778899;font-size:13pt;")
            caption = QLabel(title + " 확인 중")
            caption.setStyleSheet("font-size:8pt;color:#52677a;")
            self.status_lights[key] = dot
            self.status_labels[key] = caption
            cell.addWidget(dot)
            cell.addWidget(caption)
            indicators.addLayout(cell, row, col)
        service_layout.addLayout(indicators, 1)
        self.service_restart = QPushButton("강제 재시작")
        self.service_restart.setObjectName("restart")
        self.service_restart.setFixedWidth(102)
        self.service_restart.clicked.connect(self._confirm_restart)
        service_layout.addWidget(self.service_restart)
        layout.addWidget(service_box)
    def _show_startup_warning(self):
        show_alert(
            self, "작업 전 확인",
            "MPOS 프로그램을\n완전히 종료한 후 진행하세요.",
            kind="danger", blink=True)

    def _refresh_services(self):
        if self.restart_pending or (self.service_job is not None and self.service_job.isRunning()):
            return
        self.service_job = ServiceJob(False, self)
        self.service_job.result.connect(self._on_service_result)
        self.service_job.failed.connect(self._on_service_failure)
        self.service_job.finished.connect(self._service_finished)
        self.service_job.finished.connect(lambda job=self.service_job: self._retire_service_job(job))
        self.service_job.start()

    def _retire_service_job(self, job):
        if self.service_job is job:
            self.service_job = None
        job.deleteLater()

    def _on_service_result(self, status):
        self._render_service_status(status)
        if self.service_job is not None and self.service_job.restart:
            self.restart_succeeded = True
            show_alert(self, "Firebird 재시작 완료",
                       "서비스와 프로세스 상태를 확인했습니다.", kind="success")

    def _render_service_status(self, status):
        services = status["services"]
        processes = status["processes"]
        def light(key, running, label):
            color = "#168653" if running is True else "#b00020" if running is False else "#778899"
            state = "정상" if running is True else "중지" if running is False else "확인 중"
            self.status_lights[key].setStyleSheet("color:{};font-size:13pt;".format(color))
            text = label + " " + ("<b>" + state + "</b>" if running is not None else state)
            self.status_labels[key].setText(text)
        def service_running(item):
            return True if item["state"] == "RUNNING" else False if item["state"] == "STOPPED" else None
        server_running = service_running(services[SERVER])
        guardian_running = service_running(services[GUARDIAN])
        light("server", server_running, "Server 서비스")
        light("guardian", guardian_running, "Guardian 서비스")
        light("fbserver", processes["fbserver.exe"], "fbserver 프로세스")
        light("fbguard", processes["fbguard.exe"], "fbguard 프로세스")

    def _on_service_failure(self, message):
        for key in self.status_lights:
            self.status_lights[key].setStyleSheet("color:#778899;font-size:13pt;")
            self.status_labels[key].setText("상태 확인 실패")
        self.log.appendPlainText("Firebird: " + message)
        if self.service_job is not None and self.service_job.restart:
            show_alert(self, "Firebird 재시작 실패", message, kind="danger")

    def _service_finished(self):
        if self.restart_pending:
            QTimer.singleShot(0, self._start_service_restart)
            return
        busy = self.job is not None and self.job.isRunning()
        self.service_restart.setEnabled(not busy)
        self.start_btn.setEnabled(not busy)
        if self.service_job is not None and self.service_job.restart:
            self.log.appendPlainText("Firebird 재시작 " +
                                     ("완료" if self.restart_succeeded else "실패 · 상태 확인 필요"))
            QTimer.singleShot(350, self._refresh_services)

    def _confirm_restart(self):
        if self.restart_pending or (self.job is not None and self.job.isRunning()):
            return
        if self.service_job is not None and self.service_job.restart and self.service_job.isRunning():
            return
        self.service_timer.stop()
        message = ("MPOS 프로그램을 종료하셨나요?\n\n"
                   "프로세스와 서비스에서 Firebird를\n"
                   "강제로 종료 후 다시 시작합니다.")
        if not ask_choice(self, "Firebird 강제 재시작", message, kind="danger"):
            self.service_timer.start()
            return
        self.restart_pending = True
        self.service_restart.setEnabled(False)
        self.start_btn.setEnabled(False)
        self._append_progress("Firebird 재시작 준비 · 현재 상태 조회 완료 대기")
        if self.service_job is None or not self.service_job.isRunning():
            self._start_service_restart()

    def _start_service_restart(self):
        if not self.restart_pending:
            return
        if self.service_job is not None and self.service_job.isRunning():
            return
        self.restart_pending = False
        self.restart_succeeded = False
        self.service_job = ServiceJob(True, self)
        self.service_job.message.connect(lambda text: self._append_progress("Firebird: " + text))
        self.service_job.snapshot.connect(self._render_service_status)
        self.service_job.result.connect(self._on_service_result)
        self.service_job.failed.connect(self._on_service_failure)
        self.service_job.finished.connect(self._service_finished)
        self.service_job.finished.connect(self.service_timer.start)
        self.service_job.finished.connect(lambda job=self.service_job: self._retire_service_job(job))
        self._append_progress("Firebird 재시작 시작 · 실제 상태를 확인합니다")
        self.service_job.start()

    def _mode_changed(self):
        key, _, description = MODES[self.mode.currentIndex()]
        self.advanced_btn.setText("복구 옵션 · " + {"auto": "자동 복구", "diagnose": "검사만", "normal": "일반 복구", "emergency": "긴급 복구", "prior": "기존 백업 복원", "tx_reset": "TX 한도 복구", "offline": "사본 손상 복구", "known_tip": "TIP 격리 추출"}[key] + " ▾")
        self.option_actions[self.mode.currentIndex()].setChecked(True)
        self.start_btn.setText("검사 시작" if key == "diagnose" else "복구 시작" if key != "auto"
                               else "검사 및 복구 시작")
        if key == "prior":
            self.source_title.setText("1. 복원할 백업 파일")
            self.source_hint.setText("보관된 백업 파일 선택")
            self.source_pick.setText("백업 선택")
            if self.source.text().lower().endswith(".fdb"):
                self.source.clear()
            self.source.setPlaceholderText(".gbk 또는 .fbk 백업 파일")
        else:
            self.source_title.setText("1. 검사할 DB" if key in ("auto", "diagnose", "normal", "emergency")
                                      else "1. 손상 FDB 사본" if key == "known_tip" else "1. 검사할 DB")
            self.source_pick.setText("DB 선택")
            self.source.setPlaceholderText("MPOS_SVR.FDB 파일")
            if not self.source.text() or self.source.text().lower().endswith((".gbk", ".fbk")):
                self.source.setText(self.default_db if key != "known_tip" else "")
            if key == "known_tip" and self.source.text() == self.default_db:
                self.source.clear()
                self.source_hint.setText("확인된 손상 사본 선택" if key == "known_tip"
                                         else "DB를 단독 확인한 후 작업본 생성")
            elif key in ("auto", "diagnose", "normal", "emergency"):
                self.source_hint.setText("기본값: MPOS_SVR")

    def _choose_source(self):
        key = self.mode.currentData()
        file_filter = "Firebird backup (*.gbk *.fbk)" if key == "prior" else "Firebird DB (*.fdb *.FDB)"
        current = self.source.text().strip()
        start = str(Path(current).parent) if current else ""
        path, _ = QFileDialog.getOpenFileName(self, "파일 선택", start, file_filter)
        if path:
            self.source.setText(path)

    def _choose_output(self):
        path = QFileDialog.getExistingDirectory(self, "결과 저장 폴더", self.output.text().strip())
        if path:
            self.output.setText(path)

    def _analyze_log(self):
        path, _ = QFileDialog.getOpenFileName(self, "오류 로그 선택", "",
                                               "Logs (*.log *.txt);;All files (*)")
        if not path:
            return
        try:
            with open(path, "rb") as stream:
                stream.seek(0, os.SEEK_END)
                stream.seek(max(0, stream.tell() - 1000000))
                raw = stream.read()
            findings = classify_log(raw.decode("cp949", errors="replace"))
            self.log.appendPlainText("로그 분석: " + path)
            if findings:
                for finding in findings:
                    self.log.appendPlainText("[{}] {}".format(finding["code"], finding["advice"]))
                for item in match_playbooks(findings):
                    self.log.appendPlainText("[{} · {}] {}".format(
                        item["code"], item["status"], item["action"]))
            else:
                self.log.appendPlainText("등록된 오류 패턴이 없습니다. 원문 로그를 확인하세요.")
        except OSError as exc:
            show_alert(self, "로그 읽기 실패", str(exc), kind="danger")

    def _show_knowledge(self):
        try:
            content = format_cases(load_cases())
        except Exception as exc:
            show_alert(self, "사례 지식 읽기 실패", str(exc), kind="danger")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("확인된 DB 복구 사례")
        dialog.resize(660, 480)
        layout = QVBoxLayout(dialog)
        search_row = QHBoxLayout()
        search = QLineEdit()
        search.setPlaceholderText("사례명 · 오류 코드 · MPOS 테이블 검색")
        search_row.addWidget(search, 1)
        next_button = QPushButton("다음 찾기")
        search_row.addWidget(next_button)
        layout.addLayout(search_row)
        view = QPlainTextEdit()
        view.setReadOnly(True)
        view.setPlainText(content)
        def find_next():
            term = search.text().strip()
            if term and not view.find(term):
                cursor = view.textCursor()
                cursor.movePosition(QTextCursor.Start)
                view.setTextCursor(cursor)
                view.find(term)
        search.returnPressed.connect(find_next)
        next_button.clicked.connect(find_next)
        layout.addWidget(view)
        close = QPushButton("닫기")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec_()

    def _set_busy(self, busy):
        self.start_btn.setEnabled(not busy)
        self.source.setEnabled(not busy)
        self.source_pick.setEnabled(not busy)
        self.output.setEnabled(not busy)
        self.output_pick.setEnabled(not busy)
        self.mode.setEnabled(not busy)
        self.advanced_btn.setEnabled(not busy)
        self.log_analysis.setEnabled(not busy)
        self.knowledge_btn.setEnabled(not busy)
        self.service_restart.setEnabled(not busy)
        self.progress.setVisible(busy)
        if busy:
            self.progress.setRange(0, 0)

    def _start(self):
        if self.job is not None and self.job.isRunning():
            return
        if self.service_job is not None and self.service_job.isRunning() and self.service_job.restart:
            return
        source = self.source.text().strip()
        output = self.output.text().strip()
        if not source or not Path(source).is_file():
            show_alert(self, "DB 파일 확인", "검사할 파일을 선택하세요.", kind="warning")
            return
        if not output:
            show_alert(self, "결과 폴더 확인", "결과 저장 폴더를 선택하세요.", kind="warning")
            return
        key = self.mode.currentData()
        if key in ("emergency", "offline", "tx_reset", "prior", "known_tip"):
            descriptions = {
                "emergency": "손상 데이터나 미결 거래가 빠질 수 있습니다.",
                "offline": "DB를 단독 확인한 뒤 작업본에 mend를 적용합니다.",
                "tx_reset": "DB를 단독 확인한 뒤 작업본만 읽기 전용으로 전환합니다.",
                "prior": "백업 시점 이후 거래는 후보에 포함되지 않습니다.",
                "known_tip": "손실된 거래 상태를 모두 커밋으로 가정한 격리 추출입니다. 취소 거래가 되살아날 수 있어 운영 DB로 쓰면 안 됩니다.",
            }
            if not ask_choice(self, "고급 작업 확인", descriptions[key] + "\n진행할까요?",
                              kind="warning"):
                return
        self.log.clear()
        self._append_progress("작업 시작 · " + self.mode.currentText())
        self.result_panel.setVisible(False)
        self.status.setText("작업 중…")
        self.job = Job(key, source, output, self)
        self.job.message.connect(self._on_message)
        self.job.result.connect(self._on_result)
        self.job.failed.connect(self._on_failure)
        self.job.finished.connect(lambda: self._set_busy(False))
        self._set_busy(True)
        self.job.start()

    def _on_message(self, message):
        self.status.setText(message)
        self._append_progress(message)

    def _append_progress(self, message):
        self.log.appendPlainText("[{}] {}".format(QTime.currentTime().toString("HH:mm:ss"), message))
        bar = self.log.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _on_result(self, result):
        state = result["state"]
        success = state in ("HEALTHY_DB_REBUILT", "CANDIDATE_REVIEW_REQUIRED",
                            "DIAGNOSTIC_COMPLETE_REVIEW_LOG")
        title = "격리 추출 완료 · 거래 검증 필수" if state == "FORENSIC_CANDIDATE_UNVERIFIED" else \
                "정상 DB 재구성 완료" if state == "HEALTHY_DB_REBUILT" else \
                "복구 완료" if state == "CANDIDATE_REVIEW_REQUIRED" else \
                "검사 완료" if state == "DIAGNOSTIC_COMPLETE_REVIEW_LOG" else "결과 검토 필요"
        if state == "CANDIDATE_REVIEW_REQUIRED" and result.get("diagnosis", {}).get("state") == "VALIDATION_ERRORS_REVIEW_LOG":
            title = "복구 후보 생성 · 원본 손상 검토 필요"
        self.status.setText(title)
        self.result_title.setText(title)
        self.result_title.setStyleSheet("color:#16764b;" if success else "color:#ae6320;")
        self.result_path.setText(result["run_dir"])
        self.result_path.setToolTip(result["run_dir"])
        self.result_panel.setVisible(True)
        self.log.appendPlainText("결과 상태: " + state)
        self.log.appendPlainText("결과 폴더: " + result["run_dir"])
        if result.get("restored_db"):
            self.log.appendPlainText("복구 DB 후보: " + result["restored_db"])
        if result.get("automatic_fallback"):
            self.log.appendPlainText("자동 경로 변경: " + result["automatic_fallback"]["reason"])
            normal_report = result["automatic_fallback"].get("normal_attempt_report")
            if normal_report:
                self.log.appendPlainText("일반 백업 실패 보고서: " + normal_report)
        if result.get("data_loss_risk"):
            self.log.appendPlainText("자료 누락 가능성: " + result["data_loss_risk"])
        if result.get("next_transaction") is not None:
            self.log.appendPlainText("다음 트랜잭션 번호: {:,}".format(result["next_transaction"]))
        for finding in result.get("findings", []):
            self.log.appendPlainText("[{}] {}".format(finding["code"], finding["advice"]))
        if result.get("diagnosis"):
            if result["diagnosis"]["state"] == "VALIDATION_ERRORS_REVIEW_LOG":
                self.log.appendPlainText("주의: 원본 DB에서 물리 오류가 발견됐습니다. 일부 자료가 누락됐을 수 있습니다.")
            self.log.appendPlainText("진단 보고서: " + result["diagnosis"].get("report_path", ""))
            for finding in result["diagnosis"].get("findings", []):
                self.log.appendPlainText("진단 [{}] {}".format(finding["code"], finding["advice"]))
            if result["diagnosis"].get("next_transaction") is not None:
                self.log.appendPlainText("다음 트랜잭션 번호: {:,}".format(
                    result["diagnosis"]["next_transaction"]))
        if result.get("schema_check"):
            self.log.appendPlainText("핵심 DB 구조: " + result["schema_check"]["state"])
        if result.get("readability_check"):
            self.log.appendPlainText("핵심 테이블 읽기: " + result["readability_check"]["state"])
        if result.get("size_comparison"):
            sizes = result["size_comparison"]
            self.log.appendPlainText("DB 크기: 원본 {:,} / 결과 {:,} 바이트 (차이 {:+,})".format(
                sizes["source_bytes"], sizes["restored_bytes"],
                sizes["difference_bytes"]))
        if result.get("row_count_audit"):
            audit = result["row_count_audit"]
            self.log.appendPlainText("백업·복원 행 수 비교: " + audit["state"])
            if audit["state"] == "MISMATCH":
                for table, counts in audit["mismatches"].items():
                    self.log.appendPlainText("행 수 차이 {}: 백업 {} / 복원 {}".format(
                        table, counts["backup"], counts["restored"]))
        if result.get("recommendation"):
            self.log.appendPlainText("다음 단계: " + result["recommendation"])
        if state == "FORENSIC_CANDIDATE_UNVERIFIED":
            popup_title = "격리 추출 완료"
            popup_message = "자료 추출 후보를 만들었습니다.\n운영 DB로 사용하지 마세요."
        elif state == "HEALTHY_DB_REBUILT":
            popup_title = "DB 점검 정상"
            popup_message = "문제 없는 DB입니다.\n복구 DB 파일을 만들었습니다."
        elif state == "CANDIDATE_REVIEW_REQUIRED":
            popup_title = "복구 완료"
            popup_message = "복구 DB 생성을 완료했습니다."
        elif state == "DIAGNOSTIC_COMPLETE_REVIEW_LOG":
            popup_title = "검사 완료"
            popup_message = "DB 검사가 완료되었습니다.\n결과를 확인하세요."
        else:
            popup_title = "결과 확인 필요"
            popup_message = "작업이 끝났습니다.\n결과와 주의사항을 확인하세요."
        show_alert(self, popup_title, popup_message,
                   kind="success" if success else "warning")
        try:
            os.startfile(result["run_dir"])
        except OSError as exc:
            self._append_progress("결과 폴더 열기 실패: " + str(exc))

    def _on_failure(self, message):
        self.status.setText("중단 · 기록 확인")
        self.log.appendPlainText("중단: " + message)
        show_alert(self, "작업 중단", message, kind="danger")

    def closeEvent(self, event):
        if (self.job is not None and self.job.isRunning()) or \
                (self.service_job is not None and self.service_job.isRunning() and self.service_job.restart):
            show_alert(self, "작업 진행 중", "작업이 끝난 뒤 종료하세요.", kind="warning")
            event.ignore()
        elif self.service_job is not None and self.service_job.isRunning():
            self.service_timer.stop()
            event.ignore()
            if not self._close_when_service_idle:
                self._close_when_service_idle = True
                self.service_job.finished.connect(self._close_after_service_status)
        else:
            self.service_timer.stop()
            event.accept()
            self.closed.emit()

    def _close_after_service_status(self):
        self._close_when_service_idle = False
        QTimer.singleShot(0, self.close)


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Malgun Gothic", 9))
    app.setWindowIcon(QIcon(asset_path("MetaManager.ico")))
    check_path = os.environ.get("MPOS_RECOVERY_PACKAGE_CHECK_PATH")
    if check_path:
        import json
        knowledge = load_cases()
        window = MainWindow(show_warning=False, monitor_services=False)
        window.show()
        app.processEvents()
        Path(check_path).write_text(json.dumps({"status": "ok", "cases": len(knowledge["cases"]),
                                                "visible": window.isVisible()}, ensure_ascii=False),
                                    encoding="utf-8")
        window.close()
        return
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
