import sys
from typing import Callable, Type

from PySide6.QtCore import QPoint, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPen, QPolygon, QRadialGradient
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenuBar,
    QPushButton,
    QScrollArea,
    QSizeGrip,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from .theme import apply_win7_theme, get_title_font, make_win7_icon


def apply_os_window_effects(widget: QWidget) -> None:
    """Apply optional OS-native window polish (e.g., Win11 rounded corners/shadow) with safe cross-platform fallback."""
    if sys.platform == "win32":
        try:
            if sys.getwindowsversion().build >= 22000:
                import ctypes
                from ctypes import wintypes

                dswa = ctypes.windll.dwmapi.DwmSetWindowAttribute
                dswa.argtypes = [wintypes.HWND, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint]
                dswa.restype = ctypes.c_long
                hwnd = wintypes.HWND(int(widget.winId()))
                pref = ctypes.c_int(2)  # DWMWCP_ROUND
                dswa(hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
        except Exception:
            pass
def draw_win7_frame(widget: QWidget):
    """Paint the Windows 7 Aero glass outer frame (translucent blur-behind when enabled, opaque fallback otherwise)."""
    p = QPainter(widget)
    w, h = widget.width(), widget.height()
    is_glass = widget.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    if is_glass:
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        # Pure-alpha Windows 7 Aero sky-blue glass (works cleanly across all OSes)
        glass = QLinearGradient(0, 0, 0, h)
        glass.setColorAt(0.00, QColor(220, 238, 255, 135))
        glass.setColorAt(0.08, QColor(145, 195, 245, 105))
        glass.setColorAt(1.00, QColor(165, 208, 248, 115))
        p.setBrush(glass)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1.0, h - 1.0), 6.0, 6.0)

        # Feathered diagonal Aero glass reflection (softly fades in/out like real Win7 aero.msstyles)
        sheen = QLinearGradient(w * 0.04, 0, w * 0.56, h * 0.35)
        sheen.setColorAt(0.00, QColor(255, 255, 255, 0))
        sheen.setColorAt(0.18, QColor(255, 255, 255, 0))
        sheen.setColorAt(0.32, QColor(255, 255, 255, 38))
        sheen.setColorAt(0.48, QColor(255, 255, 255, 6))
        sheen.setColorAt(0.62, QColor(255, 255, 255, 24))
        sheen.setColorAt(0.78, QColor(255, 255, 255, 0))
        sheen.setColorAt(1.00, QColor(255, 255, 255, 0))
        p.setBrush(sheen)
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1.0, h - 1.0), 6.0, 6.0)

        # Keep the inner client area (below title bar) 100% solid opaque (8px Aero glass border on sides & bottom)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        frame = 8
        top_y = widget.title_bar.geometry().bottom() + 1 if hasattr(widget, "title_bar") else 30
        client = QRect(frame, top_y, max(0, w - 2 * frame), max(0, h - top_y - frame))
        p.fillRect(client, QColor("#F0F0F0"))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#5C7A9C"), 1))
        p.drawRect(client.adjusted(-1, -1, 0, 0))
        p.setPen(QPen(QColor(255, 255, 255, 180), 1))
        p.drawRect(client.adjusted(-2, -2, 1, 1))

        # Outer dark-steel glass edge + bright inner white specular rim
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setPen(QPen(QColor("#2C4766"), 1.0))
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1.0, h - 1.0), 6.0, 6.0)
        p.setPen(QPen(QColor(255, 255, 255, 215), 1.0))
        p.drawRoundedRect(QRectF(1.5, 1.5, w - 3.0, h - 3.0), 5.0, 5.0)
    else:
        p.fillRect(widget.rect(), QColor("#F0F0F0"))
        p.setPen(QPen(QColor("#4D6D91"), 1))
        p.drawRect(0, 0, w - 1, h - 1)
        p.setPen(QPen(QColor(255, 255, 255, 180), 1))
        p.drawRect(1, 1, w - 3, h - 3)
        p.setPen(QPen(QColor("#B9D7F7"), 1))
        p.drawRect(2, 2, w - 5, h - 5)

    p.end()


