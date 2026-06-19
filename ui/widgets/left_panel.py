"""
ui/widgets/left_panel.py — Panel izquierdo del HUD.
Secciones: SESSION (reloj Quito + RAM/CPU) + OBSIDIAN + SPOTIFY.
"""
from pathlib import Path
from datetime import datetime, timezone, timedelta

try:
    import zoneinfo
    _TZ = zoneinfo.ZoneInfo("America/Guayaquil")
except Exception:
    _TZ = timezone(timedelta(hours=-5))

try:
    import psutil
    _HAS_PSUTIL = True
except ImportError:
    _HAS_PSUTIL = False

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QProgressBar, QFrame, QPushButton,
    QTreeWidget, QTreeWidgetItem,
)
from PyQt6.QtCore import Qt, QTimer

from config import OBSIDIAN_VAULT_PATH

_S = "color: #507070; font: bold 10px 'Courier New'; letter-spacing: 3px; background: transparent;"
_T = "color: #B0E8E8; font: 11px 'Courier New'; background: transparent;"
_D = "color: #3A6070; font: 10px 'Courier New'; background: transparent;"


def _hline() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setStyleSheet("background: rgba(0,229,204,30); max-height: 1px; border: none;")
    return f


def _sec(title: str) -> QLabel:
    lbl = QLabel(title)
    lbl.setStyleSheet(_S)
    return lbl


class LeftPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("QWidget { background: transparent; }")
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 14, 8, 14)
        v.setSpacing(0)

        v.addWidget(self._session())
        v.addWidget(_hline())
        v.addSpacing(10)
        v.addWidget(self._obsidian())
        v.addWidget(_hline())
        v.addSpacing(10)
        v.addWidget(self._spotify())
        v.addStretch()

    # ── SESSION ───────────────────────────────────────────────────────────────
    def _session(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 12)
        v.setSpacing(5)

        v.addWidget(_sec("SESSION"))

        self._clock = QLabel("00:00")
        self._clock.setStyleSheet(
            "color: #00E5CC; font: bold 38px 'Courier New'; background: transparent;"
        )
        v.addWidget(self._clock)

        self._date = QLabel("")
        self._date.setStyleSheet(_D)
        v.addWidget(self._date)

        self._ram_lbl = QLabel("MEM: --")
        self._ram_lbl.setStyleSheet(_T)
        v.addWidget(self._ram_lbl)

        self._ram_bar = QProgressBar()
        self._ram_bar.setRange(0, 100)
        self._ram_bar.setTextVisible(False)
        self._ram_bar.setFixedHeight(5)
        self._ram_bar.setStyleSheet("""
            QProgressBar {
                background: rgba(0,229,204,15);
                border: none; border-radius: 2px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #0088FF, stop:1 #00E5CC);
                border-radius: 2px;
            }
        """)
        v.addWidget(self._ram_bar)

        self._cpu_lbl = QLabel("CPU: --%")
        self._cpu_lbl.setStyleSheet(_T)
        v.addWidget(self._cpu_lbl)

        t = QTimer(w)
        t.timeout.connect(self._tick)
        t.start(1000)
        self._tick()
        return w

    def _tick(self):
        now = datetime.now(_TZ)
        self._clock.setText(now.strftime("%H:%M"))
        self._date.setText(now.strftime("%a %d %b %Y  |  Quito"))
        if _HAS_PSUTIL:
            ram = psutil.virtual_memory()
            self._ram_lbl.setText(
                f"MEM: {ram.used/1e9:.1f}GB / {ram.total/1e9:.1f}GB  ({ram.percent:.0f}%)"
            )
            self._ram_bar.setValue(int(ram.percent))
            self._cpu_lbl.setText(f"CPU: {psutil.cpu_percent():.0f}%")
        else:
            self._ram_lbl.setText("MEM: instala psutil")

    # ── OBSIDIAN ──────────────────────────────────────────────────────────────
    def _obsidian(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 12)
        v.setSpacing(6)

        v.addWidget(_sec("PROJECT CORE"))

        obs_hdr = QLabel("OBSIDIAN")
        obs_hdr.setStyleSheet(
            "color: #2A8070; font: bold 9px 'Courier New'; "
            "letter-spacing: 2px; background: transparent;"
        )
        v.addWidget(obs_hdr)

        tree = QTreeWidget()
        tree.setHeaderHidden(True)
        tree.setFixedHeight(130)
        tree.setStyleSheet("""
            QTreeWidget {
                background: rgba(0,229,204,5);
                color: #B0E8E8;
                border: 1px solid rgba(0,229,204,20);
                border-radius: 4px;
                font: 11px 'Courier New';
            }
            QTreeWidget::item { padding: 1px 0; }
            QTreeWidget::item:selected {
                background: rgba(0,229,204,25);
                color: #00E5CC;
            }
            QTreeWidget::branch { background: transparent; }
        """)

        vault = Path(OBSIDIAN_VAULT_PATH)
        if vault.exists():
            for item in sorted(vault.iterdir())[:10]:
                if item.name.startswith("."):
                    continue
                prefix = "▶ " if item.is_dir() else "  "
                node = QTreeWidgetItem([prefix + item.name])
                tree.addTopLevelItem(node)
                if item.is_dir():
                    for sub in sorted(item.iterdir())[:4]:
                        if not sub.name.startswith("."):
                            node.addChild(QTreeWidgetItem(["    " + sub.name]))
        else:
            tree.addTopLevelItem(
                QTreeWidgetItem([str(vault)])
            )
            tree.addTopLevelItem(QTreeWidgetItem(["(vault no encontrado)"])  )

        v.addWidget(tree)

        # FILES header
        files_hdr = QLabel("FILES")
        files_hdr.setStyleSheet(
            "color: #2A8070; font: bold 9px 'Courier New'; "
            "letter-spacing: 2px; background: transparent; margin-top: 4px;"
        )
        v.addWidget(files_hdr)

        if vault.exists():
            md_files = sorted(vault.rglob("*.md"))[:5]
            for f in md_files:
                lbl = QLabel("  " + f.name)
                lbl.setStyleSheet(_T)
                v.addWidget(lbl)
        else:
            v.addWidget(QLabel("  Sin archivos"))

        return w

    # ── SPOTIFY ───────────────────────────────────────────────────────────────
    def _spotify(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 8)
        v.setSpacing(8)

        v.addWidget(_sec("SPOTIFY"))

        row = QHBoxLayout()

        art = QLabel("♫")
        art.setFixedSize(60, 60)
        art.setAlignment(Qt.AlignmentFlag.AlignCenter)
        art.setStyleSheet("""
            QLabel {
                background: rgba(0,229,204,12);
                color: #507070;
                border: 1px solid rgba(0,229,204,35);
                border-radius: 6px;
                font-size: 22px;
            }
        """)

        info = QVBoxLayout()
        self._track = QLabel("Sin reproducir")
        self._track.setStyleSheet("color: #B0E8E8; font: 11px 'Segoe UI'; background: transparent;")
        self._artist = QLabel("—")
        self._artist.setStyleSheet("color: #507070; font: 10px 'Segoe UI'; background: transparent;")
        info.addWidget(self._track)
        info.addWidget(self._artist)
        info.addStretch()

        row.addWidget(art)
        row.addLayout(info)
        v.addLayout(row)

        ctrl = QHBoxLayout()
        for sym in ("⏮", "⏸", "⏭"):
            btn = QPushButton(sym)
            btn.setFixedSize(34, 28)
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(0,229,204,12);
                    color: #00E5CC;
                    border: 1px solid rgba(0,229,204,35);
                    border-radius: 5px;
                    font-size: 14px;
                }
                QPushButton:hover { background: rgba(0,229,204,30); }
                QPushButton:pressed { background: rgba(0,229,204,50); }
            """)
            ctrl.addWidget(btn)
        ctrl.addStretch()
        v.addLayout(ctrl)

        return w
