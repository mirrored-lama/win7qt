import weakref

from PySide6.QtCore import QEvent, QObject, QPoint, QRect, QRectF, QTimer, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPalette,
    QPen,
    QPixmap,
    QPolygon,
)
from PySide6.QtWidgets import QApplication, QComboBox, QProgressBar, QProxyStyle, QStyle

_TITLE_FONT: QFont | None = None
_WHEEL_FILTER: QObject | None = None


class _NoWheelComboFilter(QObject):
    """Prevent accidental mouse-wheel selection changes on closed QComboBox widgets."""

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Wheel and isinstance(obj, QComboBox):
            event.ignore()
            return True
        return super().eventFilter(obj, event)


WIN7_AERO_QSS = """
QGroupBox {
    background-color: transparent;
    border: 1px solid #D5DFE5;
    border-radius: 3px;
    margin-top: 9px;
    padding: 8px 6px 6px 6px;
    color: #003399;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 8px;
    padding: 0 4px;
    background-color: #F0F0F0;
    color: #003399;
}
QTabWidget QGroupBox::title {
    background-color: #FFFFFF;
}
QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #F2F2F2, stop:0.49 #EBEBEB,
        stop:0.50 #DDDDDD, stop:1.00 #CFCFCF);
    border: 1px solid #707070;
    border-radius: 3px;
    padding: 3px 11px;
    color: #000000;
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #EAF6FD, stop:0.49 #D9F0FC,
        stop:0.50 #BEE6FD, stop:1.00 #A7D9F5);
    border: 1px solid #3C7FB1;
}
QPushButton:pressed, QPushButton:checked {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #E5F4FC, stop:0.49 #C4E5F6,
        stop:0.50 #98D1EF, stop:1.00 #68B3DB);
    border: 1px solid #2C628B;
}
QPushButton:disabled {
    background: #F4F4F4;
    border: 1px solid #ADB2B5;
    color: #838383;
}
QPushButton:default {
    border: 1px solid #3C7FB1;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #F4F9FD, stop:0.49 #E6F2FA,
        stop:0.50 #D4E8F6, stop:1.00 #C4DFEF);
}
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #FFFFFF;
    border: 1px solid #ABADB3;
    border-radius: 1px;
    padding: 2px 5px;
    selection-background-color: #3399FF;
    selection-color: #FFFFFF;
}
QListWidget, QTableWidget, QTreeWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F7F9FC;
    border: 1px solid #ABADB3;
    padding: 0px;
    gridline-color: #E5E8EC;
    outline: 0;
}
QListWidget::item:hover, QTableWidget::item:hover, QTreeWidget::item:hover {
    background-color: #E5F3FF;
    color: #000000;
}
QListWidget::item:selected:active, QTableWidget::item:selected:active, QTreeWidget::item:selected:active {
    background-color: #3399FF;
    color: #FFFFFF;
}
QListWidget::item:selected:!active, QTableWidget::item:selected:!active, QTreeWidget::item:selected:!active {
    background-color: #D9EBF9;
    color: #000000;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #3C7FB1;
}
QLineEdit:disabled {
    background-color: #F0F0F0;
    color: #6D6D6D;
}
QTabWidget::pane {
    background-color: #FFFFFF;
    border: 1px solid #898C95;
    top: -1px;
}
QTabWidget > QStackedWidget > QWidget {
    background-color: #FFFFFF;
}
QScrollArea {
    background-color: #FFFFFF;
    border: 1px solid #ABADB3;
}
QScrollArea > #qt_scrollarea_viewport,
QScrollArea > #qt_scrollarea_viewport > QWidget {
    background-color: #FFFFFF;
}
QTabBar::tab {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #F2F2F2, stop:0.49 #EBEBEB,
        stop:0.50 #DDDDDD, stop:1.00 #CFCFCF);
    border: 1px solid #898C95;
    border-bottom: none;
    border-top-left-radius: 2px;
    border-top-right-radius: 2px;
    padding: 4px 10px;
    margin-right: 1px;
}
QTabBar::tab:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #EAF6FD, stop:0.49 #D9F0FC,
        stop:0.50 #BEE6FD, stop:1.00 #A7D9F5);
    border-color: #3C7FB1;
}
QTabBar::tab:selected {
    background: #FFFFFF;
    border-color: #898C95;
    margin-bottom: -1px;
}
QMenuBar {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #FEFEFE, stop:0.49 #E5EAF5,
        stop:0.50 #D4DBED, stop:1.00 #E1E6F6);
    border-bottom: 1px solid #B6BCCC;
}
QMenuBar::item {
    background: transparent;
    padding: 3px 8px;
}
QMenuBar::item:selected {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ECF5FD, stop:1 #C7E0FA);
    border: 1px solid #7DA2CE;
    border-radius: 2px;
}
QMenu {
    background-color: #F0F0F0;
    border: 1px solid #979797;
    padding: 2px;
}
QMenu::item {
    padding: 4px 22px 4px 14px;
}
QMenu::item:selected {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #ECF5FD, stop:1 #C7E0FA);
    border: 1px solid #7DA2CE;
    color: #000000;
}
QToolTip {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 #FFFFFF, stop:1 #E4E5F0);
    color: #222222;
    border: 1px solid #767676;
    border-radius: 3px;
    padding: 3px 6px;
}
QCheckBox, QRadioButton {
    background: transparent;
    spacing: 6px;
}
QCheckBox:disabled, QRadioButton:disabled {
    color: #838383;
}
QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0.00 #FFFFFF, stop:0.49 #F2F2F2,
        stop:0.50 #E6E6E6, stop:1.00 #DFDFDF);
    border: 1px solid #C5C5C5;
    padding: 3px 6px;
}
"""


