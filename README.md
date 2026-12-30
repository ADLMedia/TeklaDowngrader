🌐 **English** | [Türkçe](docs/README.tr.md)

<p align="center">
  <img src="assets/app_logo.png" alt="Tekla Downgrader Logo" width="96" />
</p>

<h1 align="center">Tekla Downgrader</h1>

<p align="center">
  Open-source Windows desktop application that downgrades newer <strong>Tekla Structures</strong> models (2016–2026 and future releases) to <strong>Tekla Structures 19.0</strong> format.
</p>

<p align="center">
  <a href="https://github.com/ADLMedia/TeklaDowngrader/releases/latest">
    <img src="https://img.shields.io/github/v/release/ADLMedia/TeklaDowngrader?color=0D9488&label=Release" alt="Latest Release" />
  </a>
  <a href="https://github.com/ADLMedia/TeklaDowngrader/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/ADLMedia/TeklaDowngrader/ci.yml?label=CI" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0D9488" alt="Windows" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB" alt="Python" />
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-16A34A" alt="MIT License" />
  </a>
</p>

<p align="center">
  <img src="docs/screenshot-en.png" alt="Tekla Downgrader Interface" width="700" />
</p>

---

## Key Features

- **Dynamic Version & Forward Compatibility:** Parses binary `.db1` / `xslib.db1` files using permanent 4-byte **`table_type_id`** signatures and adaptive row-size migration instead of hardcoded table indices. Supports all intermediate versions (`> v19.0`) and remains forward-compatible with future Tekla releases (`2027+`) as long as Tekla keeps its core binary table container.
- **Smart Macro Explode (Safe Explode):** Automatically detects system components, plugins, and custom components unsupported in Tekla 19.0; strips the component wrapper safely while preserving all child parts, plates, cuts, bolts, and welds as standalone model objects.
- **Full Model Migration:** Converts parts, contour plates, cuts, bolts, welds, grids, phases, user-defined attributes (UDAs), `xslib.db1` custom component libraries, `.db2` numbering databases, and model views (including view filters).
- **Automatic Post-Conversion Fixes:**
  - Repairs excessive trailing decimal zeros (`XS_UNITDECIMALS_*`).
  - Fixes plate profile prefixes (`BL` → `PL`).
  - Normalizes comma decimal separators in grid coordinates and restores missing grid planes for Tekla 19.0.
- **Minimalist PySide6 (Qt 6) Desktop UI:** Drag-and-drop model selection, instant pre-conversion analysis, non-blocking background worker threads, and a slide-out log drawer.
- **20-Language Interface (Multi-Language + RTL):** Automatically detects your Windows locale on first launch and supports instant live language switching from **Settings** (including RTL layout for Arabic).

---

## Supported UI Languages (20)

Tekla Downgrader's desktop interface is available in **20 languages** out of the box (selectable live via the gear icon in the top bar):

`English` · `Türkçe` · `Deutsch` · `Français` · `Español` · `Português` · `Italiano` · `Nederlands` · `Polski` · `Русский` · `Українська` · `Suomi` · `Svenska` · `Čeština` · `Română` · `العربية (RTL)` · `中文 (简体)` · `日本語` · `한국어` · `हिन्दी`

---

## Tekla Version Compatibility Matrix

| Source Tekla Version | Database (`.db1`) Version | Status | Notes |
| :--- | :--- | :--- | :--- |
| **Tekla Structures 19.0** | `7.82` | Target Version | Already v19.0; no downgrade required. |
| **Tekla Structures 20.0 – 2024** | `> 7.82` – `9.5x` | **Supported** | Handled automatically via dynamic `table_type_id` lookup and adaptive row migration. |
| **Tekla Structures 2025** | `9.60` | **Verified** | Parts, bolts, grids, macros, and `1376B` views verified on production models. |
| **Tekla Structures 2026** | `9.66` | **Verified** | All tables, custom components, `.db2`, `options_model.db`, and `1416B` views verified. |
| **Tekla Structures 2027+** | `> 9.66` | **Forward Compatible*** | \*Works without version-specific patches as long as Tekla preserves its gzip/table framing and permanent `table_type_id` trailers. |

> [!NOTE]
> **Drawings are not transferred.** Drawing files (`drawings\*.dg`) cannot be opened in Tekla 19.0. Create them again in the converted model.

> [!NOTE]
> **Forward-compatibility boundary:** If a future Tekla release appends new columns to existing rows or inserts new tables (shifting table indices), the engine tolerates it automatically. Only a fundamental database container change (e.g., migrating to an encrypted or SQLite backend) would require an engine update.

---

## Download & Usage (End Users)

No Python installation is required.

