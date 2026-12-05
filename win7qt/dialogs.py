import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizeGrip,
    QVBoxLayout,
    QWidget,
)

from .theme import make_win7_icon
from .window import Win7TitleBar, apply_os_window_effects, draw_win7_frame


def _play_sound(kind: str):
    """Play the native Windows system sound (falls back to QApplication.beep on non-Windows)."""
    if sys.platform != "win32":
        QApplication.beep()
        return
    try:
        import winsound

        sound_map = {
            "info": winsound.MB_ICONASTERISK,
            "warning": winsound.MB_ICONEXCLAMATION,
            "error": winsound.MB_ICONHAND,
            "question": winsound.MB_ICONQUESTION,
        }
        winsound.MessageBeep(sound_map.get(kind, winsound.MB_OK))
    except Exception:
        pass


class Win7Dialog(QDialog):
    """Frameless modal Windows 7 Aero dialog."""

    def __init__(
        self,
        parent: QWidget | None = None,
        title: str = "Windows 7",
        *,
        resizable: bool = False,
        icon_kind: str | None = None,
        aero_glass: bool = True,
    ):
        super().__init__(parent)
        self._aero_glass = aero_glass
        self._glass_applied = False
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setModal(True)
        if self._aero_glass:
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.outer = QVBoxLayout(self)
        if self._aero_glass:
            self.outer.setContentsMargins(8, 2, 8, 8)
        else:
            self.outer.setContentsMargins(3, 3, 3, 3)
        self.outer.setSpacing(0)

        self.title_bar = Win7TitleBar(self, title, show_min=False, icon_kind=icon_kind)
        self.outer.addWidget(self.title_bar)

        self.body = QWidget()
        self.outer.addWidget(self.body, 1)

        if resizable:
            grip_row = QHBoxLayout()
            grip_row.setContentsMargins(0, 0, 2, 2)
            grip_row.addStretch(1)
            grip_row.addWidget(QSizeGrip(self))
            self.outer.addLayout(grip_row)

    def showEvent(self, event):
        super().showEvent(event)
        if self._aero_glass and not self._glass_applied:
            self._glass_applied = True
            apply_os_window_effects(self)

    def paintEvent(self, event):
        draw_win7_frame(self)


def _message_dialog(
    parent: QWidget | None,
    title: str,
    message: str,
    icon_kind: str,
    confirm_mode: bool = False,
    sound: bool = True,
) -> bool:
    dlg = Win7Dialog(parent, title=title)
    root = QVBoxLayout(dlg.body)
    root.setContentsMargins(0, 0, 0, 0)
    root.setSpacing(0)

    # Top crisp white Win7 TaskDialog content zone
    content = QFrame()
    content.setObjectName("Win7DialogContent")
    content.setStyleSheet("#Win7DialogContent { background-color: #FFFFFF; }")
    msg_row = QHBoxLayout(content)
    msg_row.setContentsMargins(18, 18, 22, 18)
    msg_row.setSpacing(14)

    ico = QLabel()
    ico.setPixmap(make_win7_icon(icon_kind))
    ico.setAlignment(Qt.AlignmentFlag.AlignTop)
    lbl = QLabel(message)
    lbl.setWordWrap(True)
    lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
    msg_row.addWidget(ico)
    msg_row.addWidget(lbl, 1)
    root.addWidget(content, 1)

    # Bottom #F0F0F0 Win7 action footer with right-aligned buttons
    footer = QFrame()
    footer.setObjectName("Win7DialogFooter")
    footer.setStyleSheet("#Win7DialogFooter { background-color: #F0F0F0; border-top: 1px solid #DFDFDF; }")
    btn_row = QHBoxLayout(footer)
    btn_row.setContentsMargins(12, 10, 12, 10)
    btn_row.setSpacing(8)
    btn_row.addStretch(1)

    if confirm_mode:
        yes_btn = QPushButton("Yes")
        yes_btn.setMinimumWidth(76)
        yes_btn.setDefault(True)
        yes_btn.clicked.connect(dlg.accept)

        no_btn = QPushButton("No")
        no_btn.setMinimumWidth(76)
        no_btn.clicked.connect(dlg.reject)

        btn_row.addWidget(yes_btn)
        btn_row.addWidget(no_btn)
    else:
        ok_btn = QPushButton("OK")
        ok_btn.setMinimumWidth(76)
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(ok_btn)

    root.addWidget(footer)

    dlg.setMinimumWidth(340)
    dlg.adjustSize()
    if sound:
        _play_sound(icon_kind)
    return dlg.exec() == QDialog.DialogCode.Accepted


def info(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> None:
    _message_dialog(parent, title, message, "info", confirm_mode=False, sound=sound)


def warning(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> None:
    _message_dialog(parent, title, message, "warning", confirm_mode=False, sound=sound)


def error(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> None:
    _message_dialog(parent, title, message, "error", confirm_mode=False, sound=sound)


def confirm(parent: QWidget | None, title: str, message: str, *, sound: bool = True) -> bool:
    return _message_dialog(parent, title, message, "question", confirm_mode=True, sound=sound)


def ask_text(parent: QWidget | None, title: str, prompt: str, default: str = "") -> str | None:
    dlg = Win7Dialog(parent, title=title)
    root = QVBoxLayout(dlg.body)
    root.setContentsMargins(0, 0, 0, 0)
    root.setSpacing(0)

    content = QFrame()
    content.setObjectName("Win7DialogContent")
    content.setStyleSheet("#Win7DialogContent { background-color: #FFFFFF; }")
    c_lay = QVBoxLayout(content)
    c_lay.setContentsMargins(16, 16, 16, 16)
    c_lay.setSpacing(8)
    c_lay.addWidget(QLabel(prompt))
    edit = QLineEdit(default)
    edit.selectAll()
    c_lay.addWidget(edit)
    root.addWidget(content, 1)

    footer = QFrame()
    footer.setObjectName("Win7DialogFooter")
    footer.setStyleSheet("#Win7DialogFooter { background-color: #F0F0F0; border-top: 1px solid #DFDFDF; }")
    btn_row = QHBoxLayout(footer)
    btn_row.setContentsMargins(12, 10, 12, 10)
    btn_row.setSpacing(8)
    btn_row.addStretch(1)

    ok_btn = QPushButton("OK")
    ok_btn.setMinimumWidth(76)
    ok_btn.setDefault(True)
    ok_btn.clicked.connect(dlg.accept)

    cancel_btn = QPushButton("Cancel")
    cancel_btn.setMinimumWidth(76)
    cancel_btn.clicked.connect(dlg.reject)

    btn_row.addWidget(ok_btn)
    btn_row.addWidget(cancel_btn)
    root.addWidget(footer)

    dlg.setMinimumWidth(340)
    dlg.adjustSize()
    edit.setFocus()
    if dlg.exec() == QDialog.DialogCode.Accepted:
        return edit.text()
    return None