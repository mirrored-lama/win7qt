# win7qt Architecture & Design Decisions

This document explains how `win7qt` works internally, why key Qt/Windows decisions were made, and the exact public API contract (for both humans and AI assistants).

## 1. Execution Flow

1. **`import win7qt` (`__init__.py`)**:
   On `win32`, sets `QT_QPA_PLATFORM="windows:dpiawareness=1"` (via `setdefault`) **before** `PySide6` is imported or `QApplication` is constructed.
2. **`win7qt.run(WindowClass, ...)` (`window.py`)**:
   - Creates `QApplication(sys.argv)`.
   - Calls `apply_win7_theme(app, ...)` (`theme.py`):
     - Applies `Win7Style("Fusion")` (`QProxyStyle`), `make_win7_palette()`, and `WIN7_AERO_QSS`.
     - Installs `_NoWheelComboFilter` on `app` when `disable_combo_wheel=True` (default).
     - Applies `Segoe UI` (`9 pt`) with cross-platform sans-serif fallbacks.
   - Instantiates `WindowClass`, applies the title font, shows the window, and starts `app.exec()`.

## 2. Key Technical Decisions (and Why)

| Decision | Reason |
| :--- | :--- |
| **PySide6 only (LGPLv3)** | Official Qt for Python binding; free for personal and commercial use without GPL restrictions or duplicate PyQt6 fallback imports. |
| **`Fusion` base + `Win7Style(QProxyStyle)`** | Qt's `"windowsvista"` style inherits Windows 11's flat look on Win11. Wrapping `"Fusion"` guarantees a deterministic Windows 7 Aero look across Windows 10, Windows 11, Linux, and macOS. |
| **Custom `QPainter` controls in `Win7Style`** | Draws unclipped, DPI-uniform Win7 checkboxes (including tristate), radio buttons, animated emerald progress bars (with ~2.3 s white Aero sheen sweep + `WeakSet` timer), and authentic 17 px Win7 scrollbars (`▲`/`▼` arrows + 3-line grip + sky-blue hover). |
| **Strict QSS scoping (`#qt_scrollarea_viewport`, no `QWidget` bg)** | Avoids QSS intercepting `QScrollBar`, `QComboBox`/`QSpinBox` arrows, or `QFrame` bevels. |
| **Pure Qt `WA_TranslucentBackground` Aero Glass** | Works reliably across Windows 10/11, Linux, and macOS without brittle undocumented DWM Acrylic APIs. On Windows 11 (`build >= 22000`), optionally calls `DwmSetWindowAttribute(33, DWMWCP_ROUND)` for rounded corners and native drop shadow. |
| **Wayland-safe dragging** | Uses `windowHandle().startSystemMove()` on Linux Wayland and smooth manual `_drag_pos` dragging on Windows, macOS, and X11. |
| **Non-resizable by default (`resizable=False`)** | Keeps compact utilities cleanly proportioned; opt into `resizable=True` (enables `QSizeGrip` + 6 px edge resizing) for tables/editors, or `scrollable=True` for tall fixed-size utilities. |
| **Two-tone Win7 dialogs + native sounds (`dialogs.py`)** | `Win7Dialog` and popup helpers use Win7's pure `#FFFFFF` content area + `#F0F0F0` right-aligned button footer + 8 px Aero glass frame, playing native `winsound.MessageBeep` chimes on Windows (`QApplication.beep()` fallback elsewhere). |
| **Global combo-wheel lock** | `_NoWheelComboFilter` blocks accidental mouse-wheel selection changes on closed `QComboBox` widgets while keeping popup list scrolling intact. |
| **Win7 icy-white tooltips & taskbar icon** | `QToolTip` uses Windows 7's `#FFFFFF -> #E4E5F0` gradient (instead of Win98/XP yellow), and `Win7Window` sets `setWindowIcon(QIcon(make_win7_icon("app")))` so the taskbar matches the title bar. |

## 3. Public API Reference

### `win7qt.Win7Window(title="Windows 7", brand="Win7 Aero", size=(480, 460), *, resizable=False, scrollable=False, aero_glass=True)`
- `self.body`: Container `QWidget` for all application layouts/widgets.
- `self.title_bar`: Draggable `Win7TitleBar` with feathered white text glow and joined glass Minimize + ruby Close buttons.
- `self.menu_bar`: `QMenuBar` (hidden until `add_menu()` is called).
- `self.add_menu(name: str, items: list[tuple[str, Callable] | None])`: Adds a menu (`None` inserts a separator).
- `self.set_status(text: str)`: Updates the status bar message.

### Dialogs & Icons (`dialogs.py`, `theme.py`)
- `win7qt.Win7Dialog(parent=None, title="Windows 7", *, resizable=False, icon_kind=None, aero_glass=True)`
- `win7qt.info(parent, title, message, *, sound=True)` / `warning(...)` / `error(...)`
- `win7qt.confirm(parent, title, message, *, sound=True) -> bool`
- `win7qt.ask_text(parent, title, prompt, default="") -> str | None`
- `win7qt.make_win7_icon(kind="app") -> QPixmap` (`"app"`, `"info"`, `"warning"`, `"error"`, `"question"`)

### `win7qt.wrap(widget, *, title=None, brand="Win7 Aero", resizable=True, scrollable=False, aero_glass=True, show_status_bar=None) -> Win7Window`
Wraps an existing `QMainWindow` or `QWidget` inside `Win7Window` Aero chrome without modifying its class (syncs `windowTitleChanged` and hides the shell's status bar automatically if the wrapped `QMainWindow` already has one). Call `win7qt.apply_win7_theme(app)` before `wrap()`.
- **Limitations:** Theme switching requires restarting the app (import only the active theme before `PySide6`); existing custom `setStyleSheet()` rules override `win7qt`; existing `QMessageBox`/`QFileDialog` calls stay OS-native unless switched to `win7qt` dialog helpers.

### `win7qt.run(window_cls, *, pt=9, title_pt=9, font_family="Segoe UI", tab_extra_height=3, disable_combo_wheel=True, **window_kwargs)`
Boots `QApplication`, applies the Windows 7 Aero theme, and launches `window_cls(**window_kwargs)`.

## 4. Rules for Downstream Apps
1. Always place `import win7qt` on **line 1** (before any `PySide6` imports).
2. Never call `setStyleSheet(...)` on standard PySide6 widgets — `Win7Style` and `WIN7_AERO_QSS` handle all styling.
3. Never use `QMessageBox`, `QInputDialog`, raw `QDialog`, or `QStyle.StandardPixmap.*` — use `win7qt`'s dialog helpers and `make_win7_icon()`.
4. Never hardcode rigid `setFixedWidth()` / `setFixedHeight()` on text-bearing widgets; use layouts and `setMinimumWidth()`.
5. Call `table.setSortingEnabled(True)` **after** inserting rows into a `QTableWidget`.