1. Download `TeklaDowngrader.exe` from the [**Releases**](https://github.com/ADLMedia/TeklaDowngrader/releases/latest) page.
2. Launch the application and drag & drop your Tekla model folder onto the window (or click **Select**).
3. Review the output directory (defaults to `<ModelName>_v19`; the source model folder is never modified).
4. Click **Convert to v19**, and once complete, open the generated folder in Tekla Structures 19.0.

> [!IMPORTANT]
> The conversion engine opens the source model folder **read-only** and never overwrites it. Keeping a backup of critical production models before conversion is still recommended.

---

## Developer Setup & Build

### Requirements
- Windows 10 / 11
- Python 3.11 or higher

### Run from Source

```powershell
git clone https://github.com/ADLMedia/TeklaDowngrader.git
cd TeklaDowngrader
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### Run Unit Tests

```powershell
python -m unittest discover -s tests -v
```

### Build Standalone Windows `.exe` (PyInstaller)

```powershell
python -m PyInstaller --noconfirm --clean TeklaDowngrader.spec
# Output: dist\TeklaDowngrader.exe
```

---

## Project Structure

```text
TeklaDowngrader/
├── app.py                              # Application entry point
├── pyproject.toml                      # Project metadata, dependencies, and lint config
├── TeklaDowngrader.spec                # PyInstaller single-file .exe spec
├── requirements.txt                    # Python runtime dependencies
├── README.md                           # English README (primary)
├── LICENSE                             # MIT License
├── assets/
│   ├── app_icon.ico                    # Windows application icon
│   └── app_logo.png                    # Application logo
├── docs/
│   ├── README.tr.md                    # Turkish documentation
│   ├── ARCHITECTURE.md                 # Binary DB parsing & Safe Explode architecture
│   ├── CHANGELOG.md                    # Release history
│   ├── THIRD_PARTY_LICENSES.md         # Third-party license notices (PySide6 LGPLv3, etc.)
│   ├── screenshot-en.png               # English UI screenshot
│   └── screenshot.png                  # Turkish UI screenshot
├── src/
│   └── tekla_downgrader/
│       ├── __init__.py                 # Package version (v1.1.2) and launcher
│       ├── engine.py                   # Dynamic binary database downgrade engine
│       ├── i18n.py                     # 20-language UI localization & OS locale detection
│       ├── v19_components.py           # Tekla 19.0 system component & plugin registry
│       ├── main_window.py              # PySide6 main window
│       ├── theme.py                    # Color tokens, QSS stylesheet, and inline SVG icons
│       ├── worker.py                   # QThread scan and conversion workers
│       └── widgets/
│           ├── drop_card.py            # Two-state drag-and-drop & summary card
│           ├── toggle.py               # Animated pill toggle widget
│           └── log_drawer.py           # Slide-out log drawer
├── tests/
│   ├── test_engine.py                  # Engine, version detection & forward-compat tests
│   └── test_i18n.py                    # 20-language key/placeholder parity & locale tests
└── .github/
    ├── CONTRIBUTING.md                 # Contribution guidelines
    ├── SECURITY.md                     # Security policy & vulnerability reporting
    ├── ISSUE_TEMPLATE/                 # Bug report and feature request forms
    ├── pull_request_template.md        # Pull request checklist
    └── workflows/
        ├── ci.yml                      # Push / PR unit tests and syntax/lint CI
        └── release.yml                 # Tag-triggered (v*) Windows .exe build & Release
```

For technical details on `.db1` / `xslib.db1` binary framing, dynamic `table_type_id` resolution, and Safe Explode, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). See also [docs/CHANGELOG.md](docs/CHANGELOG.md), [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md), and [.github/SECURITY.md](.github/SECURITY.md).

---

## License

This project is licensed under the [MIT License](LICENSE). For third-party component notices (PySide6 / Qt LGPLv3, PyInstaller, etc.), see [docs/THIRD_PARTY_LICENSES.md](docs/THIRD_PARTY_LICENSES.md).  
*Tekla Structures is a registered trademark of Trimble Inc. This project is an independent open-source tool and is not affiliated with Trimble Inc.*

---

## ADLMedia Tekla Tools

- **[FerroCore](https://github.com/ADLMedia/FerroCore):** Steel take-off, inventory deduction, and 2D CAD cutting list PDF application for Tekla Structures (19.0–2026.0).
- **[Lyta](https://github.com/ADLMedia/Lyta):** Utility that converts Tekla NC files for ProNest and DXF-based nesting software.
- **[TeklaSteelStair](https://github.com/ADLMedia/TeklaSteelStair)** — Parametric steel stair & railing plugin suite (SteelStair & SteelStairPro) for Tekla Structures (19.0-2026+).
- **[FerroStatik](https://github.com/ADLMedia/FerroStatik)** — Preliminary structural analysis and steel member/connection checking tool reading Tekla Structures models (19.0-2026.0).
