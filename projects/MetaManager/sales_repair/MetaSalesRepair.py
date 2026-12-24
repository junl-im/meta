"""Compact MPOS split-payment repair utility, Windows PyQt5 (32-bit)."""

import ctypes
import os
import sys

from PyQt5.QtCore import Qt, QThread, QTimer, pyqtSignal, QRegularExpression
from PyQt5.QtGui import QColor, QFont, QIcon, QRegularExpressionValidator
from PyQt5.QtWidgets import (
    QApplication, QCheckBox, QDialog, QFrame, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMainWindow, QPlainTextEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from .db_backend import connect, preview, repair
from .repair_core import RepairRefused, decimal, money_text, parse_receipt, verify_repair_pin


def asset_path(filename):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, filename)


class RepairDialog(QDialog):
    """One consistent self-designed popup, including the PIN challenge."""

    def __init__(self, parent, title, message, mode="info"):
        super().__init__(parent)
        self.mode = mode
        self.failures = 0
        self.setWindowTitle(title)
        self.setWindowIcon(parent.windowIcon())
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setModal(True)
        self.setFixedSize(414, 246 if mode == "pin" else 235)

        frame_layout = QVBoxLayout(self)
        frame_layout.setContentsMargins(10, 10, 10, 10)
        card = QFrame(self)
        card.setObjectName("modalCard")
        card.setStyleSheet("""
            QFrame#modalCard {background: #ffffff; border: 1px solid #d6e2ed;
                border-radius: 14px;}
            QLabel {border: 0; color: #253347; background: transparent;}
            QPushButton {border: 0; border-radius: 7px; padding: 6px 15px;
                background: #eaf0f6; color: #34455c; font-weight: 600;}
            QPushButton#primary {background: #1969a7; color: white;}
            QPushButton#primary:hover {background: #11598d;}
            QPushButton#close {background: transparent; color: #667687;
                font-size: 18px; padding: 0;}
            QLineEdit {border: 1px solid #a9bdcf; border-radius: 7px;
                font-size: 15px; padding: 6px 10px; color: #193952;
                background: #f8fbff;}
            QLineEdit:focus {border: 1px solid #1969a7;}
        """)
        frame_layout.addWidget(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 14, 20, 17)
        layout.setSpacing(8)

        top = QHBoxLayout()
        accent = QLabel("●")
        accent.setStyleSheet("color: {}".format(
            "#d88a22" if mode in ("pin", "warning") else "#16794d"))
        top.addWidget(accent)
        heading = QLabel(title)
        heading.setFont(QFont("Malgun Gothic", 12, QFont.Bold))
        top.addWidget(heading, 1)
        close_btn = QPushButton("×")
        close_btn.setObjectName("close")
        close_btn.setFixedSize(25, 24)
        close_btn.clicked.connect(self.reject)
        top.addWidget(close_btn)
        layout.addLayout(top)

        self.description = QLabel(message)
        self.description.setWordWrap(True)
        self.description.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.description.setStyleSheet("font-size: 10pt; color: #506178;")
        self.description.setMinimumHeight(48)
        layout.addWidget(self.description, 1)

        self.pin_input = None
        self.error = None
        if mode == "pin":
            self.pin_input = QLineEdit()
            self.pin_input.setEchoMode(QLineEdit.Password)
            self.pin_input.setPlaceholderText("관리자 암호 4자리")
            self.pin_input.setMaxLength(4)
            validator = QRegularExpressionValidator(QRegularExpression("[0-9]{0,4}"), self)
            self.pin_input.setValidator(validator)
            self.pin_input.returnPressed.connect(self._submit_pin)
            layout.addWidget(self.pin_input)
            self.error = QLabel("실제 DB 변경은 암호 확인 후 시작합니다.")
            self.error.setStyleSheet("color:#6a7887; font-size: 9pt;")
            layout.addWidget(self.error)

        actions = QHBoxLayout()
        actions.addStretch(1)
        if mode == "pin":
            cancel = QPushButton("취소")
            cancel.clicked.connect(self.reject)
            actions.addWidget(cancel)
            accept = QPushButton("인증 후 복구")
            accept.setObjectName("primary")
            accept.clicked.connect(self._submit_pin)
        else:
            accept = QPushButton("확인")
            accept.setObjectName("primary")
            accept.clicked.connect(self.accept)
        accept.setMinimumHeight(32)
        actions.addWidget(accept)
        layout.addLayout(actions)

    def _submit_pin(self):
        if self.pin_input is None:
            return
        if verify_repair_pin(self.pin_input.text()):
            self.pin_input.clear()
            self.accept()
            return
        self.failures += 1
        self.pin_input.clear()
        if self.failures >= 3:
            self.error.setText("암호 오류 3회. 창을 닫습니다.")
            self.reject()
        else:
            self.error.setText("암호가 맞지 않습니다. 다시 확인하세요. ({}/3)".format(self.failures))
            self.error.setStyleSheet("color:#c13b3b; font-size: 9pt;")
            self.pin_input.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        if self.pin_input is not None:
            self.pin_input.setFocus()


