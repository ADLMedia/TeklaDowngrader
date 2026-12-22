# -*- coding: utf-8 -*-
"""Tema: renk jetonları, tek QSS dizesi, SVG çizgi ikonlar."""

import os
import sys

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

# ---------------------------------------------------------------- renkler
LIGHT_THEME = {
    "BG": "#F7F8FA",
    "CARD": "#FFFFFF",
    "BORDER": "#E5E7EB",
    "TEXT_PRIMARY": "#111827",
    "TEXT_SECONDARY": "#6B7280",
    "TEXT_MUTED": "#9CA3AF",
    "ACCENT": "#0D9488",
    "ACCENT_HOVER": "#0F766E",
    "DROP_TINT": "#F0FDFA",
    "SUCCESS": "#16A34A",
    "SUCCESS_BG": "#F0FDF4",
    "WARNING": "#D97706",
    "WARNING_BG": "#FFFBEB",
    "ERROR": "#DC2626",
    "ERROR_BG": "#FEF2F2",
    "DISABLED_BG": "#E5E7EB",
    "DISABLED_FG": "#9CA3AF",
    "TOGGLE_OFF": "#D1D5DB",
    "SECONDARY_HOVER": "#F3F4F6",
}

# Aktif tema (ileride koyu tema: bu sözlüğü değiştirmek yeterli)
COLORS = dict(LIGHT_THEME)

FONT_UI = '"Segoe UI Variable", "Segoe UI"'
FONT_MONO = '"Cascadia Mono", "Consolas"'
FS_TITLE, FS_BODY, FS_SMALL = 20, 14, 12  # yalnızca 3 yazı boyutu


