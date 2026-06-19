"""
ui/widgets/center_panel.py — Panel central del HUD.
Orbe animado J.A.R.V.I.S. con anillos, gauge, indicadores y chat.
"""
import math

from PyQt6.QtCore import Qt, QRectF, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QPainter, QPen, QRadialGradient,
)
from PyQt6.QtWidgets import (
    QLabel, QLineEdit, QSizePolicy, QVBoxLayout, QWidget,
)

_STATES = {
    "idle":      {"accent": QColor(0, 229, 204), "deep": QColor(0, 70, 110),  "label": "ACTIVE",     "color": "#507070", "speed": 0.022},
    "listening": {"accent": QColor(0, 255, 145), "deep": QColor(0, 110, 55),  "label": "LISTENING",  "color": "#00FF91", "speed": 0.11},
    "thinking":  {"accent": QColor(0, 160, 255), "deep": QColor(0, 50, 160),  "label": "PROCESSING", "color": "#00A0FF", "speed": 0.09},
}


class _OrbCanvas(QWidget):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(260, 260)
        self._phase = 0.0
        self._ring = 0.0
        self._state = "idle"

    def update_anim(self, phase: float, ring: float, state: str):
        self._phase = phase
        self._ring = ring
        self._state = state
        self.update()

    def paintEvent(self, event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0

        cfg = _STATES[self._state]
        ac = cfg["accent"]
        dp = cfg["deep"]

        r = min(w, h) * 0.295
        pulse = 0.038 * math.sin(self._phase)
        cr = r * (1 + pulse)

        # ── Outer glow halos ─────────────────────────────────────────────────
        for factor, alpha in ((2.1, 6), (1.75, 10), (1.45, 16), (1.2, 22)):
            gr = r * factor
            g = QRadialGradient(cx, cy, gr)
            g.setColorAt(0, QColor(ac.red(), ac.green(), ac.blue(), alpha))
            g.setColorAt(1, QColor(0, 0, 0, 0))
            p.setBrush(QBrush(g))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(cx - gr, cy - gr, gr * 2, gr * 2))

        # ── Outer segmented ring ──────────────────────────────────────────────
        ring_r = r * 1.42
        pen = QPen(QColor(ac.red(), ac.green(), ac.blue(), 55), 1)
        pen.setStyle(Qt.PenStyle.DotLine)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QRectF(cx - ring_r, cy - ring_r, ring_r * 2, ring_r * 2))

        # ── Second static ring ────────────────────────────────────────────────
        r2 = r * 1.18
        p.setPen(QPen(QColor(ac.red(), ac.green(), ac.blue(), 35), 1))
        p.drawEllipse(QRectF(cx - r2, cy - r2, r2 * 2, r2 * 2))

        # ── Rotating scanner arcs ─────────────────────────────────────────────
        arc_r = r * 1.42
        arc_pen = QPen(ac, 2)
        p.setPen(arc_pen)
        start = int((-self._ring * 180 / math.pi % 360) * 16)
        p.drawArc(QRectF(cx - arc_r, cy - arc_r, arc_r * 2, arc_r * 2), start, 50 * 16)
        p.drawArc(QRectF(cx - arc_r, cy - arc_r, arc_r * 2, arc_r * 2), start + 180 * 16, 50 * 16)

        # ── Gold gauge arc (bottom) ───────────────────────────────────────────
        gauge_r = r * 1.20
        p.setPen(QPen(QColor(255, 195, 0, 140), 3))
        p.drawArc(QRectF(cx - gauge_r, cy - gauge_r, gauge_r * 2, gauge_r * 2),
                  -25 * 16, -130 * 16)

        # ── Indicator dots on outer ring ──────────────────────────────────────
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(16):
            angle = (i / 16) * 2 * math.pi + self._ring * 0.4
            dx = cx + ring_r * math.cos(angle)
            dy = cy + ring_r * math.sin(angle)
            is_major = i % 4 == 0
            alpha = 200 if is_major else 55
            size = 4 if is_major else 2
            p.setBrush(QColor(ac.red(), ac.green(), ac.blue(), alpha))
            p.drawEllipse(QRectF(dx - size / 2, dy - size / 2, size, size))

        # ── Core glow ─────────────────────────────────────────────────────────
        cg = QRadialGradient(cx, cy, cr * 1.35)
        cg.setColorAt(0, QColor(ac.red(), ac.green(), ac.blue(), 85))
        cg.setColorAt(1, QColor(0, 0, 0, 0))
        p.setBrush(QBrush(cg))
        p.setPen(Qt.PenStyle.NoPen)
        tmp = cr * 1.35
        p.drawEllipse(QRectF(cx - tmp, cy - tmp, tmp * 2, tmp * 2))

        # ── Core sphere ───────────────────────────────────────────────────────
        sg = QRadialGradient(cx - cr * 0.22, cy - cr * 0.28, cr)
        sg.setColorAt(0.00, QColor(220, 255, 252, 215))
        sg.setColorAt(0.18, ac)
        sg.setColorAt(0.65, QColor(dp.red(), dp.green(), dp.blue(), 255))
        sg.setColorAt(1.00, QColor(0, 8, 20, 255))
        p.setBrush(QBrush(sg))
        p.setPen(QPen(QColor(ac.red(), ac.green(), ac.blue(), 70), 1))
        p.drawEllipse(QRectF(cx - cr, cy - cr, cr * 2, cr * 2))

        # ── Inner ring on orb surface ─────────────────────────────────────────
        ir = cr * 0.86
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(ac.red(), ac.green(), ac.blue(), 38), 1))
        p.drawEllipse(QRectF(cx - ir, cy - ir, ir * 2, ir * 2))

        # ── J.A.R.V.I.S. text ────────────────────────────────────────────────
        font_size = max(10, int(cr * 0.21))
        p.setPen(QColor(215, 255, 250, 225))
        p.setFont(QFont("Courier New", font_size, QFont.Weight.Bold))
        p.drawText(
            QRectF(cx - cr, cy - cr * 0.18, cr * 2, cr * 0.44),
            Qt.AlignmentFlag.AlignCenter,
            "J.A.R.V.I.S.",
        )

        # ── Dot separator ─────────────────────────────────────────────────────
        p.setPen(QColor(ac.red(), ac.green(), ac.blue(), 90))
        p.setFont(QFont("Courier New", max(6, int(cr * 0.09))))
        p.drawText(
            QRectF(cx - cr, cy + cr * 0.06, cr * 2, cr * 0.28),
            Qt.AlignmentFlag.AlignCenter,
            "· · · · ·",
        )

        p.end()

    def mousePressEvent(self, event):  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            cx, cy = self.width() / 2.0, self.height() / 2.0
            dx = event.position().x() - cx
            dy = event.position().y() - cy
            r = min(self.width(), self.height()) * 0.295 * 1.45
            if dx * dx + dy * dy <= r * r:
                self.clicked.emit()


