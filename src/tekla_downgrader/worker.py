# -*- coding: utf-8 -*-
"""Arka plan iş parçacıkları: model analizi ve dönüştürme."""

import traceback

from PySide6.QtCore import QThread, Signal

from . import engine as td
from . import i18n


class ScanWorker(QThread):
    finished_scan = Signal(str, dict)

    def __init__(self, folder, parent=None):
        super().__init__(parent)
        self.folder = folder

    def run(self):
        try:
            info = td.inspect_model_folder(self.folder)
        except Exception as exc:
            info = {"supported": False, "reason": i18n.tr("scan_error", err=exc)}
        self.finished_scan.emit(self.folder, info)


class ConvertWorker(QThread):
    progress_changed = Signal(int, str)
    log_emitted = Signal(str, str)
    succeeded = Signal(dict)
    failed = Signal(str, str)

    def __init__(self, src, dst, options, parent=None):
        super().__init__(parent)
        self.src, self.dst, self.options = src, dst, options

    def run(self):
        try:
            stats = td.downgrade_model_folder(
                self.src,
                self.dst,
                progress_cb=lambda p, m: self.progress_changed.emit(int(p), str(m)),
                options=self.options,
                log_cb=lambda lvl, msg: self.log_emitted.emit(lvl, msg),
            )
            self.succeeded.emit(stats)
        except Exception as exc:
            tb = traceback.format_exc()
            td.write_log(f"[EXCEPTION]\n{tb}")
            self.failed.emit(str(exc), tb)
