# -*- coding: utf-8 -*-
from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QPoint, Qt
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton, QVBoxLayout,
)

from .. import i18n, theme

DRAWER_W = 360


class LogDrawer(QFrame):
    """Sağdan kayarak açılan 360px günlük paneli (ana pencerenin çocuğu)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("drawer")
        self.setFixedWidth(DRAWER_W)
        self._open = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        head = QHBoxLayout()
        head.setContentsMargins(24, 0, 16, 0)
        head.setSpacing(8)
        self.title_lbl = QLabel()
        self.title_lbl.setObjectName("appname")
        head.addWidget(self.title_lbl, 1)
        self.copy_btn = self._icon_btn("copy")
        self.close_btn = self._icon_btn("close")
        self.copy_btn.clicked.connect(self._copy)
        self.close_btn.clicked.connect(self.close_drawer)
        head.addWidget(self.copy_btn)
        head.addWidget(self.close_btn)
        head_w = QFrame()
        head_w.setFixedHeight(56)
        head_w.setLayout(head)
        lay.addWidget(head_w)

        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setFrameShape(QFrame.Shape.NoFrame)
        self.text.setContentsMargins(16, 0, 16, 16)
        lay.addWidget(self.text, 1)

        self._anim = QPropertyAnimation(self, b"pos", self)
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.finished.connect(self._after_anim)
        self.retranslate_ui()
        self.hide()

    def retranslate_ui(self):
        self.title_lbl.setText(i18n.tr("logs"))
        self.copy_btn.setToolTip(i18n.tr("copy"))
        self.close_btn.setToolTip(i18n.tr("close"))

    @staticmethod
    def _icon_btn(name):
        b = QPushButton()
        b.setObjectName("iconbtn")
        b.setFixedSize(32, 32)
        b.setIcon(theme.svg_icon(name, theme.COLORS["TEXT_SECONDARY"], 18))
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        return b

    # ------------------------------------------------------------ günlük
    def append(self, level, message):
        color = {
            "warn": theme.COLORS["WARNING"],
            "error": theme.COLORS["ERROR"],
            "success": theme.COLORS["SUCCESS"],
        }.get(level, theme.COLORS["TEXT_PRIMARY"])
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        cur = self.text.textCursor()
        cur.movePosition(QTextCursor.MoveOperation.End)
        cur.insertText(message + "\n", fmt)
        self.text.setTextCursor(cur)
        self.text.ensureCursorVisible()

    def _copy(self):
        QApplication.clipboard().setText(self.text.toPlainText())

    # ------------------------------------------------------------ animasyon
    def is_open(self):
        return self._open

    def _geometry_y(self):
        return 0

    def open_drawer(self):
        if self._open:
            return
        self._open = True
        p = self.parentWidget()
        self.setFixedHeight(p.height())
        self.move(p.width(), 0)
        self.show()
        self.raise_()
        self._anim.stop()
        self._anim.setStartValue(QPoint(p.width(), 0))
        self._anim.setEndValue(QPoint(p.width() - DRAWER_W, 0))
        self._anim.start()

    def close_drawer(self):
        if not self._open:
            return
        self._open = False
        p = self.parentWidget()
        self._anim.stop()
        self._anim.setStartValue(self.pos())
        self._anim.setEndValue(QPoint(p.width(), 0))
        self._anim.start()

    def toggle(self):
        self.close_drawer() if self._open else self.open_drawer()

    def _after_anim(self):
        if not self._open:
            self.hide()

    def reposition(self):
        p = self.parentWidget()
        self.setFixedHeight(p.height())
        if self._open:
            self._anim.stop()
            self.move(p.width() - DRAWER_W, 0)