class Job(QThread):
    succeeded = pyqtSignal(object)
    failed = pyqtSignal(str)
    notice = pyqtSignal(str)

    def __init__(self, mode, receipt="", fingerprint="", parent=None):
        super().__init__(parent)
        self.mode = mode
        self.receipt = receipt
        self.fingerprint = fingerprint

    def run(self):
        try:
            if self.mode == "connect":
                con, _, path = connect()
                try:
                    con.rollback()
                finally:
                    con.close()
                self.succeeded.emit(("connect", path))
            elif self.mode == "preview":
                plan, path = preview(self.receipt)
                self.succeeded.emit(("preview", plan, path))
            elif self.mode == "repair":
                result = repair(self.receipt, self.fingerprint, self.notice.emit)
                self.succeeded.emit(("repair", result))
        except Exception as error:
            message = str(error).replace("masterkey", "******")[:850]
            self.failed.emit(message)


class MainWindow(QMainWindow):
    closed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MPOS 분할결제 매출 복구 · Firebird 2.5")
        self.setWindowIcon(QIcon(asset_path("MetaManager.ico")))
        self.setFixedSize(672, 590)
        self.plan = None
        self.db_path = None
        self.job = None
        self._close_when_job_idle = False
        self._init_ui()
        self._start_job("connect")

    def _init_ui(self):
        page = QWidget()
        page.setObjectName("mainPanel")
        page.setStyleSheet("""
            QWidget#mainPanel {background:#f8fafc;}
            QLabel {color:#243446;}
            QLineEdit {border:1px solid #bbc9d6; border-radius:5px;
                background:white; padding:4px 7px; color:#18374d;}
            QLineEdit:focus {border:1px solid #2578b4;}
            QPushButton {background:#eaf0f6; color:#234059; border:1px solid #c5d3df;
                border-radius:6px; padding:4px 12px;}
            QPushButton:hover {background:#dae9f6;}
            QPushButton:disabled {color:#8a9dab; background:#e3e8ee;}
            QCheckBox {color:#304153; spacing:6px;}
            QTableWidget {background:white; alternate-background-color:#f6f9fc;
                border:1px solid #d2dde7; border-radius:5px; color:#23364d;
                gridline-color:#ecf1f5;}
            QHeaderView::section {background:#eaf1f7; color:#40546b;
                border:0; border-right:1px solid #d8e2eb; padding:5px; font-weight:600;}
            QScrollBar:vertical {background:#f2f5f8; width:9px; margin:0;}
            QScrollBar::handle:vertical {background:#b8c9d7; border-radius:4px; min-height:16px;}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {height:0;}
            QPlainTextEdit {border:1px solid #d4dee9; border-radius:5px;
                background:#ffffff; color:#5b6c7d; font-size:9pt; padding:2px;}
        """)
        self.setCentralWidget(page)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(7)

        heading = QLabel("분할결제 취소내역 정리")
        heading.setFont(QFont("Malgun Gothic", 15, QFont.Bold))
        layout.addWidget(heading)
        info = QLabel("영수증 번호 하나로 동일 매출의 정상·취소 결제 전체 조회")
        info.setStyleSheet("color:#5e7184; font-size:9pt")
        layout.addWidget(info)
        self.connection = QLabel("● DB 자동 연결 중…")
        self.connection.setFixedHeight(18)
        self.connection.setStyleSheet("color:#a66b00; font-weight:600; font-size:9pt")
        layout.addWidget(self.connection)

        search_bar = QHBoxLayout()
        search_bar.setSpacing(8)
        search_bar.addWidget(QLabel("영수증 번호"))
        self.receipt = QLineEdit()
        self.receipt.setFixedWidth(194)
        self.receipt.setFixedHeight(31)
        self.receipt.setMaxLength(19)
        self.receipt.setPlaceholderText("261031-0102-0003-01")
        self.receipt.returnPressed.connect(self._lookup)
        self.receipt.textChanged.connect(self._invalidate)
        search_bar.addWidget(self.receipt)
        self.lookup_btn = QPushButton("영수증 조회")
        self.lookup_btn.setFixedSize(99, 31)
        self.lookup_btn.clicked.connect(self._lookup)
        search_bar.addWidget(self.lookup_btn)
        search_bar.addStretch(1)
        layout.addLayout(search_bar)

        self.summary = QLabel("영수증 번호를 입력하고 조회해 주세요.")
        self.summary.setFixedHeight(70)
        self.summary.setWordWrap(True)
        self.summary.setStyleSheet("background:#eef4f9; border-radius:6px; padding:8px; font-size:9pt")
        layout.addWidget(self.summary)

        self.payments = QTableWidget(0, 6)
        self.payments.setHorizontalHeaderLabels(["영수증 번호", "상태", "수단", "결제금액", "부가세", "SEQ"])
        self.payments.verticalHeader().setVisible(False)
        self.payments.setEditTriggers(QTableWidget.NoEditTriggers)
        self.payments.setSelectionMode(QTableWidget.NoSelection)
        self.payments.setDragEnabled(False)
        self.payments.setAcceptDrops(False)
        self.payments.setContextMenuPolicy(Qt.NoContextMenu)
        self.payments.setShowGrid(False)
        self.payments.setAlternatingRowColors(False)
        self.payments.horizontalHeader().setFixedHeight(27)
        self.payments.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for column, width in ((1, 76), (2, 55), (3, 92), (4, 75), (5, 47)):
            self.payments.horizontalHeader().setSectionResizeMode(column, QHeaderView.Fixed)
            self.payments.setColumnWidth(column, width)
        self.payments.verticalHeader().setDefaultSectionSize(27)
        layout.addWidget(self.payments, 1)

        self.warning = QLabel(
            "주의: Y 취소결제는 실제 DB에서 삭제됩니다. 카드사 취소·환불은 변경되지 않습니다.\n"
            "OS_ORDER / OS_ORDER_H 주문상품 내역은 유지되며 금액 차이가 남을 수 있습니다.\n"
            "SVC · SVC_CHARGE 보존 / 전체 DB 백업이 성공해야만 복구를 진행합니다."
        )
        self.warning.setFixedHeight(68)
        self.warning.setWordWrap(True)
        self.warning.setStyleSheet("background:#fff1de; color:#74480e; padding:8px; border-radius:6px; font-size:9pt")
        layout.addWidget(self.warning)

        self.consent = QCheckBox("실제 취소 완료 확인 · 백업 후 삭제 및 상품 상세 미변경에 동의합니다.")
        self.consent.stateChanged.connect(self._update_buttons)
        layout.addWidget(self.consent)

        self.execute_btn = QPushButton("백업 후 확정 복구")
        self.execute_btn.setFixedHeight(39)
        self.execute_btn.setStyleSheet("""
            QPushButton:enabled {background:#176ba8; color:white; font-weight:bold;
                font-size:10pt; border:0; border-radius:6px;}
            QPushButton:enabled:hover {background:#125789;}
            QPushButton:disabled {background:#d0dce6; color:#788b9b;
                border:0; border-radius:6px;}
        """)
        self.execute_btn.clicked.connect(self._confirm_repair)
        self.execute_btn.setEnabled(False)
        layout.addWidget(self.execute_btn)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(80)
        self.log.setFixedHeight(48)
        self.log.setPlaceholderText("진행 상태 및 백업 경로")
        self.log.setContextMenuPolicy(Qt.NoContextMenu)
        layout.addWidget(self.log)

    def _dialog(self, title, message, mode="info"):
        if mode != "pin" and len(message) > 175:
            message = message[:175] + "…\n자세한 내용은 하단 진행 기록을 확인하세요."
        return RepairDialog(self, title, message, mode).exec_()

    def _invalidate(self):
        self.plan = None
        self._update_buttons()

    def _update_buttons(self):
        busy = self.job is not None and self.job.isRunning()
        self.execute_btn.setEnabled(self.plan is not None and self.consent.isChecked() and not busy)
        self.lookup_btn.setEnabled(not busy)
        self.receipt.setEnabled(not busy)

    def _start_job(self, mode, receipt="", fingerprint=""):
        if self.job is not None and self.job.isRunning():
            return
        if self.job is not None:
            self.job.deleteLater()
        self.job = Job(mode, receipt, fingerprint, self)
        self.job.succeeded.connect(self._on_success)
        self.job.failed.connect(self._on_failure)
        self.job.notice.connect(self._add_log)
        self.job.finished.connect(self._update_buttons)
        self.job.start()
        self._update_buttons()

    def _lookup(self):
        try:
            root, _ = parse_receipt(self.receipt.text())
        except RepairRefused as exc:
            self._dialog("영수증 형식 확인", str(exc), "warning")
            return
        self.plan = None
        self.payments.setRowCount(0)
        self.summary.setText("{} 조회 중…".format(root))
        self.consent.setChecked(False)
        self._start_job("preview", self.receipt.text())

    def _add_log(self, message):
        self.log.appendPlainText(message)

    def _on_success(self, value):
        mode = value[0]
        if mode == "connect":
            self.db_path = value[1]
            self.connection.setText("● DB 자동 연결 완료 · MPOS_SVR · Firebird 2.5")
            self.connection.setToolTip(self.db_path)
            self.connection.setStyleSheet("color:#16834a; font-weight:600; font-size:9pt")
            self._add_log("DB 자동 접속 완료")
        elif mode == "preview":
            self.plan, self.db_path = value[1], value[2]
            self._display_plan(self.plan)
        elif mode == "repair":
            plan, backup_path, audit_path, warning = value[1]
            self._add_log("완료 · 정상 {}건 유지 / 취소 {}건 삭제".format(
                len(plan.normal), len(plan.canceled)))
            self._add_log("백업: " + backup_path)
            self._add_log("감사기록: " + audit_path + warning)
            self.plan = None
            self.summary.setText("복구 완료 · 취소 {}건 삭제, 정상 {}건 유지\n"
                                 "마스터 총매출 {}원".format(
                                     len(plan.canceled), len(plan.normal), money_text(plan.total_after)))
            self.payments.setRowCount(0)
            self.consent.setChecked(False)
            self._dialog("매출 복구 완료", "정상 {}건 유지, 취소 {}건을 삭제했습니다.\n"
                         "마스터 총매출 {}원\n백업·감사기록 경로는 하단에 표시됩니다.".format(
                             len(plan.normal), len(plan.canceled), money_text(plan.total_after)))
        self._update_buttons()

    def _on_failure(self, message):
        self._add_log("중단: " + message)
        if self.job and self.job.mode == "connect":
            self.connection.setText("● DB 연결 실패 · 설정 및 서비스 확인")
            self.connection.setToolTip(message)
            self.connection.setStyleSheet("color:#bf343a; font-weight:600; font-size:9pt")
        self.plan = None
        self._dialog("작업 중단 · DB 상태 재확인", message, "warning")
        self._update_buttons()

    def _display_plan(self, plan):
        self.payments.setRowCount(0)
        rows = sorted(plan.normal + plan.canceled, key=lambda p: (p["BILL_NO"], p["PAY_SEQ"]))
        kinds = {"01": "현금", "02": "카드", "03": "외상", "04": "상품권"}
        for index, payment in enumerate(rows):
            self.payments.insertRow(index)
            canceled = payment["CANCEL_YN"] == "Y"
            values = (payment["BILL_NO"], "삭제(Y)" if canceled else "유지(N)",
                      kinds.get(payment["PAY_KIND"], payment["PAY_KIND"]),
                      money_text(payment["PAY_AMT"]), money_text(payment["VAT"]),
                      str(payment["PAY_SEQ"]))
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setToolTip(value)
                item.setBackground(QColor("#ffe8e7" if canceled else "#e7f7ed"))
                if canceled:
                    item.setForeground(QColor("#a43a35"))
                if column in (3, 4, 5):
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.payments.setItem(index, column, item)

        total = "총매출 {} → {}원".format(
            money_text(plan.master_before["SAL_AMT"]), money_text(plan.master_after["SAL_AMT"]))
        vat = "부가세 {} → {}원".format(
            money_text(plan.master_before["VAT"]), money_text(plan.master_after["VAT"]))
        changes = ["{} {}→{}".format(label, money_text(plan.master_before[key]),
                                      money_text(plan.master_after[key]))
                   for key, label in (("CASH", "현금"), ("CARD", "카드"), ("CRE_AMT", "외상"), ("GCARD", "상품권"))
                   if plan.master_before[key] != plan.master_after[key]]
        self.summary.setText(
            "{}  POS {} / SEQ {}  ·  정상 {}건 / 취소 {}건\n".format(
                plan.sal_ymd, plan.pos_no, plan.sal_seq, len(plan.normal), len(plan.canceled)) +
            "{}  |  {}".format(total, vat) +
            ("\n" + "  /  ".join(changes) if changes else "  ·  마스터 집계 확인됨")
        )
        self.summary.setToolTip(
            "주문 할인 합계 {}원 / SVC {}원 / SVC_CHARGE {}원 유지 / OS_TRANS 기존 {}건 (복구 후 동기화 확인)".format(
                money_text(sum(decimal(plan.order_summary.get(k)) for k in
                               ("MENU_DC", "POINT_DC", "CODE_DC", "PROM_DC")) if plan.order_summary else 0),
                money_text(plan.master_before["SVC"]),
                money_text(plan.master_before["SVC_CHARGE"]), plan.trans_count))
        if plan.trans_count:
            self._add_log("OS_TRANS 기존 {}건 보존 · 복구 후 동기화 확인 필요".format(plan.trans_count))
        self._add_log("조회 완료 · 정상 {}건 / 취소 {}건".format(len(plan.normal), len(plan.canceled)))
        self._update_buttons()

    def _confirm_repair(self):
        if self.plan is None or not self.execute_btn.isEnabled():
            return
        plan = self.plan
        if self._dialog("관리자 암호 확인", "취소 결제 {}건 삭제 · 정상 {}건 유지\n"
                        "백업 후 DB에 적용합니다.".format(
                            len(plan.canceled), len(plan.normal)), "pin") != QDialog.Accepted:
            return
        self._add_log("관리자 확인 완료 · 전체 DB 백업 시작")
        self._start_job("repair", plan.root, plan.fingerprint)

    def closeEvent(self, event):
        if self.job is not None and self.job.isRunning() and self.job.mode == "repair":
            self._dialog("작업 진행 중", "DB 작업이 끝난 후 종료해 주세요.", "warning")
            event.ignore()
        elif self.job is not None and self.job.isRunning():
            event.ignore()
            if not self._close_when_job_idle:
                self._close_when_job_idle = True
                self.job.finished.connect(self._close_after_read_job)
        else:
            event.accept()
            self.closed.emit()

    def _close_after_read_job(self):
        self._close_when_job_idle = False
        QTimer.singleShot(0, self.close)


def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "MetaManager.MetaSalesRepair.Firebird25")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setFont(QFont("Malgun Gothic", 9))
    app.setWindowIcon(QIcon(asset_path("MetaManager.ico")))
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
