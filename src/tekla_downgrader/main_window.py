# -*- coding: utf-8 -*-
import ctypes
import os

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy,
    QStackedWidget, QVBoxLayout, QWidget,
)

from . import __version__, i18n, theme
from .widgets import LogDrawer, ModelDropCard, ToggleRow
from .worker import ConvertWorker, ScanWorker

C = theme.COLORS


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tekla Downgrader")
        self.resize(760, 560)
        self.setMinimumSize(680, 520)
        ico = theme.resource_path(os.path.join("assets", "app_icon.ico"))
        if os.path.isfile(ico):
            self.setWindowIcon(QIcon(ico))

        self._info = None
        self._stats = None
        self._scan_worker = None
        self._conv_worker = None
        self._src = ""
        self._adv_open = False
        self._last_pct = 0
        i18n.load_saved_language()

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_topbar())
        outer.addWidget(self._build_body(), 1)
        outer.addWidget(self._build_bottombar())

        self.drawer = LogDrawer(root)
        self._wire()
        self.retranslate_ui()
        self._set_state("idle")

    # ================================================================ UI
    def _centered(self, widget, margins=(24, 0, 24, 0)):
        wrap = QWidget()
        h = QHBoxLayout(wrap)
        h.setContentsMargins(*margins)
        h.addStretch(1)
        widget.setMaximumWidth(640)
        widget.setSizePolicy(QSizePolicy.Policy.Expanding, widget.sizePolicy().verticalPolicy())
        h.addWidget(widget, 100)
        h.addStretch(1)
        return wrap

    def _icon_btn(self, name, tip):
        b = QPushButton()
        b.setObjectName("iconbtn")
        b.setFixedSize(32, 32)
        b.setIcon(theme.svg_icon(name, C["TEXT_SECONDARY"], 18))
        b.setToolTip(tip)
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        return b

    def _build_topbar(self):
        inner = QWidget()
        inner.setFixedHeight(56)
        h = QHBoxLayout(inner)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(8)
        logo = QLabel()
        from PySide6.QtGui import QPixmap
        lp = theme.resource_path(os.path.join("assets", "app_logo.png"))
        if os.path.isfile(lp):
            pm = QPixmap(lp).scaled(24, 24, Qt.AspectRatioMode.KeepAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
            logo.setPixmap(pm)
        name = QLabel("Tekla Downgrader")
        name.setObjectName("appname")
        self.btn_log = self._icon_btn("log", "Günlük")
        self.btn_gear = self._icon_btn("settings", "Ayarlar")
        h.addWidget(logo)
        h.addWidget(name)
        h.addStretch(1)
        h.addWidget(self.btn_log)
        h.addWidget(self.btn_gear)
        return self._centered(inner)

    def _build_body(self):
        content = QWidget()
        content.setObjectName("root")
        v = QVBoxLayout(content)
        v.setContentsMargins(0, 8, 0, 24)
        v.setSpacing(24)

        self.card = ModelDropCard()
        v.addWidget(self.card)

        # Hedef
        tgt = QVBoxLayout()
        tgt.setSpacing(8)
        self.dst_lbl = QLabel()
        self.dst_lbl.setObjectName("muted")
        row = QHBoxLayout()
        row.setSpacing(8)
        self.dst_edit = QLineEdit()
        self.btn_dst = QPushButton()
        self.btn_dst.setObjectName("secondary")
        self.btn_dst.setFixedSize(40, 40)
        self.btn_dst.setStyleSheet("QPushButton#secondary{min-height:38px;max-height:38px;padding:0;}")
        self.btn_dst.setIcon(theme.svg_icon("folder", C["TEXT_SECONDARY"], 18))
        self.btn_dst.setCursor(Qt.CursorShape.PointingHandCursor)
        row.addWidget(self.dst_edit, 1)
        row.addWidget(self.btn_dst)
        tgt.addWidget(self.dst_lbl)
        tgt.addLayout(row)
        v.addLayout(tgt)

        # Seçenekler
        opts = QVBoxLayout()
        opts.setSpacing(0)
        self.t_explode = ToggleRow("", True)
        opts.addWidget(self.t_explode)

        self.adv_btn = QPushButton()
        self.adv_btn.setObjectName("linkmuted")
        self.adv_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.adv_btn.setIcon(theme.svg_icon("chevron_down", C["TEXT_MUTED"], 14))
        self.adv_btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        arow = QHBoxLayout()
        arow.setContentsMargins(0, 0, 0, 0)
        arow.addWidget(self.adv_btn, 0, Qt.AlignmentFlag.AlignLeft)
        arow.addStretch(1)
        opts.addLayout(arow)

        self.adv_box = QWidget()
        al = QVBoxLayout(self.adv_box)
        al.setContentsMargins(0, 8, 0, 0)
        al.setSpacing(0)
        self.t_views = ToggleRow("", True)
        self.t_dec = ToggleRow("", True)
        self.t_pl = ToggleRow("", True)
        self.t_all = ToggleRow("", False)
        for t in (self.t_views, self.t_dec, self.t_pl, self.t_all):
            al.addWidget(t)
        self.adv_box.setMaximumHeight(0)
        self.adv_box.setVisible(False)
        opts.addWidget(self.adv_box)
        v.addLayout(opts)
        v.addStretch(1)

        self._adv_anim = QPropertyAnimation(self.adv_box, b"maximumHeight", self)
        self._adv_anim.setDuration(180)
        self._adv_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._adv_anim.finished.connect(self._adv_done)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea{background:transparent;} QScrollArea>QWidget>QWidget{background:transparent;}")
        holder = self._centered(content)
        holder.setObjectName("root")
        scroll.setWidget(holder)
        return scroll

    def _build_bottombar(self):
        inner = QWidget()
        inner.setFixedHeight(48)
        self.bottom = QStackedWidget(inner)
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.bottom)

        # idle
        self.btn_go = QPushButton("v19'a Dönüştür")
        self.btn_go.setObjectName("primary")
        self.btn_go.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bottom.addWidget(self.btn_go)

        # running
        run = QWidget()
        rl = QHBoxLayout(run)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(16)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 100)
        self.pct_lbl = QLabel("%0")
        self.pct_lbl.setObjectName("mono")
        self.pct_lbl.setMinimumWidth(40)
        rl.addWidget(self.progress, 1, Qt.AlignmentFlag.AlignVCenter)
        rl.addWidget(self.pct_lbl)
        self.bottom.addWidget(run)

        # done
        done = QWidget()
        dl = QHBoxLayout(done)
        dl.setContentsMargins(0, 0, 0, 0)
        dl.setSpacing(8)
        self.btn_done = QPushButton("Tamamlandı")
        self.btn_done.setObjectName("done")
        self.btn_done.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open = QPushButton("Klasörü Aç")
        self.btn_open.setObjectName("secondary")
        self.btn_summary = QPushButton("Özet")
        self.btn_summary.setObjectName("secondary")
        for b in (self.btn_open, self.btn_summary):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
        dl.addWidget(self.btn_done, 1)
        dl.addWidget(self.btn_open)
        dl.addWidget(self.btn_summary)
        self.bottom.addWidget(done)

        return self._centered(inner, margins=(24, 8, 24, 24))

    # ============================================================ bağlantı
    def _wire(self):
        self.btn_log.clicked.connect(self.drawer.toggle)
        self.btn_gear.clicked.connect(self._open_settings)
        self.adv_btn.clicked.connect(self._toggle_adv)
        self.btn_dst.clicked.connect(self._browse_dst)
        self.card.browse_requested.connect(self._browse_src)
        self.card.folder_dropped.connect(self._set_source)
        self.card.warning_clicked.connect(self._show_warning)
        self.btn_go.clicked.connect(self._start)
        self.btn_done.clicked.connect(lambda: self._set_state("idle"))
        self.btn_open.clicked.connect(self._open_dst)
        self.btn_summary.clicked.connect(self._show_summary)

    # ============================================================ durum
    def _set_state(self, state):
        self._state = state
        idx = {"idle": 0, "running": 1, "done": 2}[state]
        self.bottom.setCurrentIndex(idx)
        ok = bool(self._info and self._info.get("supported"))
        self.btn_go.setEnabled(ok and state == "idle")
        self.btn_summary.setVisible(
            state == "done" and bool(self._stats and self._stats.get("macros_exploded", 0) > 0)
        )
        busy = state == "running"
        self.card.setEnabled(not busy)
        self.dst_edit.setEnabled(not busy)
        self.btn_dst.setEnabled(not busy)

    def _default_dir(self):
        if self._src and os.path.isdir(self._src):
            return os.path.dirname(self._src)
        return r"C:\TeklaStructuresModels" if os.path.isdir(r"C:\TeklaStructuresModels") else os.path.expanduser("~")

    def retranslate_ui(self):
        app = QApplication.instance()
        if app is not None:
            app.setLayoutDirection(
                Qt.LayoutDirection.RightToLeft if i18n.is_rtl() else Qt.LayoutDirection.LeftToRight
            )
        self.btn_log.setToolTip(i18n.tr("logs"))
        self.btn_gear.setToolTip(i18n.tr("settings"))
        self.dst_lbl.setText(i18n.tr("save_location"))
        self.dst_edit.setPlaceholderText(i18n.tr("target_folder_placeholder"))
        self.t_explode.setText(i18n.tr("opt_explode_unsupported"))
        self.adv_btn.setText(i18n.tr("advanced_settings"))
        self.adv_btn.setLayoutDirection(
            Qt.LayoutDirection.LeftToRight if i18n.is_rtl() else Qt.LayoutDirection.RightToLeft
        )
        self.t_views.setText(i18n.tr("opt_migrate_views"))
        self.t_dec.setText(i18n.tr("opt_fix_decimals"))
        self.t_pl.setText(i18n.tr("opt_fix_plate_profile"))
        self.t_all.setText(i18n.tr("opt_explode_all"))
        self.btn_go.setText(i18n.tr("btn_convert"))
        self.btn_done.setText(i18n.tr("btn_done"))
        self.btn_open.setText(i18n.tr("btn_open_folder"))
        self.btn_summary.setText(i18n.tr("btn_summary"))
        self.pct_lbl.setText(i18n.tr("pct_fmt", pct=self._last_pct))
        self.card.retranslate_ui()
        self.drawer.retranslate_ui()

    def _open_settings(self):
        dlg = QDialog(self)
        dlg.setWindowTitle(i18n.tr("settings"))
        dlg.setMinimumWidth(360)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(16)

        title = QLabel(i18n.tr("settings"))
        title.setObjectName("title")
        lay.addWidget(title)

        lang_box = QVBoxLayout()
        lang_box.setSpacing(8)
        lang_lbl = QLabel(i18n.tr("language"))
        lang_lbl.setObjectName("muted")
        combo = QComboBox()
        cur = i18n.get_language()
        cur_idx = 0
        for idx, (code, native_name, eng_name) in enumerate(i18n.LANGUAGES):
            label = native_name if native_name == eng_name else f"{native_name} ({eng_name})"
            combo.addItem(label, code)
            if code == cur:
                cur_idx = idx
        combo.setCurrentIndex(cur_idx)
        lang_box.addWidget(lang_lbl)
        lang_box.addWidget(combo)
        lay.addLayout(lang_box)

        ver_lbl = QLabel(f"Tekla Downgrader v{__version__}")
        ver_lbl.setObjectName("mono")
        lay.addWidget(ver_lbl)

        ok = QPushButton(i18n.tr("close"))
        ok.setObjectName("secondary")
        ok.setCursor(Qt.CursorShape.PointingHandCursor)
        ok.clicked.connect(dlg.accept)
        lay.addWidget(ok, 0, Qt.AlignmentFlag.AlignRight)

        def _on_lang_changed(index):
            code = combo.itemData(index)
            if code:
                i18n.save_language(code)
                self.retranslate_ui()
                dlg.setWindowTitle(i18n.tr("settings"))
                title.setText(i18n.tr("settings"))
                lang_lbl.setText(i18n.tr("language"))
                ok.setText(i18n.tr("close"))

        combo.currentIndexChanged.connect(_on_lang_changed)
        dlg.exec()

    def _browse_src(self):
        f = QFileDialog.getExistingDirectory(self, i18n.tr("browse_model_title"), self._default_dir())
        if f:
            self._set_source(f)

    def _browse_dst(self):
        start = os.path.dirname(self.dst_edit.text().strip()) or self._default_dir()
        f = QFileDialog.getExistingDirectory(self, i18n.tr("save_location"), start)
        if f:
            self.dst_edit.setText(os.path.normpath(f))

    def _set_source(self, folder):
        if self._state == "running":
            return
        folder = os.path.normpath(folder)
        self._src = folder
        self._info = None
        self._stats = None
        self.dst_edit.setText(folder + "_v19")
        self.card.show_scanning(folder)
        self._set_state("idle")
        self.drawer.append("normal", i18n.tr("log_model_selected", path=folder))
        w = ScanWorker(folder, self)
        w.finished_scan.connect(self._on_scan)
        self._scan_worker = w
        w.start()

    def _on_scan(self, folder, info):
        if folder != self._src:
            return
        self._info = info
        self.card.show_info(info)
        if info.get("supported"):
            self.drawer.append(
                "success",
                i18n.tr(
                    "log_scan_result",
                    parts=info["parts"],
                    bolts=info["bolts"],
                    macros=info["macros_total"],
                ),
            )
            if info.get("macros_unsupported"):
                self.drawer.append("warn", i18n.tr("log_unsupported_found", n=info["macros_unsupported"]))
            if info.get("is_locked"):
                self.drawer.append("warn", i18n.tr("log_locked_warn"))
            if info.get("drawings"):
                self.drawer.append("warn", i18n.tr("drawings_not_transferred", n=info["drawings"]))
        else:
            self.drawer.append("error", info.get("reason", i18n.tr("unsupported_model")))
        self._set_state("idle")

    # ============================================================ seçenekler
    def _toggle_adv(self):
        self._adv_open = not self._adv_open
        self._adv_anim.stop()
        self.adv_btn.setIcon(theme.svg_icon("chevron_up" if self._adv_open else "chevron_down", C["TEXT_MUTED"], 14))
        if self._adv_open:
            self.adv_box.setMaximumHeight(0)
            self.adv_box.setVisible(True)
            self._adv_anim.setStartValue(0)
            self._adv_anim.setEndValue(self.adv_box.sizeHint().height())
        else:
            self._adv_anim.setStartValue(self.adv_box.height())
            self._adv_anim.setEndValue(0)
        self._adv_anim.start()

    def _adv_done(self):
        if self._adv_open:
            self.adv_box.setMaximumHeight(16777215)
        else:
            self.adv_box.setVisible(False)

    def _options(self):
        return {
            "explode_unsupported_macros": self.t_explode.isChecked(),
            "explode_all_macros": self.t_all.isChecked(),
            "migrate_views": self.t_views.isChecked(),
            "fix_decimals": self.t_dec.isChecked(),
            "fix_bl_to_pl": self.t_pl.isChecked(),
        }

    # ============================================================ dönüşüm
    def _start(self):
        src, dst = self._src, self.dst_edit.text().strip()
        if not src or not os.path.isdir(src):
            return
        if not dst:
            QMessageBox.warning(self, "Tekla Downgrader", i18n.tr("msg_select_target"))
            return
        if os.path.abspath(src).lower() == os.path.abspath(dst).lower():
            QMessageBox.warning(self, "Tekla Downgrader", i18n.tr("msg_same_folder"))
            return
        if os.path.isdir(dst) and os.listdir(dst):
            r = QMessageBox.question(
                self, "Tekla Downgrader", i18n.tr("msg_overwrite_target"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if r != QMessageBox.StandardButton.Yes:
                return
        self._last_pct = 0
        self.progress.setValue(0)
        self.pct_lbl.setText(i18n.tr("pct_fmt", pct=0))
        self._set_state("running")
        self.drawer.append("normal", i18n.tr("log_conv_started"))
        w = ConvertWorker(src, dst, self._options(), self)
        w.progress_changed.connect(self._on_progress)
        w.log_emitted.connect(self.drawer.append)
        w.succeeded.connect(self._on_success)
        w.failed.connect(self._on_failed)
        self._conv_worker = w
        w.start()

    def _on_progress(self, pct, msg):
        self._last_pct = pct
        self.progress.setValue(pct)
        self.pct_lbl.setText(i18n.tr("pct_fmt", pct=pct))

    def _on_success(self, stats):
        self._stats = stats
        self._last_pct = 100
        self.progress.setValue(100)
        self.pct_lbl.setText(i18n.tr("pct_fmt", pct=100))
        self.drawer.append("success", i18n.tr("log_conv_done"))
        self._set_state("done")

    def _on_failed(self, err, tb):
        self.drawer.append("error", err)
        self._set_state("idle")
        QMessageBox.critical(self, "Tekla Downgrader", i18n.tr("msg_conv_failed", err=err))

    def _open_dst(self):
        d = self.dst_edit.text().strip()
        if d and os.path.isdir(d):
            os.startfile(d)

    # ============================================================ diyaloglar
    def _detail_dialog(self, title, lines):
        dlg = QDialog(self)
        dlg.setWindowTitle(title)
        dlg.setMinimumWidth(420)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(8)
        t = QLabel(title)
        t.setObjectName("title")
        lay.addWidget(t)
        for ln in lines:
            l = QLabel(ln)
            l.setObjectName("mono")
            l.setWordWrap(True)
            lay.addWidget(l)
        lay.addSpacing(8)
        ok = QPushButton(i18n.tr("close"))
        ok.setObjectName("secondary")
        ok.clicked.connect(dlg.accept)
        lay.addWidget(ok, 0, Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _show_warning(self):
        info = self._info or {}
        lines = []
        for cnum, cname, cnt in info.get("unsupported_list", [])[:12]:
            lines.append(f"{'Plugin' if cnum == -1 else cnum}  {cname}  x{cnt}")
        if info.get("is_locked"):
            lines.append(i18n.tr("log_locked_warn"))
        if info.get("drawings"):
            lines.append(i18n.tr("drawings_not_transferred", n=info["drawings"]))
        self._detail_dialog(i18n.tr("dlg_warnings"), lines or [i18n.tr("dlg_no_details")])

    def _show_summary(self):
        s = self._stats or {}
        lines = [
            i18n.tr("summary_exploded", n=s.get("macros_exploded", 0)),
            i18n.tr("summary_preserved", n=s.get("exploded_children_preserved", 0)),
        ]
        for cnum, cname, cnt in s.get("exploded_details", [])[:12]:
            lines.append(f"{'Plugin' if cnum == -1 else cnum}  {cname}  x{cnt}")
        self._detail_dialog(i18n.tr("btn_summary"), lines)

    # ============================================================ pencere
    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, "drawer"):
            self.drawer.reposition()

    def showEvent(self, e):
        super().showEvent(e)
        try:  # Windows 11: açık tema başlık çubuğu (koyu mod kapalı)
            hwnd = int(self.winId())
            val = ctypes.c_int(0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val), ctypes.sizeof(val))
        except Exception:
            pass

    def closeEvent(self, e):
        if self._state == "running":
            QMessageBox.information(self, "Tekla Downgrader", i18n.tr("msg_wait_finish"))
            e.ignore()
            return
        super().closeEvent(e)

