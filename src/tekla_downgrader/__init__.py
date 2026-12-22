# -*- coding: utf-8 -*-
"""Tekla Downgrader package."""

__version__ = "1.1.0"


def app_main():
    import os
    import sys

    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QApplication

    from . import theme
    from .main_window import MainWindow

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("Tekla Downgrader")
    app.setApplicationVersion(__version__)
    font = QFont("Segoe UI Variable")
    font.setStyleHint(QFont.StyleHint.SansSerif)
    font.setPixelSize(theme.FS_BODY)
    app.setFont(font)
    app.setStyleSheet(theme.build_qss())
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