def make_win7_palette() -> QPalette:
    pal = QPalette()
    cr = QPalette.ColorRole
    colors = {
        cr.Window: "#F0F0F0",
        cr.WindowText: "#000000",
        cr.Base: "#FFFFFF",
        cr.AlternateBase: "#F7F9FC",
        cr.Text: "#000000",
        cr.Button: "#F0F0F0",
        cr.ButtonText: "#000000",
        cr.Light: "#FFFFFF",
        cr.Midlight: "#E3E3E3",
        cr.Dark: "#A0A0A0",
        cr.Mid: "#C8C8C8",
        cr.Shadow: "#696969",
        cr.Highlight: "#3399FF",
        cr.HighlightedText: "#FFFFFF",
        cr.ToolTipBase: "#F7F8FC",
        cr.ToolTipText: "#222222",
    }
    for role, color in colors.items():
        pal.setColor(role, QColor(color))
    for role in (cr.WindowText, cr.Text, cr.ButtonText):
        pal.setColor(QPalette.ColorGroup.Disabled, role, QColor("#838383"))
    return pal


class Win7Style(QProxyStyle):
    """Fusion-based proxy style that draws authentic Win7 checkboxes, radio buttons, tabs, and animated progress bars."""

    def __init__(self, base_style: str = "Fusion", tab_extra_height: int = 3):
        super().__init__(base_style)
        self.tab_extra_height = tab_extra_height
        self._progress_bars: weakref.WeakSet[QProgressBar] = weakref.WeakSet()
        self._pulse_phase = 0.0
        self._pulse_timer = QTimer(self)
        self._pulse_timer.setInterval(33)
        self._pulse_timer.timeout.connect(self._tick_pulse)

    def polish(self, obj):
        super().polish(obj)
        if isinstance(obj, QProgressBar):
            self._progress_bars.add(obj)
            if not self._pulse_timer.isActive():
                self._pulse_timer.start()

    def unpolish(self, obj):
        if isinstance(obj, QProgressBar):
            self._progress_bars.discard(obj)
            if not self._progress_bars and self._pulse_timer.isActive():
                self._pulse_timer.stop()
        super().unpolish(obj)

    def _tick_pulse(self):
        self._pulse_phase = (self._pulse_phase + 0.014) % 2.0
        active = False
        for pb in list(self._progress_bars):
            active = True
            if pb.isVisible():
                pb.update()
        if not active:
            self._pulse_timer.stop()

    def pixelMetric(self, metric, option=None, widget=None):
        if metric in (
            QStyle.PixelMetric.PM_IndicatorWidth,
            QStyle.PixelMetric.PM_IndicatorHeight,
            QStyle.PixelMetric.PM_ExclusiveIndicatorWidth,
            QStyle.PixelMetric.PM_ExclusiveIndicatorHeight,
        ):
            return 15
        if metric == QStyle.PixelMetric.PM_ScrollBarExtent:
            return 17
        return super().pixelMetric(metric, option, widget)

    def sizeFromContents(self, ctype, option, size, widget=None):
        result = super().sizeFromContents(ctype, option, size, widget)
        if ctype == QStyle.ContentsType.CT_TabBarTab:
            result.setHeight(result.height() + self.tab_extra_height)
        return result

    def drawPrimitive(self, element, option, painter, widget=None):
        if element == QStyle.PrimitiveElement.PE_IndicatorCheckBox:
            self._draw_win7_checkbox(option, painter)
            return
        if element == QStyle.PrimitiveElement.PE_IndicatorRadioButton:
            self._draw_win7_radio(option, painter)
            return
        super().drawPrimitive(element, option, painter, widget)

    def drawControl(self, element, option, painter, widget=None):
        if element == QStyle.ControlElement.CE_ProgressBar:
            self._draw_win7_progress_groove(option, painter)
            self._draw_win7_progress_contents(option, painter, widget)
            self._draw_win7_progress_label(option, painter)
            return
        if element == QStyle.ControlElement.CE_ProgressBarGroove:
            self._draw_win7_progress_groove(option, painter)
            return
        if element == QStyle.ControlElement.CE_ProgressBarContents:
            self._draw_win7_progress_contents(option, painter, widget)
            return
        if element == QStyle.ControlElement.CE_ProgressBarLabel:
            self._draw_win7_progress_label(option, painter)
            return
        super().drawControl(element, option, painter, widget)

    def drawComplexControl(self, control, option, painter, widget=None):
        if control == QStyle.ComplexControl.CC_ScrollBar:
            self._draw_win7_scrollbar(option, painter, widget)
            return
        super().drawComplexControl(control, option, painter, widget)

    def _draw_win7_scrollbar(self, option, painter: QPainter, widget=None):
        is_horiz = bool(option.state & QStyle.StateFlag.State_Horizontal)
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        sunken = bool(option.state & QStyle.StateFlag.State_Sunken)
        active = option.activeSubControls

        r = option.rect
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        # Track
        track = QLinearGradient(r.topLeft(), r.bottomLeft() if is_horiz else r.topRight())
        track.setColorAt(0.0, QColor("#E9E9E9"))
        track.setColorAt(0.3, QColor("#F3F3F3"))
        track.setColorAt(1.0, QColor("#F7F7F7"))
        painter.fillRect(r, track)

        def _paint_gloss(rect: QRect, is_hot: bool, is_down: bool):
            g = QLinearGradient(rect.topLeft(), rect.bottomLeft() if is_horiz else rect.topRight())
            if is_down:
                g.setColorAt(0.00, QColor("#D5EEFC"))
                g.setColorAt(0.49, QColor("#B4DFF8"))
                g.setColorAt(0.50, QColor("#8ACAF0"))
                g.setColorAt(1.00, QColor("#68B3DB"))
                bdr = QColor("#2C628B")
            elif is_hot:
                g.setColorAt(0.00, QColor("#EAF6FD"))
                g.setColorAt(0.49, QColor("#D9F0FC"))
                g.setColorAt(0.50, QColor("#BEE6FD"))
                g.setColorAt(1.00, QColor("#A7D9F5"))
                bdr = QColor("#3C7FB1")
            else:
                g.setColorAt(0.00, QColor("#F4F4F4"))
                g.setColorAt(0.49, QColor("#E8E8E8"))
                g.setColorAt(0.50, QColor("#DCDCDC"))
                g.setColorAt(1.00, QColor("#D0D0D0"))
                bdr = QColor("#A6A6A6")
            painter.fillRect(rect, g)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            pen = QPen(bdr, 1)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.drawRect(rect.adjusted(0, 0, -1, -1))

        # Arrow buttons (sub-line & add-line)
        for sub, direction in (
            (QStyle.SubControl.SC_ScrollBarSubLine, "left" if is_horiz else "up"),
            (QStyle.SubControl.SC_ScrollBarAddLine, "right" if is_horiz else "down"),
        ):
            br = self.subControlRect(QStyle.ComplexControl.CC_ScrollBar, option, sub, widget)
            if not br.isValid() or br.isEmpty():
                continue
            hot = enabled and hovered and bool(active & sub)
            down = enabled and sunken and bool(active & sub)
            if hot or down:
                _paint_gloss(br.adjusted(1, 1, -1, -1), hot, down)

            cx, cy = br.center().x(), br.center().y()
            if direction == "up":
                pts = [QPoint(cx, cy - 2), QPoint(cx - 4, cy + 2), QPoint(cx + 4, cy + 2)]
            elif direction == "down":
                pts = [QPoint(cx, cy + 2), QPoint(cx - 4, cy - 2), QPoint(cx + 4, cy - 2)]
            elif direction == "left":
                pts = [QPoint(cx - 2, cy), QPoint(cx + 2, cy - 4), QPoint(cx + 2, cy + 4)]
            else:
                pts = [QPoint(cx + 2, cy), QPoint(cx - 2, cy - 4), QPoint(cx - 2, cy + 4)]
            arrow_col = QColor("#1E395B") if (hot or down) else (QColor("#555555") if enabled else QColor("#B0B0B0"))
            painter.setBrush(arrow_col)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(QPolygon(pts))

        # Slider thumb + classic Win7 3-line grip
        sr = self.subControlRect(QStyle.ComplexControl.CC_ScrollBar, option, QStyle.SubControl.SC_ScrollBarSlider, widget)
        if sr.isValid() and not sr.isEmpty() and enabled:
            thumb = sr.adjusted(1, 1, -1, -1)
            hot = hovered and bool(active & QStyle.SubControl.SC_ScrollBarSlider)
            down = sunken and bool(active & QStyle.SubControl.SC_ScrollBarSlider)
            _paint_gloss(thumb, hot, down)

            grip_col = QColor("#3C7FB1") if (hot or down) else QColor("#888888")
            cx, cy = thumb.center().x(), thumb.center().y()
            if not is_horiz and thumb.height() >= 22:
                for dy in (-3, 0, 3):
                    painter.fillRect(cx - 3, cy + dy, 7, 1, grip_col)
                    painter.fillRect(cx - 3, cy + dy + 1, 7, 1, QColor(255, 255, 255, 160))
            elif is_horiz and thumb.width() >= 22:
                for dx in (-3, 0, 3):
                    painter.fillRect(cx + dx, cy - 3, 1, 7, grip_col)
                    painter.fillRect(cx + dx + 1, cy - 3, 1, 7, QColor(255, 255, 255, 160))

        painter.restore()

    def _draw_win7_progress_groove(self, option, painter: QPainter):
        r = option.rect
        inner = r.adjusted(1, 1, -1, -1)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        track = QLinearGradient(r.topLeft(), r.bottomLeft())
        track.setColorAt(0.0, QColor("#D2D2D2"))
        track.setColorAt(0.45, QColor("#EAEAEA"))
        track.setColorAt(1.0, QColor("#DFDFDF"))
        painter.fillRect(inner, track)
        pen = QPen(QColor("#B2B2B2"), 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.drawRect(r.adjusted(0, 0, -1, -1))
        painter.restore()

    def _draw_win7_progress_contents(self, option, painter: QPainter, widget=None):
        if isinstance(widget, QProgressBar) and widget not in self._progress_bars:
            self._progress_bars.add(widget)
            if not self._pulse_timer.isActive():
                self._pulse_timer.start()

        inner = option.rect.adjusted(1, 1, -1, -1)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)

        green = QLinearGradient(inner.topLeft(), inner.bottomLeft())
        green.setColorAt(0.00, QColor("#A4F3A8"))
        green.setColorAt(0.49, QColor("#4DE056"))
        green.setColorAt(0.50, QColor("#06B025"))
        green.setColorAt(1.00, QColor("#1EC438"))

        if option.minimum == 0 and option.maximum == 0:
            chunk_w = max(48, inner.width() // 3)
            t = self._pulse_phase / 2.0
            cx = inner.x() - chunk_w + int(t * (inner.width() + chunk_w))
            painter.setClipRect(inner)
            painter.fillRect(QRect(cx, inner.y(), chunk_w, inner.height()), green)
        elif option.maximum > option.minimum:
            frac = max(0.0, min(1.0, (option.progress - option.minimum) / (option.maximum - option.minimum)))
            fill_w = int(round(inner.width() * frac))
            if fill_w > 0:
                fill_rect = QRect(inner.x(), inner.y(), fill_w, inner.height())
                painter.setClipRect(fill_rect)
                painter.fillRect(fill_rect, green)

                if self._pulse_phase <= 1.0 and fill_w > 8:
                    sheen_w = min(110, max(56, fill_w // 2))
                    sx = fill_rect.x() - sheen_w + int(self._pulse_phase * (fill_w + sheen_w))
                    sheen = QLinearGradient(sx, 0, sx + sheen_w, 0)
                    sheen.setColorAt(0.0, QColor(255, 255, 255, 0))
                    sheen.setColorAt(0.5, QColor(255, 255, 255, 145))
                    sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
                    painter.fillRect(QRect(sx, fill_rect.y(), sheen_w, fill_rect.height()), sheen)
        painter.restore()

    def _draw_win7_progress_label(self, option, painter: QPainter):
        if option.textVisible and option.text:
            painter.save()
            painter.setPen(QColor("#000000"))
            painter.drawText(option.rect, int(Qt.AlignmentFlag.AlignCenter), option.text)
            painter.restore()

    def _draw_win7_checkbox(self, option, painter: QPainter):
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
        checked = bool(option.state & QStyle.StateFlag.State_On)
        partial = bool(option.state & QStyle.StateFlag.State_NoChange)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)

        r = option.rect
        cx = r.x() + r.width() / 2.0
        cy = r.y() + r.height() / 2.0
        half = 5.5
        box = QRectF(cx - half, cy - half, half * 2.0, half * 2.0)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        grad = QLinearGradient(box.topLeft(), box.bottomRight())
        if not enabled:
            grad.setColorAt(0.0, QColor("#F4F4F4"))
            grad.setColorAt(1.0, QColor("#F4F4F4"))
        elif hovered:
            grad.setColorAt(0.0, QColor("#D9F0FC"))
            grad.setColorAt(1.0, QColor("#FFFFFF"))
        else:
            grad.setColorAt(0.0, QColor("#E2E6EA"))
            grad.setColorAt(1.0, QColor("#FFFFFF"))

        border = QColor("#3C7FB1") if (hovered and enabled) else (QColor("#707070") if enabled else QColor("#B1B1B1"))
        painter.setBrush(grad)
        painter.setPen(QPen(border, 1.0))
        painter.drawRect(box)

        if partial:
            fill = QColor("#1E5FA6") if enabled else QColor("#999999")
            painter.setBrush(fill)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(box.adjusted(2.8, 2.8, -2.8, -2.8))
        elif checked:
            tick = QColor("#1E395B") if enabled else QColor("#999999")
            painter.setPen(QPen(tick, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            painter.drawLine(QPoint(int(round(cx - 3)), int(round(cy))), QPoint(int(round(cx - 0.5)), int(round(cy + 3))))
            painter.drawLine(QPoint(int(round(cx - 0.5)), int(round(cy + 3))), QPoint(int(round(cx + 3.5)), int(round(cy - 3))))
        painter.restore()

    def _draw_win7_radio(self, option, painter: QPainter):
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)
        checked = bool(option.state & QStyle.StateFlag.State_On)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)

        r = option.rect
        cx = r.x() + r.width() / 2.0
        cy = r.y() + r.height() / 2.0
        rad = 5.5
        circle = QRectF(cx - rad, cy - rad, rad * 2.0, rad * 2.0)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        grad = QLinearGradient(circle.topLeft(), circle.bottomRight())
        if not enabled:
            grad.setColorAt(0.0, QColor("#F4F4F4"))
            grad.setColorAt(1.0, QColor("#F4F4F4"))
        elif hovered:
            grad.setColorAt(0.0, QColor("#D9F0FC"))
            grad.setColorAt(1.0, QColor("#FFFFFF"))
        else:
            grad.setColorAt(0.0, QColor("#E2E6EA"))
            grad.setColorAt(1.0, QColor("#FFFFFF"))

        border = QColor("#3C7FB1") if (hovered and enabled) else (QColor("#707070") if enabled else QColor("#B1B1B1"))
        painter.setBrush(grad)
        painter.setPen(QPen(border, 1.0))
        painter.drawEllipse(circle)

        if checked:
            dot = QColor("#1E5FA6") if enabled else QColor("#999999")
            painter.setBrush(dot)
            painter.setPen(Qt.PenStyle.NoPen)
            dot_r = 2.6
            painter.drawEllipse(QRectF(cx - dot_r, cy - dot_r, dot_r * 2.0, dot_r * 2.0))
        painter.restore()


def get_title_font() -> QFont:
    return QFont(_TITLE_FONT) if _TITLE_FONT is not None else QApplication.font()


def make_win7_icon(kind: str = "app") -> QPixmap:
    """Crisp Windows 7-styled icon without relying on modern Win11 shell icons."""
    if kind == "app":
        pm = QPixmap(16, 16)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.fillRect(1, 2, 14, 10, QColor("#003C74"))
        p.fillRect(2, 3, 12, 8, QColor("#E8EEF8"))
        p.fillRect(3, 4, 10, 6, QColor("#288EFF"))
        p.fillRect(5, 12, 6, 1, QColor("#003C74"))
        p.fillRect(3, 13, 10, 2, QColor("#003C74"))
        p.fillRect(4, 14, 8, 1, QColor("#FFFFFF"))
        p.end()
        return pm

    pm = QPixmap(32, 32)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    if kind == "warning":
        tri = QPolygon([QPoint(16, 2), QPoint(30, 29), QPoint(2, 29)])
        p.setBrush(QColor("#FFD428"))
        p.setPen(QPen(QColor("#7A5900"), 1.5))
        p.drawPolygon(tri)
        p.fillRect(15, 11, 3, 10, QColor("#000000"))
        p.fillRect(15, 23, 3, 3, QColor("#000000"))
    elif kind == "error":
        p.setBrush(QColor("#D93829"))
        p.setPen(QPen(QColor("#7A160D"), 1.5))
        p.drawEllipse(2, 2, 27, 27)
        p.setPen(QPen(QColor("#FFFFFF"), 3))
        p.drawLine(10, 10, 22, 22)
        p.drawLine(22, 10, 10, 22)
    elif kind == "question":
        p.setBrush(QColor("#2B78E4"))
        p.setPen(QPen(QColor("#0F3D8A"), 1.5))
        p.drawEllipse(2, 2, 27, 27)
        f = QFont("Trebuchet MS", 16, QFont.Weight.Bold)
        p.setFont(f)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(pm.rect(), int(Qt.AlignmentFlag.AlignCenter), "?")
    else:  # "info"
        p.setBrush(QColor("#2B78E4"))
        p.setPen(QPen(QColor("#0F3D8A"), 1.5))
        p.drawEllipse(2, 2, 27, 27)
        p.fillRect(14, 8, 4, 3, QColor("#FFFFFF"))
        p.fillRect(14, 13, 4, 11, QColor("#FFFFFF"))

    p.end()
    return pm


def apply_win7_theme(
    app: QApplication,
    *,
    pt: int = 9,
    title_pt: int = 9,
    font_family: str = "Segoe UI",
    tab_extra_height: int = 3,
    disable_combo_wheel: bool = True,
) -> tuple[QFont, QFont]:
    """Apply Windows 7 Aero style, palette, QSS, and Segoe UI fonts."""
    app.setStyle(Win7Style("Fusion", tab_extra_height=tab_extra_height))
    app.setPalette(make_win7_palette())
    app.setStyleSheet(WIN7_AERO_QSS)

    global _WHEEL_FILTER
    if disable_combo_wheel:
        if _WHEEL_FILTER is None:
            _WHEEL_FILTER = _NoWheelComboFilter()
        app.installEventFilter(_WHEEL_FILTER)

    fallbacks = [font_family, "Ubuntu", "Cantarell", "Helvetica Neue", "DejaVu Sans", "Sans Serif"]
    regular_font = QFont(font_family)
    regular_font.setFamilies(fallbacks)
    regular_font.setPointSize(pt)
    app.setFont(regular_font)

    title_font = QFont(font_family)
    title_font.setFamilies(fallbacks)
    title_font.setPointSize(title_pt)

    global _TITLE_FONT
    _TITLE_FONT = QFont(title_font)
    return regular_font, title_font