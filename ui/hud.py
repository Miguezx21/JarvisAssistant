"""
ui/hud.py — Ventana principal del HUD de Jarvis.
Dashboard estilo Iron Man: paneles izquierdo/central/derecho + Brain en hilo secundario.
"""
from PyQt6.QtCore import QObject, QPoint, QRect, Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from core.brain import Brain
from ui.widgets.center_panel import CenterPanel
from ui.widgets.left_panel import LeftPanel
from ui.widgets.right_panel import RightPanel

_BG = QColor(5, 10, 15)
_AC = QColor(0, 229, 204)
_EDGE = 7


class _BrainWorker(QObject):
    finished = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._brain: Brain | None = None
        self._message = ""

    def set_message(self, msg: str):
        self._message = msg

    def run(self):
        if self._brain is None:
            self._brain = Brain()
        self.finished.emit(self._brain.ask(self._message))


class JarvisHUD(QWidget):
    def __init__(self):
        super().__init__()
        self._drag_pos: QPoint | None = None
        self._resize_edge: str = ""
        self._resize_start: QPoint | None = None
        self._resize_geom: QRect | None = None
        self._setup_window()
        self._build_ui()
        self._setup_brain()

    def _setup_window(self):
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("Jarvis HUD")
        self.setMinimumSize(900, 600)
        screen = QApplication.primaryScreen().availableGeometry()
        w = min(1300, screen.width() - 60)
        h = min(820, screen.height() - 80)
        self.resize(w, h)
        self.move((screen.width() - w) // 2, max(20, (screen.height() - h) // 2))

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(1, 1, 1, 1)
        root.setSpacing(0)

        # ── Title bar ─────────────────────────────────────────────────────────
        bar = QHBoxLayout()
        bar.setContentsMargins(14, 6, 12, 6)

        title = QLabel("JARVIS  ·  PERSONAL AI  ·  v3.0  ·  Quito, Ecuador")
        title.setStyleSheet(
            "color: #3A6070; font: 10px 'Courier New'; "
            "letter-spacing: 2px; background: transparent;"
        )

        min_btn = QPushButton("─")
        close_btn = QPushButton("✕")
        for btn in (min_btn, close_btn):
            btn.setFixedSize(26, 22)
        min_btn.setStyleSheet("""
            QPushButton {
                background: rgba(0,229,204,40); color: #00E5CC;
                border: none; border-radius: 4px; font: 12px;
            }
            QPushButton:hover { background: rgba(0,229,204,90); }
        """)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(220,50,50,80); color: #FF8080;
                border: none; border-radius: 4px; font: 12px;
            }
            QPushButton:hover { background: rgba(220,50,50,160); }
        """)
        min_btn.clicked.connect(self.showMinimized)
        close_btn.clicked.connect(self.close)

        bar.addWidget(title)
        bar.addStretch()
        bar.addWidget(min_btn)
        bar.addWidget(close_btn)
        root.addLayout(bar)

        # ── Three panels ──────────────────────────────────────────────────────
        panels = QHBoxLayout()
        panels.setContentsMargins(0, 0, 0, 0)
        panels.setSpacing(0)

        self._left = LeftPanel()
        self._center = CenterPanel()
        self._right = RightPanel()

        self._center.message_sent.connect(self._on_message)

        panels.addWidget(self._left, 27)
        panels.addWidget(self._center, 46)
        panels.addWidget(self._right, 27)
        root.addLayout(panels, 1)

    def _setup_brain(self):
        self._thread = QThread(self)
        self._worker = _BrainWorker()
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_response)
        self._worker.finished.connect(self._thread.quit)

    def _on_message(self, text: str):
        if self._thread.isRunning():
            return
        self._center.set_state("thinking")
        self._worker.set_message(text)
        self._thread.start()

    def _on_response(self, response: str):
        self._center.set_state("idle")
        self._center.show_response(response)

    # ── Cierre limpio ────────────────────────────────────────────────────────
    def closeEvent(self, event):  # noqa: N802
        if self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(3000)
        event.accept()

    # ── Paint ─────────────────────────────────────────────────────────────────
    def paintEvent(self, event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        p.fillRect(0, 0, w, h, _BG)
        p.setPen(QPen(_AC, 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(0, 0, w - 1, h - 1)

        # Corner accents
        L = 36
        p.setPen(QPen(_AC, 2))
        for ax, ay, bx, by, cx, cy in [
            (0, 0, L, 0, 0, L),
            (w - 1, 0, w - 1 - L, 0, w - 1, L),
            (0, h - 1, L, h - 1, 0, h - 1 - L),
            (w - 1, h - 1, w - 1 - L, h - 1, w - 1, h - 1 - L),
        ]:
            p.drawLine(ax, ay, bx, by)
            p.drawLine(ax, ay, cx, cy)

        # Panel dividers
        div = QColor(0, 229, 204, 35)
        p.setPen(QPen(div, 1))
        lx = int(w * 0.27)
        rx = int(w * 0.73)
        p.drawLine(lx, 34, lx, h - 10)
        p.drawLine(rx, 34, rx, h - 10)
        p.drawLine(0, 34, w, 34)

        # Diagonal connectors from center to corners (decorative)
        conn = QColor(0, 229, 204, 18)
        p.setPen(QPen(conn, 1))
        cx2 = w // 2
        cy2 = h // 2
        p.drawLine(lx, 34, cx2 - 60, cy2 - 80)
        p.drawLine(lx, h - 10, cx2 - 60, cy2 + 80)
        p.drawLine(rx, 34, cx2 + 60, cy2 - 80)
        p.drawLine(rx, h - 10, cx2 + 60, cy2 + 80)

        p.end()

    # ── Drag ──────────────────────────────────────────────────────────────────
    def mousePressEvent(self, event):  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            local = event.position().toPoint()
            self._resize_edge = self._hit_edge(local)
            if self._resize_edge:
                self._resize_start = event.globalPosition().toPoint()
                self._resize_geom = self.geometry()
            else:
                self._drag_pos = (
                    event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                )

    def mouseMoveEvent(self, event):  # noqa: N802
        local = event.position().toPoint()
        if self._resize_edge and self._resize_start:
            self._do_resize(event.globalPosition().toPoint())
        elif self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
        else:
            self.setCursor(
                self._CURSORS.get(self._hit_edge(local), Qt.CursorShape.ArrowCursor)
            )

    def mouseReleaseEvent(self, _event):  # noqa: N802
        self._drag_pos = None
        self._resize_edge = ""
        self._resize_start = None
        self._resize_geom = None
        self.setCursor(Qt.CursorShape.ArrowCursor)

    # ── Resize ────────────────────────────────────────────────────────────────
    def _hit_edge(self, pos: QPoint) -> str:
        x, y, w, h = pos.x(), pos.y(), self.width(), self.height()
        top = y < _EDGE
        left = x < _EDGE
        right = x > w - _EDGE
        bot = y > h - _EDGE
        if top and left:  return "tl"
        if top and right: return "tr"
        if bot and left:  return "bl"
        if bot and right: return "br"
        if top:   return "t"
        if left:  return "l"
        if right: return "r"
        if bot:   return "b"
        return ""

    _CURSORS = {
        "tl": Qt.CursorShape.SizeFDiagCursor, "br": Qt.CursorShape.SizeFDiagCursor,
        "tr": Qt.CursorShape.SizeBDiagCursor, "bl": Qt.CursorShape.SizeBDiagCursor,
        "t":  Qt.CursorShape.SizeVerCursor,   "b":  Qt.CursorShape.SizeVerCursor,
        "l":  Qt.CursorShape.SizeHorCursor,   "r":  Qt.CursorShape.SizeHorCursor,
    }

    def _do_resize(self, gp: QPoint):
        dx = gp.x() - self._resize_start.x()
        dy = gp.y() - self._resize_start.y()
        g = self._resize_geom
        x, y, w, h = g.x(), g.y(), g.width(), g.height()
        mw, mh = self.minimumWidth(), self.minimumHeight()
        e = self._resize_edge
        nx, ny, nw, nh = x, y, w, h
        if "l" in e:
            nw = max(mw, w - dx)
            nx = x + (w - nw)
        if "r" in e:
            nw = max(mw, w + dx)
        if "t" in e:
            nh = max(mh, h - dy)
            ny = y + (h - nh)
        if "b" in e:
            nh = max(mh, h + dy)
        self.setGeometry(nx, ny, nw, nh)