class CenterPanel(QWidget):
    message_sent = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("QWidget { background: transparent; }")
        self._state = "idle"
        self._phase = 0.0
        self._ring = 0.0
        self._build_ui()

        t = QTimer(self)
        t.timeout.connect(self._tick)
        t.start(28)

    def _build_ui(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 16, 0, 16)
        v.setSpacing(8)
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._canvas = _OrbCanvas()
        self._canvas.clicked.connect(self._toggle_input)

        self._status = QLabel("ACTIVE")
        self._status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status.setStyleSheet(
            "color: #507070; font: 11px 'Courier New'; letter-spacing: 6px; background: transparent;"
        )

        hint = QLabel("[ haz clic en el orbe para escribir · voz disponible en paso 4 ]")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet(
            "color: #2A5060; font: 9px 'Courier New'; background: transparent;"
        )

        self._input = QLineEdit()
        self._input.setPlaceholderText("Escribe tu mensaje para Jarvis...")
        self._input.setMaximumWidth(400)
        self._input.setVisible(False)
        self._input.setStyleSheet("""
            QLineEdit {
                background: rgba(0, 229, 204, 8);
                color: #E0F7FA;
                border: 1px solid rgba(0, 229, 204, 70);
                border-radius: 8px;
                padding: 8px 14px;
                font: 13px 'Segoe UI';
            }
            QLineEdit:focus { border-color: rgba(0, 229, 204, 160); }
            QLineEdit:disabled { color: rgba(180,220,220,80); }
        """)
        self._input.returnPressed.connect(self._send)

        self._response = QLabel("")
        self._response.setWordWrap(True)
        self._response.setMaximumWidth(480)
        self._response.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._response.setVisible(False)
        self._response.setStyleSheet("""
            QLabel {
                color: #C0ECEC;
                font: 13px 'Segoe UI';
                background: rgba(0, 18, 28, 190);
                border: 1px solid rgba(0, 229, 204, 35);
                border-radius: 10px;
                padding: 10px 18px;
            }
        """)

        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(lambda: self._response.setVisible(False))

        v.addStretch()
        v.addWidget(self._canvas, 1, Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self._status, 0, Qt.AlignmentFlag.AlignCenter)
        v.addWidget(hint, 0, Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self._input, 0, Qt.AlignmentFlag.AlignCenter)
        v.addWidget(self._response, 0, Qt.AlignmentFlag.AlignCenter)
        v.addStretch()

    def _tick(self):
        cfg = _STATES[self._state]
        self._phase = (self._phase + cfg["speed"]) % (2 * 3.14159)
        self._ring = (self._ring + 0.007) % (2 * 3.14159)
        self._canvas.update_anim(self._phase, self._ring, self._state)

    def _toggle_input(self):
        visible = not self._input.isVisible()
        self._input.setVisible(visible)
        if visible:
            self._input.setFocus()
            if self._state == "idle":
                self.set_state("listening")
        else:
            if self._state == "listening":
                self.set_state("idle")

    def _send(self):
        text = self._input.text().strip()
        if not text:
            return
        self._input.clear()
        self._input.setEnabled(False)
        self.message_sent.emit(text)

    def set_state(self, state: str):
        self._state = state
        cfg = _STATES.get(state, _STATES["idle"])
        self._status.setText(cfg["label"])
        self._status.setStyleSheet(
            f"color: {cfg['color']}; font: 11px 'Courier New'; "
            f"letter-spacing: 6px; background: transparent;"
        )
        if state in ("idle", "thinking"):
            self._input.setEnabled(state == "idle")

    def show_response(self, text: str):
        self._input.setEnabled(True)
        self._response.setText(text)
        self._response.setVisible(True)
        self._hide_timer.start(14_000)
