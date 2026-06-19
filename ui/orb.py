"""
ui/orb.py — Orbe animado de Jarvis. Dibuja un circulo neon con pulso y glow.
Estados: idle (turquesa, pulso lento), thinking (azul, pulso rapido), speaking (verde, medio).
"""

import math

from PyQt6.QtCore import Qt, QRectF, QTimer, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import QWidget

_COLORS = {
    "idle":     {"core": QColor(0, 229, 204), "deep": QColor(0, 130, 120), "glow": QColor(0, 229, 204)},
    "thinking": {"core": QColor(0, 170, 255), "deep": QColor(0, 70, 180),  "glow": QColor(0, 170, 255)},
    "speaking": {"core": QColor(0, 255, 140), "deep": QColor(0, 140, 70),  "glow": QColor(0, 255, 140)},
}
_SPEED = {"idle": 0.03, "thinking": 0.14, "speaking": 0.07}


class OrbWidget(QWidget):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 120)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._state = "idle"
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(30)

    def set_state(self, state: str):
        if state in _COLORS:
            self._state = state

    def _tick(self):
        self._phase = (self._phase + _SPEED[self._state]) % (2 * math.pi)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        pulse = 0.08 * math.sin(self._phase)
        r = min(w, h) * 0.35 * (1 + pulse)

        col = _COLORS[self._state]

        # Glow rings
        for i in range(4):
            gr = r + 10 + i * 9
            alpha = max(0, 45 - i * 11)
            glow = QRadialGradient(cx, cy, gr)
            c = col["glow"]
            glow.setColorAt(0.0, QColor(c.red(), c.green(), c.blue(), alpha))
            glow.setColorAt(1.0, QColor(0, 0, 0, 0))
            p.setBrush(QBrush(glow))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(cx - gr, cy - gr, gr * 2, gr * 2))

        # Core orb
        grad = QRadialGradient(cx - r * 0.25, cy - r * 0.30, r)
        grad.setColorAt(0.00, QColor(255, 255, 255, 200))
        grad.setColorAt(0.20, col["core"])
        grad.setColorAt(1.00, col["deep"])
        p.setBrush(QBrush(grad))
        c = col["core"]
        p.setPen(QPen(QColor(c.red(), c.green(), c.blue(), 80), 1))
        p.drawEllipse(QRectF(cx - r, cy - r, r * 2, r * 2))

        p.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
