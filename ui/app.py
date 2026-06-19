"""
ui/app.py — Ventana principal de Jarvis.
Orbe flotante + panel lateral expandible.
Soporta arrastre para mover y arrastre de bordes para redimensionar.
"""

from PyQt6.QtCore import QObject, QPoint, QRect, Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QWidget

from core.brain import Brain
from ui.orb import OrbWidget
from ui.panel import ChatPanel

_ORB_W = 120
_PANEL_DEFAULT_W = 480
_PANEL_DEFAULT_H = 520
_EDGE = 7  # pixeles desde el borde para activar resize


class _BrainWorker(QObject):
    finished = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._brain: Brain | None = None  # init lazy en el primer mensaje
        self._message = ""

    def set_message(self, msg: str):
        self._message = msg

    def run(self):
        if self._brain is None:
            self._brain = Brain()
        self.finished.emit(self._brain.ask(self._message))

    def reset(self):
        if self._brain:
            self._brain.reset()


class JarvisWindow(QWidget):
    def __init__(self):
        super().__init__()
        self._panel_open = False
        self._drag_pos: QPoint | None = None
        self._resize_edge: str = ""
        self._resize_start: QPoint | None = None
        self._resize_geom: QRect | None = None
        self._setup_window()
        self._build_ui()
        self._setup_worker()
        self._anchor()

    def _setup_window(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(_ORB_W, _ORB_W)

    def _build_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._orb = OrbWidget()
        self._orb.clicked.connect(self._toggle_panel)

        self._panel = ChatPanel()
        self._panel.message_sent.connect(self._on_message)
        self._panel.setVisible(False)

        layout.addWidget(self._orb)
        layout.addWidget(self._panel)
        self.resize(_ORB_W, _ORB_W)

    def _setup_worker(self):
        self._thread = QThread(self)
        self._worker = _BrainWorker()
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_response)
        self._worker.finished.connect(self._thread.quit)

    def _anchor(self):
        geo = QApplication.primaryScreen().availableGeometry()
        x = geo.right() - self.width() - 20
        y = geo.bottom() - self.height() - 20
        self.move(x, y)

    def _toggle_panel(self):
        self._panel_open = not self._panel_open
        self._panel.setVisible(self._panel_open)
        if self._panel_open:
            self.setMinimumSize(_ORB_W + 300, 300)
            self.resize(_ORB_W + _PANEL_DEFAULT_W, _PANEL_DEFAULT_H)
        else:
            self.setMinimumSize(_ORB_W, _ORB_W)
            self.resize(_ORB_W, _ORB_W)
        self._anchor()

    def _on_message(self, text: str):
        if self._thread.isRunning():
            return
        self._panel.set_input_enabled(False)
        self._orb.set_state("thinking")
        self._worker.set_message(text)
        self._thread.start()

    def _on_response(self, response: str):
        self._panel.add_bubble(response, is_user=False)
        self._panel.set_input_enabled(True)
        self._orb.set_state("idle")

    # ── Deteccion de borde ────────────────────────────────────────────────────
    def _hit_edge(self, pos: QPoint) -> str:
        x, y, w, h = pos.x(), pos.y(), self.width(), self.height()
        top   = y < _EDGE
        left  = x < _EDGE
        right = x > w - _EDGE
        bot   = y > h - _EDGE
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
        "tl": Qt.CursorShape.SizeFDiagCursor,
        "br": Qt.CursorShape.SizeFDiagCursor,
        "tr": Qt.CursorShape.SizeBDiagCursor,
        "bl": Qt.CursorShape.SizeBDiagCursor,
        "t":  Qt.CursorShape.SizeVerCursor,
        "b":  Qt.CursorShape.SizeVerCursor,
        "l":  Qt.CursorShape.SizeHorCursor,
        "r":  Qt.CursorShape.SizeHorCursor,
    }

    # ── Eventos de raton ──────────────────────────────────────────────────────
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            local = event.position().toPoint()
            self._resize_edge = self._hit_edge(local)
            if self._resize_edge:
                self._resize_start = event.globalPosition().toPoint()
                self._resize_geom = self.geometry()
            else:
                self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        local = event.position().toPoint()
        if self._resize_edge and self._resize_start:
            self._do_resize(event.globalPosition().toPoint())
        elif self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
        else:
            edge = self._hit_edge(local)
            self.setCursor(self._CURSORS.get(edge, Qt.CursorShape.ArrowCursor))

    def mouseReleaseEvent(self, _event):
        self._drag_pos = None
        self._resize_edge = ""
        self._resize_start = None
        self._resize_geom = None
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def _do_resize(self, global_pos: QPoint):
        delta_x = global_pos.x() - self._resize_start.x()
        delta_y = global_pos.y() - self._resize_start.y()
        g = self._resize_geom
        x, y, w, h = g.x(), g.y(), g.width(), g.height()
        min_w, min_h = self.minimumWidth(), self.minimumHeight()
        e = self._resize_edge

        new_x, new_y, new_w, new_h = x, y, w, h

        if "l" in e:
            new_w = max(min_w, w - delta_x)
            new_x = x + (w - new_w)
        if "r" in e:
            new_w = max(min_w, w + delta_x)
        if "t" in e:
            new_h = max(min_h, h - delta_y)
            new_y = y + (h - new_h)
        if "b" in e:
            new_h = max(min_h, h + delta_y)

        self.setGeometry(new_x, new_y, new_w, new_h)

    def paintEvent(self, event):
        pass
