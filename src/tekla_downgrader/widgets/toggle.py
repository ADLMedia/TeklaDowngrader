# -*- coding: utf-8 -*-
from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, Qt, QSize
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QAbstractButton, QHBoxLayout, QLabel, QWidget

from .. import theme


class PillToggle(QAbstractButton):
    """40x22 pill anahtar, 150ms yumuşak animasyon."""

    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(checked)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(40, 22)
        self._pos = 1.0 if checked else 0.0
        self._anim = QPropertyAnimation(self, b"knob_pos", self)
        self._anim.setDuration(150)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate)

    def sizeHint(self):
        return QSize(40, 22)

    def _animate(self, on):
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if on else 0.0)
        self._anim.start()

    def get_knob_pos(self):
        return self._pos

    def set_knob_pos(self, v):
        self._pos = v
        self.update()

    knob_pos = Property(float, get_knob_pos, set_knob_pos)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        off, on = QColor(theme.COLORS["TOGGLE_OFF"]), QColor(theme.COLORS["ACCENT"])
        t = self._pos
        col = QColor(
            int(off.red() + (on.red() - off.red()) * t),
            int(off.green() + (on.green() - off.green()) * t),
            int(off.blue() + (on.blue() - off.blue()) * t),
        )
        if not self.isEnabled():
            col.setAlphaF(0.5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(col)
        p.drawRoundedRect(QRectF(0, 0, 40, 22), 11, 11)
        p.setBrush(QColor("#FFFFFF"))
        x = 3 + t * (40 - 16 - 6)
        p.drawEllipse(QRectF(x, 3, 16, 16))


class ToggleRow(QWidget):
    """Etiket solda, anahtar sağda; satırın her yeri tıklanabilir."""

    def __init__(self, text, checked=False, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 8, 0, 8)
        lay.setSpacing(16)
        self.label = QLabel(text)
        self.toggle = PillToggle(checked)
        lay.addWidget(self.label, 1)
        lay.addWidget(self.toggle, 0, Qt.AlignmentFlag.AlignVCenter)

    def isChecked(self):
        return self.toggle.isChecked()

    def setChecked(self, v):
        self.toggle.setChecked(v)

    def setText(self, text):
        self.label.setText(text)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.toggle.toggle()
        super().mouseReleaseEvent(e)
