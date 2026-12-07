# win7qt

A lightweight, cross-platform **Windows 7 Aero** UI shell for **PySide6** with translucent Aero glass frames, joined glass caption buttons, animated emerald progress bars, classic scrollbars, and two-tone modal dialogs with system sounds.

## Screenshots

| Controls | Inputs |
| :---: | :---: |
| ![Controls](https://raw.githubusercontent.com/mirrored-lama/win7qt/main/docs/images/01_controls.png) | ![Inputs](https://raw.githubusercontent.com/mirrored-lama/win7qt/main/docs/images/02_inputs.png) |
| **Explorer** | **Progress** |
| ![Explorer](https://raw.githubusercontent.com/mirrored-lama/win7qt/main/docs/images/03_explorer.png) | ![Progress](https://raw.githubusercontent.com/mirrored-lama/win7qt/main/docs/images/04_progress.png) |
| **Frames** | **Dialogs** |
| ![Frames](https://raw.githubusercontent.com/mirrored-lama/win7qt/main/docs/images/05_frames.png) | ![Dialogs](https://raw.githubusercontent.com/mirrored-lama/win7qt/main/docs/images/06_dialogs.png) |

Run the interactive widget showcase yourself:

~~~bash
python examples/demo.py
~~~

## Install

Clone or download this repository, then install it from its local folder:

~~~bash
git clone https://github.com/mirrored-lama/win7qt.git
pip install path/to/win7qt
~~~

For editable (development) mode:

~~~bash
pip install -e path/to/win7qt
~~~

## Quickstart

~~~python
import win7qt  # Must be imported BEFORE PySide6 so DPI env vars are set first
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout


class MyTool(win7qt.Win7Window):
    def __init__(self):
        super().__init__(title="My Utility - Windows 7", brand="v1.0")
        self.add_menu("File", [("Exit", self.close)])

        lay = QVBoxLayout(self.body)
        lay.addWidget(QLabel("Ready."))
        btn = QPushButton("Run")
        btn.setDefault(True)
        btn.clicked.connect(lambda: win7qt.info(self, "My Utility", "Completed!"))
        lay.addWidget(btn)


if __name__ == "__main__":
    win7qt.run(MyTool)
~~~

## Drop-In Usage on an Existing PySide6 App

You don't need to rewrite an existing `QMainWindow` or `QWidget` to use `win7qt` — apply the theme and wrap your existing window. Removing these lines returns your app to stock Qt:

~~~python
THEME = "win7"  # "default" | "win7" (switch takes effect on restart)

if THEME == "win7":
    import win7qt  # Import ONLY the selected theme BEFORE PySide6

import sys
from PySide6.QtWidgets import QApplication
from my_app import MainWindow  # Your untouched existing window

app = QApplication(sys.argv)
win = MainWindow()
if THEME == "win7":
    win7qt.apply_win7_theme(app)
    win = win7qt.wrap(win)

win.show()
sys.exit(app.exec())
~~~

### Drop-In & Auto-Swapping Limitations
- **Restart required:** Switching between `"default"`, `win7qt`, and `win98qt` requires restarting the app (platform/font-engine env vars are locked when `QApplication` starts; import only the chosen theme before `PySide6`).
- **Existing custom QSS:** Hardcoded `setStyleSheet(...)` calls in your existing app override `win7qt` styles.
- **Native dialogs:** Existing `QMessageBox`, `QInputDialog`, and `QFileDialog` calls still use the OS window frame unless replaced with `win7qt.info()` / `win7qt.Win7Dialog`.
- **Custom canvases:** `QWebEngineView`, `matplotlib`, or custom `QPainter` widgets ignore Qt themes.

For internals, design decisions, and full API details (for both humans and AI assistants), see [ARCHITECTURE.md](https://github.com/mirrored-lama/win7qt/blob/main/ARCHITECTURE.md).

## License

MIT — see [LICENSE.txt](LICENSE.txt).