def resource_path(rel_path):
    base = getattr(sys, "_MEIPASS", os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
    return os.path.join(base, rel_path)


def build_qss(c=None):
    c = c or COLORS
    return f"""
* {{ font-family: {FONT_UI}; font-size: {FS_BODY}px; color: {c['TEXT_PRIMARY']}; }}
QMainWindow, QWidget#root {{ background: {c['BG']}; }}
QLabel {{ background: transparent; }}
QLabel#title {{ font-size: {FS_TITLE}px; font-weight: 600; }}
QLabel#appname {{ font-weight: 600; }}
QLabel#small {{ font-size: {FS_SMALL}px; color: {c['TEXT_SECONDARY']}; }}
QLabel#muted {{ font-size: {FS_SMALL}px; color: {c['TEXT_MUTED']}; }}
QLabel#number {{ font-family: {FONT_MONO}; font-size: {FS_TITLE}px; font-weight: 600; }}
QLabel#mono {{ font-family: {FONT_MONO}; font-size: {FS_SMALL}px; color: {c['TEXT_SECONDARY']}; }}

QFrame#card {{ background: {c['CARD']}; border: 1px solid {c['BORDER']}; border-radius: 16px; }}
QFrame#card[drag="true"] {{ background: {c['DROP_TINT']}; border: 1px solid {c['ACCENT']}; }}
QFrame#dropzone {{ background: transparent; border: 1px dashed {c['BORDER']}; border-radius: 12px; }}
QFrame#dropzone[drag="true"] {{ border: 1px dashed {c['ACCENT']}; }}

QPushButton {{ background: transparent; border: none; }}
QPushButton#iconbtn {{ border-radius: 8px; }}
QPushButton#iconbtn:hover {{ background: {c['SECONDARY_HOVER']}; }}
QPushButton#iconbtn[active="true"] {{ background: {c['SECONDARY_HOVER']}; }}
QPushButton#link {{ font-size: {FS_SMALL}px; color: {c['ACCENT']}; padding: 4px 8px; border-radius: 8px; }}
QPushButton#link:hover {{ background: {c['DROP_TINT']}; }}
QPushButton#linkmuted {{ font-size: {FS_SMALL}px; color: {c['TEXT_MUTED']}; padding: 4px 8px; border-radius: 8px; }}
QPushButton#linkmuted:hover {{ color: {c['TEXT_SECONDARY']}; }}

QPushButton#primary {{ background: {c['ACCENT']}; color: #FFFFFF; border-radius: 12px; font-weight: 600; min-height: 48px; max-height: 48px; }}
QPushButton#primary:hover {{ background: {c['ACCENT_HOVER']}; }}
QPushButton#primary:disabled {{ background: {c['DISABLED_BG']}; color: {c['DISABLED_FG']}; }}
QPushButton#done {{ background: {c['SUCCESS']}; color: #FFFFFF; border-radius: 12px; font-weight: 600; min-height: 48px; max-height: 48px; }}
QPushButton#secondary {{ background: {c['CARD']}; border: 1px solid {c['BORDER']}; border-radius: 12px; min-height: 46px; max-height: 46px; padding: 0 16px; }}
QPushButton#secondary:hover {{ background: {c['SECONDARY_HOVER']}; }}

QLineEdit {{ background: {c['CARD']}; border: 1px solid {c['BORDER']}; border-radius: 12px; padding: 0 16px;
             min-height: 40px; max-height: 40px; font-family: {FONT_MONO}; font-size: {FS_BODY}px; selection-background-color: {c['ACCENT']}; }}
QLineEdit:focus {{ border: 1px solid {c['ACCENT']}; }}

QComboBox {{ background: {c['CARD']}; border: 1px solid {c['BORDER']}; border-radius: 12px; padding: 0 14px;
             min-height: 40px; max-height: 40px; font-size: {FS_BODY}px; }}
QComboBox:focus, QComboBox:on {{ border: 1px solid {c['ACCENT']}; }}
QComboBox::drop-down {{ border: none; width: 28px; }}
QComboBox QAbstractItemView {{ background: {c['CARD']}; border: 1px solid {c['BORDER']}; border-radius: 8px;
                               selection-background-color: {c['DROP_TINT']}; selection-color: {c['ACCENT']};
                               padding: 4px; outline: 0; }}

QLabel#badge_info {{ background: {c['DROP_TINT']}; color: {c['ACCENT']}; border-radius: 10px; padding: 2px 8px; font-size: {FS_SMALL}px; }}
QPushButton#badge_warn {{ background: {c['WARNING_BG']}; color: {c['WARNING']}; border-radius: 12px; padding: 4px 12px; font-size: {FS_SMALL}px; }}
QPushButton#badge_warn:hover {{ background: #FEF3C7; }}
QLabel#badge_err {{ background: {c['ERROR_BG']}; color: {c['ERROR']}; border-radius: 12px; padding: 4px 12px; font-size: {FS_SMALL}px; }}

QProgressBar {{ background: {c['DISABLED_BG']}; border: none; border-radius: 3px; max-height: 6px; min-height: 6px; }}
QProgressBar::chunk {{ background: {c['ACCENT']}; border-radius: 3px; }}

QFrame#drawer {{ background: {c['CARD']}; border-left: 1px solid {c['BORDER']}; }}
QPlainTextEdit {{ background: {c['CARD']}; border: none; font-family: {FONT_MONO}; font-size: {FS_SMALL}px; }}
QMessageBox {{ background: {c['CARD']}; }}
QDialog {{ background: {c['CARD']}; }}
QScrollBar:vertical {{ width: 8px; background: transparent; }}
QScrollBar::handle:vertical {{ background: {c['BORDER']}; border-radius: 4px; min-height: 24px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""


# ---------------------------------------------------------------- ikonlar
_SVG = {
    "log": '<path d="M5 4h14v16H5z"/><path d="M9 9h6M9 13h6M9 17h3"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
    "upload": '<path d="M12 19V5"/><path d="M6 11l6-6 6 6"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "chevron_down": '<path d="M6 9l6 6 6-6"/>',
    "chevron_up": '<path d="M6 15l6-6 6 6"/>',
    "check": '<path d="M5 12l5 5 9-10"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
}


def _svg_bytes(name, color):
    body = _SVG[name]
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    ).encode("utf-8")


def svg_pixmap(name, color, size=18):
    from PySide6.QtWidgets import QApplication
    dpr = 2.0
    try:
        scr = QApplication.primaryScreen()
        if scr:
            dpr = max(1.0, scr.devicePixelRatio())
    except Exception:
        pass
    px = int(size * dpr)
    pm = QPixmap(px, px)
    pm.fill(Qt.GlobalColor.transparent)
    r = QSvgRenderer(QByteArray(_svg_bytes(name, color)))
    p = QPainter(pm)
    r.render(p)
    p.end()
    pm.setDevicePixelRatio(dpr)
    return pm


def svg_icon(name, color, size=18):
    return QIcon(svg_pixmap(name, color, size))
