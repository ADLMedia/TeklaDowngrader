# Third-Party Licenses & Notices

**Tekla Downgrader** is licensed under the **MIT License** (see [LICENSE](../LICENSE)).

The application and its standalone Windows distribution (`TeklaDowngrader.exe`) rely on or are packaged with the following third-party open-source components.

---

## Runtime Dependencies

| Component | Version | License | Usage in Tekla Downgrader | Project / Source |
| :--- | :--- | :--- | :--- | :--- |
| **PySide6** (`PySide6-Essentials`, `PySide6-Addons`, `shiboken6`) | `>=6.6.0` (tested `6.12.0`) | `LGPL-3.0-only` | Desktop GUI (`QtWidgets`, `QtGui`, `QtCore`), inline SVG icon rendering (`QtSvg`), and background worker threads (`QThread`). Dynamically linked at runtime. | https://pyside.org |
| **Qt 6** | `6.x` (via PySide6) | `LGPL-3.0-only` | Underlying cross-platform C++ GUI framework loaded dynamically through PySide6 shared libraries. | https://www.qt.io/ |
| **Python Standard Library** | `>=3.11` (tested `3.13.14`) | `PSF-2.0` | Core runtime and binary processing modules (`gzip`, `zlib`, `struct`, `uuid`, `ctypes`, `shutil`, `unittest`). | https://www.python.org/ |

---

## Optional Build & Packaging Dependencies

The following packages are **not required** to run Tekla Downgrader from source (`python app.py`). They are only used when building the standalone Windows executable (`TeklaDowngrader.exe`) via `TeklaDowngrader.spec`:

| Component | Version | License | Usage | Project / Source |
| :--- | :--- | :--- | :--- | :--- |
| **PyInstaller** | `>=6.0.0` (tested `6.22.3`) | `GPL-2.0-or-later` with Bootloader Exception | Packages the Python runtime and dependencies into a standalone Windows executable. The PyInstaller Bootloader Exception explicitly permits distributing applications under MIT or other licenses. | https://pyinstaller.org/ |
| **pyinstaller-hooks-contrib** | `2026.x` | `GPL-2.0-or-later` OR `Apache-2.0` | Community build-time packaging hooks for PyInstaller. | https://github.com/pyinstaller/pyinstaller-hooks-contrib |
| **altgraph** | `0.17.x` | `MIT` | Dependency graph analysis during PyInstaller build. | https://altgraph.readthedocs.io/ |
| **packaging** | `>=22.0` | `Apache-2.0` OR `BSD-2-Clause` | Version and requirement parsing during build. | https://packaging.pypa.io/ |
| **pefile** | `>=2022.5.30` | `MIT` | Windows PE header inspection during PyInstaller build. | https://github.com/erocarrera/pefile |
| **pywin32-ctypes** | `0.2.x` | `BSD-3-Clause` | Windows icon/resource embedding during PyInstaller build. | https://github.com/enthought/pywin32-ctypes |

---

## LGPL-3.0 Compliance Notice (PySide6 / Qt)

Tekla Downgrader uses **PySide6** and **Qt 6** **without modification** under the terms of the **GNU Lesser General Public License v3.0 (LGPL-3.0)**.

In accordance with LGPL-3.0:

1. **Dynamic Linking & Relinking / Replacement:**
   - The full source code of Tekla Downgrader is publicly available under the MIT License in this repository.
   - Any user can run Tekla Downgrader against a different or user-modified compatible version of PySide6 / Qt 6 simply by installing their preferred PySide6 version in a Python `3.11+` environment and running `python app.py`, or by rebuilding `TeklaDowngrader.exe` using the included [`TeklaDowngrader.spec`](../TeklaDowngrader.spec).
2. **Source Availability:**
   - Official PySide6 / Qt for Python source code: https://code.qt.io/cgit/pyside/pyside-setup.git/
   - Official Qt 6 source code: https://download.qt.io/official_releases/qt/
3. **Full License Text:**
   - GNU Lesser General Public License v3.0: https://www.gnu.org/licenses/lgpl-3.0.txt

---

## Tekla Structures Notice

**Tekla Structures** is a registered trademark of Trimble Inc. Tekla Downgrader is an independent open-source project and is **not** affiliated with, endorsed by, or supported by Trimble Inc. No Trimble or Tekla Structures binaries, DLLs, or Open API assemblies are bundled with or linked by Tekla Downgrader; the tool operates exclusively on local binary model files.
