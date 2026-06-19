"""
ui/panel.py — Panel lateral de chat: burbujas de conversacion + campo de entrada.
"""

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

_STYLE_BUBBLE_USER = """
    QLabel {
        background: rgba(0, 100, 120, 210);
        color: #E0F7FA;
        border: 1px solid #00E5CC;
        border-radius: 12px;
        padding: 8px 12px;
        font-size: 13px;
        font-family: 'Segoe UI', sans-serif;
    }
"""
_STYLE_BUBBLE_JARVIS = """
    QLabel {
        background: rgba(15, 25, 35, 210);
        color: #B2EBF2;
        border: 1px solid rgba(0, 150, 160, 100);
        border-radius: 12px;
        padding: 8px 12px;
        font-size: 13px;
        font-family: 'Segoe UI', sans-serif;
    }
"""


class _Bubble(QLabel):
    def __init__(self, text: str, is_user: bool, parent=None):
        super().__init__(text, parent)
        self.setWordWrap(True)
        self.setMaximumWidth(340)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        self.setStyleSheet(_STYLE_BUBBLE_USER if is_user else _STYLE_BUBBLE_JARVIS)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)


class ChatPanel(QWidget):
    message_sent = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(300)
        self.setStyleSheet("""
            QWidget {
                background: rgba(8, 12, 18, 230);
                border-left: 1px solid rgba(0, 229, 204, 55);
            }
        """)
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        header = QLabel("  J . A . R . V . I . S")
        header.setFixedHeight(44)
        header.setStyleSheet("""
            QLabel {
                background: rgba(0, 229, 204, 18);
                color: #00E5CC;
                font-size: 13px;
                font-weight: bold;
                font-family: 'Courier New', monospace;
                letter-spacing: 4px;
                border-bottom: 1px solid rgba(0, 229, 204, 55);
            }
        """)
        root.addWidget(header)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.verticalScrollBar().setStyleSheet("""
            QScrollBar:vertical {
                background: transparent; width: 4px; margin: 0;
            }
            QScrollBar::handle:vertical {
                background: rgba(0,229,204,70); border-radius: 2px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self._container = QWidget()
        self._container.setStyleSheet("background: transparent;")
        self._chat = QVBoxLayout(self._container)
        self._chat.setContentsMargins(12, 12, 12, 12)
        self._chat.setSpacing(10)
        self._chat.addStretch()

        scroll.setWidget(self._container)
        self._scroll = scroll
        root.addWidget(scroll)

        # Input bar
        bar = QFrame()
        bar.setStyleSheet("""
            QFrame {
                background: rgba(5, 10, 15, 240);
                border-top: 1px solid rgba(0, 229, 204, 55);
            }
        """)
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(10, 8, 10, 8)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Escribe un mensaje...")
        self._input.setStyleSheet("""
            QLineEdit {
                background: rgba(0, 229, 204, 10);
                color: #E0F7FA;
                border: 1px solid rgba(0, 229, 204, 45);
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                font-family: 'Segoe UI', sans-serif;
            }
            QLineEdit:focus { border: 1px solid rgba(0, 229, 204, 140); }
            QLineEdit:disabled { color: rgba(180,200,200,100); }
        """)
        self._input.returnPressed.connect(self._send)

        btn = QPushButton("▶")
        btn.setFixedSize(36, 36)
        btn.setStyleSheet("""
            QPushButton {
                background: rgba(0, 229, 204, 180);
                color: #050F14;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover   { background: rgba(0, 229, 204, 230); }
            QPushButton:pressed { background: rgba(0, 180, 160, 230); }
            QPushButton:disabled { background: rgba(0,229,204,50); }
        """)
        btn.clicked.connect(self._send)
        self._send_btn = btn

        bar_layout.addWidget(self._input)
        bar_layout.addWidget(btn)
        root.addWidget(bar)

    def _send(self):
        text = self._input.text().strip()
        if not text:
            return
        self._input.clear()
        self.add_bubble(text, is_user=True)
        self.message_sent.emit(text)

    def add_bubble(self, text: str, is_user: bool):
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        bubble = _Bubble(text, is_user)
        if is_user:
            row.addStretch()
            row.addWidget(bubble)
        else:
            row.addWidget(bubble)
            row.addStretch()
        self._chat.insertLayout(self._chat.count() - 1, row)
        QTimer.singleShot(50, lambda: self._scroll.verticalScrollBar().setValue(
            self._scroll.verticalScrollBar().maximum()
        ))

    def set_input_enabled(self, enabled: bool):
        self._input.setEnabled(enabled)
        self._send_btn.setEnabled(enabled)
        self._input.setPlaceholderText(
            "Escribe un mensaje..." if enabled else "Jarvis está pensando..."
        )
