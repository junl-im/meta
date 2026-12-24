"""Consistent branded warning, choice, and completion dialogs."""
from PyQt5.QtCore import QEvent, Qt, QTimer
from PyQt5.QtWidgets import (QDialog, QFrame, QHBoxLayout, QLabel,
                             QPushButton, QVBoxLayout)


COLORS = {
    "warning": ("#ad5b00", "#fff2dd", "#d57900"),
    "danger": ("#c60000", "#ffe9e9", "#d11919"),
    "success": ("#176a43", "#e9f7ef", "#208454"),
    "info": ("#17618a", "#eaf4fb", "#2179a9"),
}


class AppDialog(QDialog):
    def __init__(self, parent, title, message, kind="warning", confirm=False,
                 folder=None, blink=False):
        super().__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowModality(Qt.ApplicationModal)
        self._drag_origin = None
        compact = not folder and len(message) <= 150
        width = 340 if compact else 530
        ink, pale, accent = COLORS[kind]
        root = QVBoxLayout(self)
        root.setContentsMargins(9, 9, 9, 9)
        card = QFrame()
        card.setObjectName("dialogCard")
        card.setStyleSheet(
            "QFrame#dialogCard{background:white;border:2px solid %s;border-radius:13px;}"
            "QLabel{border:0;background:transparent;color:#263d52;font-family:'Malgun Gothic';}"
            "QPushButton{border:1px solid #c9d9e4;background:#f2f6f9;color:#35546d;"
            "border-radius:7px;padding:8px 18px;font-family:'Malgun Gothic';font-weight:600;}"
            "QPushButton:hover{background:#e6f0f7;}"
            "QPushButton#primary{background:%s;border:1px solid %s;color:white;}"
            "QPushButton#primary:hover{background:%s;}" % (
                "#e28080" if kind == "danger" else "#d4e1eb", accent, accent, ink))
        root.addWidget(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 19)
        layout.setSpacing(11)
        top = QHBoxLayout()
        top.addStretch()
        badge = QLabel("!" if kind in ("warning", "danger") else "✓")
        badge.setAlignment(Qt.AlignCenter)
        badge.setFixedSize(31, 31)
        badge.setStyleSheet("background:%s;color:%s;border-radius:15px;font-size:15pt;font-weight:bold;" % (pale, ink))
        if blink:
            self._warning_bright = False
            self._warning_timer = QTimer(self)
            def pulse_warning():
                self._warning_bright = not self._warning_bright
                bg = "#d11919" if self._warning_bright else pale
                fg = "white" if self._warning_bright else ink
                badge.setStyleSheet("background:%s;color:%s;border-radius:15px;font-size:15pt;font-weight:bold;" % (bg, fg))
            self._warning_timer.timeout.connect(pulse_warning)
            self._warning_timer.start(700)
        top.addWidget(badge)
        heading = QLabel(title)
        heading.setStyleSheet("color:%s;font-size:14pt;font-weight:bold;" % ink)
        top.addWidget(heading)
        top.addStretch()
        layout.addLayout(top)
        for handle in (card, badge, heading):
            handle.installEventFilter(self)
        line = QFrame()
        line.setFixedHeight(2)
        line.setStyleSheet("background:%s;border:0;" % pale)
        layout.addWidget(line)
        body = QLabel(message)
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        body.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.setStyleSheet("font-size:10pt;line-height:1.45;")
        layout.addWidget(body, 1)
        if folder:
            path_label = QLabel("결과 폴더\n" + str(folder))
            path_label.setWordWrap(True)
            path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
            path_label.setStyleSheet("color:#527189;font-size:9pt;")
            layout.addWidget(path_label)
        buttons = QHBoxLayout()
        buttons.addStretch()
        primary = QPushButton("확인")
        primary.setObjectName("primary")
        primary.setFixedWidth(90)
        primary.clicked.connect(self.accept)
        buttons.addWidget(primary)
        if confirm:
            cancel = QPushButton("취소")
            cancel.setFixedWidth(90)
            cancel.clicked.connect(self.reject)
            buttons.addWidget(cancel)
        buttons.addStretch()
        layout.addLayout(buttons)
        text_height = body.fontMetrics().boundingRect(
            0, 0, width - 68, 10000, Qt.TextWordWrap, message).height()
        folder_height = 0 if not folder else 50 + path_label.fontMetrics().boundingRect(
            0, 0, width - 68, 10000, Qt.TextWordWrap, str(folder)).height()
        self.setFixedSize(width, max(205 if compact else 305,
                                     text_height + folder_height + 175))

    def eventFilter(self, watched, event):
        if event.type() == QEvent.MouseButtonPress and event.button() == Qt.LeftButton:
            self._drag_origin = event.globalPos() - self.frameGeometry().topLeft()
            return True
        if event.type() == QEvent.MouseMove and self._drag_origin is not None:
            self.move(event.globalPos() - self._drag_origin)
            return True
        if event.type() == QEvent.MouseButtonRelease and self._drag_origin is not None:
            self._drag_origin = None
            return True
        return super().eventFilter(watched, event)


def show_alert(parent, title, message, kind="warning", folder=None, blink=False):
    AppDialog(parent, title, message, kind=kind, folder=folder, blink=blink).exec_()


def ask_choice(parent, title, message, kind="warning"):
    return AppDialog(parent, title, message, kind=kind, confirm=True).exec_() == QDialog.Accepted
