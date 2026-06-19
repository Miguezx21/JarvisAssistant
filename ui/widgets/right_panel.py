"""
ui/widgets/right_panel.py — Panel derecho del HUD.
Secciones: WEATHER & NEWS (Quito, Ecuador) + GOOGLE HUB (Calendar + Tasks).
"""
import calendar
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from urllib.request import urlopen

try:
    import zoneinfo
    _TZ = zoneinfo.ZoneInfo("America/Guayaquil")
except Exception:
    _TZ = timezone(timedelta(hours=-5))

from PyQt6.QtCore import Qt, QObject, QThread, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel,
    QScrollArea, QVBoxLayout, QWidget,
)

_S = "color: #507070; font: bold 10px 'Courier New'; letter-spacing: 3px; background: transparent;"
_T = "color: #8ABABA; font: 10px 'Segoe UI'; background: transparent;"

_WMO = {
    0: "☀️", 1: "🌤", 2: "⛅", 3: "☁️", 45: "🌫", 48: "🌫",
    51: "🌦", 53: "🌦", 55: "🌧", 61: "🌧", 63: "🌧", 65: "🌧",
    71: "❄️", 80: "🌦", 81: "🌧", 82: "⛈", 95: "⛈",
}


def _hline() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setStyleSheet("background: rgba(0,229,204,30); max-height: 1px; border: none;")
    return f


def _sec(title: str) -> QLabel:
    lbl = QLabel(title)
    lbl.setStyleSheet(_S)
    return lbl


class _WeatherFetcher(QObject):
    done = pyqtSignal(str, str, list)

    def run(self):
        icon, temp, news = "🌡", "--°C", []
        try:
            with urlopen("https://wttr.in/Quito?format=j1", timeout=8) as r:
                data = json.loads(r.read())
            cur = data["current_condition"][0]
            temp = f"{cur['temp_C']}°C"
            icon = _WMO.get(int(cur["weatherCode"]), "🌡")
        except Exception:
            pass
        try:
            with urlopen("https://feeds.bbci.co.uk/mundo/rss.xml", timeout=8) as r:
                tree = ET.parse(r)
            news = [
                i.findtext("title", "")
                for i in tree.findall(".//item")[:6]
            ]
        except Exception:
            news = ["Noticias no disponibles"]
        self.done.emit(icon, temp, news)


class RightPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("QWidget { background: transparent; }")
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 14, 16, 14)
        v.setSpacing(0)

        v.addWidget(self._weather())
        v.addWidget(_hline())
        v.addSpacing(10)
        v.addWidget(self._hub())
        v.addStretch()

    # ── WEATHER & NEWS ────────────────────────────────────────────────────────
    def _weather(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 12)
        v.setSpacing(6)

        v.addWidget(_sec("WEATHER & NEWS"))

        self._weather_lbl = QLabel("🌡  --, Quito")
        self._weather_lbl.setStyleSheet(
            "color: #00E5CC; font: bold 17px 'Segoe UI'; background: transparent;"
        )
        self._loc_lbl = QLabel("Quito · Ecuador · UTC-5")
        self._loc_lbl.setStyleSheet(
            "color: #3A6070; font: 9px 'Courier New'; background: transparent;"
        )
        v.addWidget(self._weather_lbl)
        v.addWidget(self._loc_lbl)

        # News scroll
        self._news_box = QWidget()
        self._news_box.setStyleSheet("background: transparent;")
        self._news_lay = QVBoxLayout(self._news_box)
        self._news_lay.setContentsMargins(0, 4, 0, 0)
        self._news_lay.setSpacing(4)

        scroll = QScrollArea()
        scroll.setWidget(self._news_box)
        scroll.setWidgetResizable(True)
        scroll.setFixedHeight(130)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.verticalScrollBar().setStyleSheet("""
            QScrollBar:vertical { background: transparent; width: 3px; }
            QScrollBar::handle:vertical { background: rgba(0,229,204,60); border-radius: 1px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)
        v.addWidget(scroll)

        self._fetch_weather()
        t = QTimer(w)
        t.timeout.connect(self._fetch_weather)
        t.start(600_000)
        return w

    def _fetch_weather(self):
        self._wt = QThread(self)
        self._wf = _WeatherFetcher()
        self._wf.moveToThread(self._wt)
        self._wt.started.connect(self._wf.run)
        self._wf.done.connect(self._on_weather)
        self._wf.done.connect(self._wt.quit)
        self._wt.start()

    def _on_weather(self, icon: str, temp: str, news: list):
        self._weather_lbl.setText(f"{icon}  {temp}, Quito")
        for i in reversed(range(self._news_lay.count())):
            item = self._news_lay.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()
        for h in news:
            lbl = QLabel(f"▸  {h}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet(_T)
            self._news_lay.addWidget(lbl)
        self._news_lay.addStretch()

    # ── GOOGLE HUB ────────────────────────────────────────────────────────────
    def _hub(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)
        v.addWidget(_sec("GOOGLE HUB"))
        v.addWidget(self._calendar())
        v.addWidget(self._tasks())
        return w

    def _calendar(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 10)
        v.setSpacing(4)

        cal_hdr = QLabel("CALENDAR")
        cal_hdr.setStyleSheet(
            "color: #2A8070; font: bold 9px 'Courier New'; "
            "letter-spacing: 2px; background: transparent;"
        )
        v.addWidget(cal_hdr)

        now = datetime.now(_TZ)
        month_lbl = QLabel(now.strftime("%B %Y").upper())
        month_lbl.setStyleSheet(
            "color: #507070; font: 10px 'Courier New'; background: transparent;"
        )
        v.addWidget(month_lbl)

        grid = QGridLayout()
        grid.setSpacing(2)
        grid.setContentsMargins(0, 0, 0, 0)

        for col, day in enumerate(["S", "M", "T", "W", "T", "F", "S"]):
            lbl = QLabel(day)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(
                "color: #507070; font: bold 9px 'Courier New'; background: transparent;"
            )
            lbl.setFixedSize(22, 16)
            grid.addWidget(lbl, 0, col)

        today = now.day
        for row, week in enumerate(calendar.monthcalendar(now.year, now.month)):
            for col, day in enumerate(week):
                if day == 0:
                    grid.addWidget(QLabel(""), row + 1, col)
                    continue
                lbl = QLabel(str(day))
                lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl.setFixedSize(22, 18)
                if day == today:
                    lbl.setStyleSheet(
                        "color: #050A0F; background: #00E5CC; "
                        "border-radius: 4px; font: bold 9px 'Courier New';"
                    )
                else:
                    lbl.setStyleSheet(
                        "color: #B0E8E8; font: 9px 'Courier New'; background: transparent;"
                    )
                grid.addWidget(lbl, row + 1, col)

        v.addLayout(grid)
        return w

    def _tasks(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(5)

        tasks_hdr = QLabel("UPCOMING TASKS")
        tasks_hdr.setStyleSheet(
            "color: #2A8070; font: bold 9px 'Courier New'; "
            "letter-spacing: 2px; background: transparent;"
        )
        v.addWidget(tasks_hdr)

        pending = [
            "Activar voz Whisper  ·  Paso 4",
            "Conectar Google Calendar  ·  Paso 5",
            "Integrar Obsidian  ·  Paso 6",
            "Configurar Spotify  ·  Paso 7",
        ]
        for task in pending:
            row = QHBoxLayout()
            dot = QLabel("▸")
            dot.setFixedWidth(14)
            dot.setStyleSheet(
                "color: #00E5CC; font: 11px; background: transparent;"
            )
            lbl = QLabel(task)
            lbl.setStyleSheet(_T)
            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            v.addLayout(row)

        return w