class Win7CaptionButton(QPushButton):
    """Authentic Windows 7 joined Aero glass minimize or ruby-red close button hanging from the top rim."""

    def __init__(self, kind: str, *, round_bl: bool = False, round_br: bool = False):
        super().__init__()
        self.kind = kind
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCursor(Qt.CursorShape.ArrowCursor)
        r_bl = "4px" if round_bl else "0px"
        r_br = "4px" if round_br else "0px"
        radii = (
            f"border-top-left-radius: 0px; border-top-right-radius: 0px; "
            f"border-bottom-left-radius: {r_bl}; border-bottom-right-radius: {r_br};"
        )
        if kind == "close":
            self.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0.00 #F8C5BE, stop:0.46 #E4786A,
                        stop:0.50 #BC2416, stop:0.84 #D33C2B, stop:1.00 #EE755F);
                    border: 1px solid #591D17;
                    border-top: none;
                    {radii}
                    padding: 0px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0.00 #FFDAD4, stop:0.46 #FA8878,
                        stop:0.50 #DF2A18, stop:0.84 #F44E3B, stop:1.00 #FF947D);
                    border: 1px solid #8A1C12;
                    border-top: none;
                }}
                QPushButton:pressed {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0.00 #B53325, stop:0.50 #8F1B10, stop:1.00 #B83A2A);
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0.00 rgba(255, 255, 255, 55), stop:0.46 rgba(255, 255, 255, 20),
                        stop:0.50 rgba(120, 165, 215, 25), stop:1.00 rgba(255, 255, 255, 40));
                    border: 1px solid rgba(60, 88, 120, 165);
                    border-top: none;
                    border-right: none;
                    {radii}
                    padding: 0px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0.00 #E8F7FF, stop:0.46 #AEE0FF,
                        stop:0.50 #58BAFA, stop:1.00 #AEE2FF);
                    border: 1px solid #2A689E;
                    border-top: none;
                    border-right: none;
                }}
                QPushButton:pressed {{
                    background: #6EBCEB;
                }}
            """)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        w, h = self.width(), self.height()
        # Crisp Win7 inner white glass bevel along sides and bottom
        p.setPen(QPen(QColor(255, 255, 255, 165 if self.kind == "close" else 110), 1))
        p.drawLine(1, 0, 1, h - 2)
        p.drawLine(w - 2, 0, w - 2, h - 2)
        p.drawLine(2, h - 2, w - 3, h - 2)

        if self.kind == "min":
            x0, y0 = (w - 8) // 2, h - 6
            p.fillRect(x0 - 1, y0 - 1, 10, 4, QColor(0, 0, 0, 95))
            p.fillRect(x0, y0, 8, 2, QColor("#FFFFFF"))
        else:
            cx, cy = w // 2, h // 2
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            # Dark outer outline around the crisp white Win7 'X'
            p.setPen(QPen(QColor(55, 10, 6, 185), 3.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(cx - 4, cy - 3, cx + 4, cy + 3)
            p.drawLine(cx + 4, cy - 3, cx - 4, cy + 3)
            p.setPen(QPen(QColor("#FFFFFF"), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(cx - 4, cy - 3, cx + 4, cy + 3)
            p.drawLine(cx + 4, cy - 3, cx - 4, cy + 3)
        p.end()


class Win7TitleBar(QFrame):
    def __init__(
        self,
        parent: QWidget,
        title: str,
        *,
        show_min: bool = True,
        icon_kind: str | None = "app",
    ):
        super().__init__(parent)
        self._win = parent
        self._drag_pos = QPoint()
        self._buttons: list[Win7CaptionButton] = []
        self.setObjectName("Win7TitleBar")
        if parent.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground):
            self.setStyleSheet("""
                #Win7TitleBar {
                    background: transparent;
                    border: none;
                }
                #Win7TitleBar QLabel {
                    color: #000000;
                    background: transparent;
                    border: none;
                }
            """)
        else:
            self.setStyleSheet("""
                #Win7TitleBar {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0.00 #E3EFFC,
                        stop:0.45 #C1DCF8,
                        stop:0.50 #A9CEFA,
                        stop:1.00 #C5DFFA);
                    border-bottom: 1px solid #7E9DB9;
                }
                #Win7TitleBar QLabel {
                    color: #000000;
                    background: transparent;
                    border: none;
                }
            """)

        row = QHBoxLayout(self)
        row.setContentsMargins(4, 0, 2, 4)
        row.setSpacing(5)

        if icon_kind:
            icon = QLabel()
            icon.setPixmap(make_win7_icon(icon_kind))
            row.addWidget(icon, 0, Qt.AlignmentFlag.AlignVCenter)

        self.title_lbl = QLabel(title)
        row.addWidget(self.title_lbl, 1, Qt.AlignmentFlag.AlignVCenter)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(0, 0, 0, 0)
        btn_row.setSpacing(0)
        if show_min:
            specs = [
                ("min", parent.showMinimized, True, False),
                ("close", parent.close, False, True),
            ]
        else:
            specs = [("close", parent.close, True, True)]
        for kind, slot, r_bl, r_br in specs:
            btn = Win7CaptionButton(kind, round_bl=r_bl, round_br=r_br)
            btn.clicked.connect(slot)
            self._buttons.append(btn)
            btn_row.addWidget(btn, 0, Qt.AlignmentFlag.AlignTop)
        row.addLayout(btn_row)

        self.set_title_font(get_title_font())

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self._win.testAttribute(Qt.WidgetAttribute.WA_TranslucentBackground):
            return
        # Soft feathered white Aero glow hugging ONLY the actual title text
        text_w = self.title_lbl.fontMetrics().horizontalAdvance(self.title_lbl.text())
        lbl_rect = self.title_lbl.geometry()
        cx = lbl_rect.x() + text_w / 2.0
        cy = lbl_rect.center().y()
        rx = max(55.0, text_w * 0.85)
        ry = max(18.0, lbl_rect.height() * 1.4)

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.save()
        p.translate(cx, cy)
        p.scale(rx, ry)
        glow = QRadialGradient(0.0, 0.0, 1.0)
        glow.setColorAt(0.00, QColor(255, 255, 255, 135))
        glow.setColorAt(0.45, QColor(255, 255, 255, 70))
        glow.setColorAt(0.80, QColor(255, 255, 255, 18))
        glow.setColorAt(1.00, QColor(255, 255, 255, 0))
        p.setBrush(glow)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(-1.0, -1.0, 2.0, 2.0))
        p.restore()
        p.end()

    def set_title_font(self, font: QFont):
        self.title_lbl.setFont(font)
        fm_h = self.title_lbl.fontMetrics().height()
        self.setMinimumHeight(fm_h + 12)
        btn_h = max(20, fm_h + 4)
        for btn in self._buttons:
            w = 44 if btn.kind == "close" else 29
            btn.setFixedSize(w, btn_h)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if QApplication.platformName() == "wayland":
                wh = self._win.windowHandle()
                if wh and wh.startSystemMove():
                    event.accept()
                    return
            self._drag_pos = event.globalPosition().toPoint() - self._win.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._win.move(event.globalPosition().toPoint() - self._drag_pos)


class Win7Window(QWidget):
    """Frameless Windows 7 Aero window with glass-blue frame, title bar, menu bar, body, and resizable status bar."""

    def __init__(
        self,
        title: str = "Windows 7",
        brand: str = "Win7 Aero",
        size: tuple[int, int] = (480, 460),
        *,
        resizable: bool = False,
        scrollable: bool = False,
        aero_glass: bool = True,
    ):
        super().__init__()
        self._resizable = resizable
        self._aero_glass = aero_glass
        self._glass_applied = False
        self.setWindowTitle(title)
        self.setWindowIcon(QIcon(make_win7_icon("app")))
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        if self._aero_glass:
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.resize(*size)
        if resizable:
            self.setMouseTracking(True)

        self.outer = QVBoxLayout(self)
        if self._aero_glass:
            self.outer.setContentsMargins(8, 2, 8, 8)
        else:
            self.outer.setContentsMargins(3, 3, 3, 3)
        self.outer.setSpacing(0)

        self.title_bar = Win7TitleBar(self, title)
        self.outer.addWidget(self.title_bar)

        self.menu_bar = QMenuBar()
        self.menu_bar.hide()
        self.outer.addWidget(self.menu_bar)

        self.body = QWidget()
        if scrollable:
            self.scroll_area = QScrollArea()
            self.scroll_area.setObjectName("Win7BodyScroll")
            self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
            self.scroll_area.setWidgetResizable(True)
            self.scroll_area.setStyleSheet(
                "#Win7BodyScroll { background-color: #F0F0F0; border: none; } "
                "#Win7BodyScroll > #qt_scrollarea_viewport, "
                "#Win7BodyScroll > #qt_scrollarea_viewport > QWidget { background-color: #F0F0F0; }"
            )
            self.scroll_area.setWidget(self.body)
            self.outer.addWidget(self.scroll_area, 1)
        else:
            self.scroll_area = None
            self.outer.addWidget(self.body, 1)

        self.status_frame = QFrame()
        self.status_frame.setObjectName("Win7StatusBar")
        self.status_frame.setStyleSheet("#Win7StatusBar { background-color: #F0F0F0; border-top: 1px solid #D4D4D4; }")
        status_row = QHBoxLayout(self.status_frame)
        status_row.setContentsMargins(6, 2, 2, 2)
        status_row.setSpacing(6)

        self.status_lbl = QLabel("Ready")
        self.brand_lbl = QLabel(brand)
        self.brand_lbl.setStyleSheet("QLabel { color: #4A4A4A; border-left: 1px solid #D4D4D4; padding-left: 6px; }")
        status_row.addWidget(self.status_lbl, 1)
        status_row.addWidget(self.brand_lbl)
        if resizable:
            status_row.addWidget(QSizeGrip(self))
        self.outer.addWidget(self.status_frame)

    def _edge_at(self, pos: QPoint) -> Qt.Edge:
        margin = 6
        edge = Qt.Edge(0)
        if pos.x() >= self.width() - margin:
            edge |= Qt.Edge.RightEdge
        elif pos.x() <= margin:
            edge |= Qt.Edge.LeftEdge
        if pos.y() >= self.height() - margin:
            edge |= Qt.Edge.BottomEdge
        elif pos.y() <= margin:
            edge |= Qt.Edge.TopEdge
        return edge

    def mouseMoveEvent(self, event):
        if self._resizable:
            edge = self._edge_at(event.position().toPoint())
            if edge in (Qt.Edge.RightEdge | Qt.Edge.BottomEdge, Qt.Edge.LeftEdge | Qt.Edge.TopEdge):
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif edge in (Qt.Edge.LeftEdge | Qt.Edge.BottomEdge, Qt.Edge.RightEdge | Qt.Edge.TopEdge):
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif edge in (Qt.Edge.LeftEdge, Qt.Edge.RightEdge):
                self.setCursor(Qt.CursorShape.SizeHorCursor)
            elif edge in (Qt.Edge.TopEdge, Qt.Edge.BottomEdge):
                self.setCursor(Qt.CursorShape.SizeVerCursor)
            else:
                self.unsetCursor()
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        if self._resizable and event.button() == Qt.MouseButton.LeftButton:
            edge = self._edge_at(event.position().toPoint())
            if edge and self.windowHandle():
                self.windowHandle().startSystemResize(edge)
                event.accept()
                return
        super().mousePressEvent(event)

    def add_menu(self, name: str, items: list[tuple[str, Callable] | None]):
        self.menu_bar.show()
        menu = self.menu_bar.addMenu(name)
        for item in items:
            if item is None:
                menu.addSeparator()
            else:
                label, callback = item
                menu.addAction(label, callback)
        return menu

    def set_status(self, text: str):
        self.status_lbl.setText(text)

    def showEvent(self, event):
        super().showEvent(event)
        if self._aero_glass and not self._glass_applied:
            self._glass_applied = True
            apply_os_window_effects(self)

    def paintEvent(self, event):
        draw_win7_frame(self)


def wrap(
    widget: QWidget,
    *,
    title: str | None = None,
    brand: str = "Win7 Aero",
    resizable: bool = True,
    scrollable: bool = False,
    aero_glass: bool = True,
    show_status_bar: bool | None = None,
) -> Win7Window:
    """Wrap an existing QMainWindow or QWidget inside Win7Window Aero chrome without modifying its class."""
    win_title = title or widget.windowTitle() or "Windows 7"
    sz = widget.size()
    shell_size = (sz.width() + 16, sz.height() + 42) if (sz.width() > 0 and sz.height() > 0) else (480, 460)

    shell = Win7Window(
        title=win_title,
        brand=brand,
        size=shell_size,
        resizable=resizable,
        scrollable=scrollable,
        aero_glass=aero_glass,
    )

    has_own_status = isinstance(widget, QMainWindow) and widget.findChild(QStatusBar) is not None
    if show_status_bar is False or (show_status_bar is None and has_own_status):
        shell.status_frame.hide()

    widget.setWindowFlags(Qt.WindowType.Widget)
    lay = QVBoxLayout(shell.body)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)
    lay.addWidget(widget)
    shell.wrapped = widget

    widget.windowTitleChanged.connect(
        lambda t: (shell.setWindowTitle(t), shell.title_bar.title_lbl.setText(t))
    )
    return shell


def run(
    window_cls: Type[QWidget],
    *,
    pt: int = 9,
    title_pt: int = 9,
    font_family: str = "Segoe UI",
    tab_extra_height: int = 3,
    disable_combo_wheel: bool = True,
    **window_kwargs,
):
    """Boot QApplication with Windows 7 Aero theme and launch window_cls."""
    app = QApplication(sys.argv)
    _, title_font = apply_win7_theme(
        app,
        pt=pt,
        title_pt=title_pt,
        font_family=font_family,
        tab_extra_height=tab_extra_height,
        disable_combo_wheel=disable_combo_wheel,
    )
    win = window_cls(**window_kwargs)
    if isinstance(win, Win7Window):
        win.title_bar.set_title_font(title_font)
    win.show()
    sys.exit(app.exec())