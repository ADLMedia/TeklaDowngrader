# -*- coding: utf-8 -*-
import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QPushButton,
    QStackedLayout, QVBoxLayout, QWidget,
)

from .. import theme


def _repolish(w):
    w.style().unpolish(w)
    w.style().polish(w)
    w.update()


class ModelDropCard(QFrame):
    """İki durumlu ana kart: boş (bırak alanı) ve model seçilmiş."""

    folder_dropped = Signal(str)
    browse_requested = Signal()
    warning_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setAcceptDrops(True)
        self.setMinimumHeight(176)
        sh = QGraphicsDropShadowEffect(self)
        sh.setBlurRadius(20)
        sh.setOffset(0, 4)
        sh.setColor(QColor(17, 24, 39, 14))
        self.setGraphicsEffect(sh)

        self.stack = QStackedLayout(self)
        self.stack.setContentsMargins(0, 0, 0, 0)
        self.stack.addWidget(self._build_empty())
        self.stack.addWidget(self._build_loaded())

    # ---------------------------------------------------------- sayfalar
    def _build_empty(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(16, 16, 16, 16)
        self.zone = QFrame()
        self.zone.setObjectName("dropzone")
        lay = QVBoxLayout(self.zone)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(8)
        lay.addStretch(1)
        icon = QLabel()
        icon.setPixmap(theme.svg_pixmap("upload", theme.COLORS["TEXT_MUTED"], 28))
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text = QLabel("Model klasörünü buraya bırak")
        text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn = QPushButton("veya seç")
        btn.setObjectName("link")
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.clicked.connect(self.browse_requested)
        lay.addWidget(icon)
        lay.addWidget(text)
        lay.addWidget(btn, 0, Qt.AlignmentFlag.AlignHCenter)
        lay.addStretch(1)
        outer.addWidget(self.zone)
        return page

    def _build_loaded(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(16)

        top = QHBoxLayout()
        top.setSpacing(8)
        self.name_lbl = QLabel("")
        self.name_lbl.setObjectName("title")
        self.name_lbl.setMinimumWidth(0)
        self.ver_badge = QLabel("")
        self.ver_badge.setObjectName("badge_info")
        change = QPushButton("Değiştir")
        change.setObjectName("link")
        change.setCursor(Qt.CursorShape.PointingHandCursor)
        change.clicked.connect(self.browse_requested)
        top.addWidget(self.name_lbl, 0)
        top.addWidget(self.ver_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        top.addStretch(1)
        top.addWidget(change)
        lay.addLayout(top)

        nums = QHBoxLayout()
        nums.setSpacing(32)
        self.num_labels = {}
        for key, title in (("parts", "Parça"), ("bolts", "Cıvata"), ("macros", "Makro")):
            col = QVBoxLayout()
            col.setSpacing(0)
            n = QLabel("–")
            n.setObjectName("number")
            t = QLabel(title)
            t.setObjectName("muted")
            col.addWidget(n)
            col.addWidget(t)
            nums.addLayout(col)
            self.num_labels[key] = n
        nums.addStretch(1)
        lay.addLayout(nums)

        badge_row = QHBoxLayout()
        self.warn_btn = QPushButton("")
        self.warn_btn.setObjectName("badge_warn")
        self.warn_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.warn_btn.clicked.connect(self.warning_clicked)
        self.err_lbl = QLabel("")
        self.err_lbl.setObjectName("badge_err")
        self.status_lbl = QLabel("Analiz ediliyor...")
        self.status_lbl.setObjectName("muted")
        badge_row.addWidget(self.warn_btn)
        badge_row.addWidget(self.err_lbl)
        badge_row.addWidget(self.status_lbl)
        badge_row.addStretch(1)
        lay.addLayout(badge_row)
        lay.addStretch(1)
        for w in (self.warn_btn, self.err_lbl):
            w.hide()
        return page

    # ---------------------------------------------------------- durumlar
    def show_empty(self):
        self.stack.setCurrentIndex(0)

    def show_scanning(self, folder):
        self.name_lbl.setText(os.path.basename(os.path.normpath(folder)))
        self.ver_badge.hide()
        for k in self.num_labels.values():
            k.setText("–")
        self.warn_btn.hide()
        self.err_lbl.hide()
        self.status_lbl.setText("Analiz ediliyor...")
        self.status_lbl.show()
        self.stack.setCurrentIndex(1)

    def show_info(self, info):
        self.status_lbl.hide()
        self.name_lbl.setText(info.get("model_name", self.name_lbl.text()))
        if info.get("supported"):
            self.ver_badge.setText(info.get("tekla_hint", "Tekla"))
            self.ver_badge.show()
            self.num_labels["parts"].setText(f"{info['parts']:,}".replace(",", "."))
            self.num_labels["bolts"].setText(f"{info['bolts']:,}".replace(",", "."))
            self.num_labels["macros"].setText(f"{info['macros_total']:,}".replace(",", "."))
            unsup = info.get("macros_unsupported", 0)
            if unsup > 0:
                self.warn_btn.setText(f"{unsup} makro patlatılacak")
                self.warn_btn.show()
            elif info.get("is_locked"):
                self.warn_btn.setText("Model Tekla'da açık")
                self.warn_btn.show()
            else:
                self.warn_btn.hide()
            self.err_lbl.hide()
        else:
            self.ver_badge.hide()
            for k in self.num_labels.values():
                k.setText("–")
            self.warn_btn.hide()
            reason = info.get("reason", "Desteklenmiyor")
            short = "Zaten v19.0" if "zaten" in reason.lower() else "Desteklenmeyen model"
            self.err_lbl.setText(short)
            self.err_lbl.setToolTip(reason)
            self.err_lbl.show()
        self.stack.setCurrentIndex(1)

    # ---------------------------------------------------------- sürükle-bırak
    def _set_drag(self, on):
        self.setProperty("drag", "true" if on else "false")
        self.zone.setProperty("drag", "true" if on else "false")
        _repolish(self)
        _repolish(self.zone)

    @staticmethod
    def _folder_from(event):
        md = event.mimeData()
        if md.hasUrls():
            for u in md.urls():
                p = u.toLocalFile()
                if p and os.path.isdir(p):
                    return p
        return None

    def dragEnterEvent(self, e):
        if self._folder_from(e):
            e.acceptProposedAction()
            self._set_drag(True)
        else:
            e.ignore()

    def dragLeaveEvent(self, e):
        self._set_drag(False)

    def dropEvent(self, e):
        self._set_drag(False)
        p = self._folder_from(e)
        if p:
            e.acceptProposedAction()
            self.folder_dropped.emit(p)
