# -*- coding: utf-8 -*-
import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QPushButton,
    QStackedLayout, QVBoxLayout, QWidget,
)

from .. import i18n, theme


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

        self._last_info = None
        self.stack = QStackedLayout(self)
        self.stack.setContentsMargins(0, 0, 0, 0)
        self.stack.addWidget(self._build_empty())
        self.stack.addWidget(self._build_loaded())
        self.retranslate_ui()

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
        self.empty_text = QLabel()
        self.empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_btn = QPushButton()
        self.empty_btn.setObjectName("link")
        self.empty_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.empty_btn.clicked.connect(self.browse_requested)
        lay.addWidget(icon)
        lay.addWidget(self.empty_text)
        lay.addWidget(self.empty_btn, 0, Qt.AlignmentFlag.AlignHCenter)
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
        self.change_btn = QPushButton()
        self.change_btn.setObjectName("link")
        self.change_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.change_btn.clicked.connect(self.browse_requested)
        top.addWidget(self.name_lbl, 0)
        top.addWidget(self.ver_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        top.addStretch(1)
        top.addWidget(self.change_btn)
        lay.addLayout(top)

        nums = QHBoxLayout()
        nums.setSpacing(32)
        self.num_labels = {}
        self.title_labels = {}
        for key in ("parts", "bolts", "macros"):
            col = QVBoxLayout()
            col.setSpacing(0)
            n = QLabel("–")
            n.setObjectName("number")
            t = QLabel()
            t.setObjectName("muted")
            col.addWidget(n)
            col.addWidget(t)
            nums.addLayout(col)
            self.num_labels[key] = n
            self.title_labels[key] = t
        nums.addStretch(1)
        lay.addLayout(nums)

        badge_row = QHBoxLayout()
        self.warn_btn = QPushButton("")
        self.warn_btn.setObjectName("badge_warn")
        self.warn_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.warn_btn.clicked.connect(self.warning_clicked)
        self.err_lbl = QLabel("")
        self.err_lbl.setObjectName("badge_err")
        self.status_lbl = QLabel()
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
        self._last_info = None
        self.stack.setCurrentIndex(0)

    def show_scanning(self, folder):
        self._last_info = None
        self.name_lbl.setText(os.path.basename(os.path.normpath(folder)))
        self.ver_badge.hide()
        for k in self.num_labels.values():
            k.setText("–")
        self.warn_btn.hide()
        self.err_lbl.hide()
        self.status_lbl.setText(i18n.tr("analyzing"))
        self.status_lbl.show()
        self.stack.setCurrentIndex(1)

    def show_info(self, info):
        self._last_info = info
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
                self.warn_btn.setText(i18n.tr("macros_to_explode", n=unsup))
                self.warn_btn.show()
            elif info.get("is_locked"):
                self.warn_btn.setText(i18n.tr("model_open_in_tekla"))
                self.warn_btn.show()
            elif info.get("drawings"):
                self.warn_btn.setText(i18n.tr("drawings_not_transferred", n=info["drawings"]))
                self.warn_btn.show()
            else:
                self.warn_btn.hide()
            self.err_lbl.hide()
        else:
            self.ver_badge.hide()
            for k in self.num_labels.values():
                k.setText("–")
            self.warn_btn.hide()
            reason = info.get("reason", i18n.tr("unsupported_model"))
            rl = reason.lower()
            short = i18n.tr("already_v19") if ("zaten" in rl or "already" in rl) else i18n.tr("unsupported_model")
            self.err_lbl.setText(short)
            self.err_lbl.setToolTip(reason)
            self.err_lbl.show()
        self.stack.setCurrentIndex(1)

    def retranslate_ui(self):
        self.empty_text.setText(i18n.tr("drop_prompt"))
        self.empty_btn.setText(i18n.tr("or_browse"))
        self.change_btn.setText(i18n.tr("change"))
        for key in ("parts", "bolts", "macros"):
            self.title_labels[key].setText(i18n.tr(key))
        self.status_lbl.setText(i18n.tr("analyzing"))
        if self._last_info is not None:
            self.show_info(self._last_info)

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
