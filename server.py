"""
server.py — Backend WebSocket de Jarvis (reemplaza la UI PyQt6).

Expone ws://localhost:8765/ws
El frontend React envía: {"role": "user", "text": "..."}
El servidor responde:   {"role": "jarvis", "text": "..."}

Iniciar con:
    python server.py
"""
import asyncio
import json
import logging
import signal
import sys

import psutil
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from core.brain import Brain

logging.basicConfig(level=logging.INFO, format="[Jarvis] %(message)s")
log = logging.getLogger("jarvis")

app = FastAPI(title="Jarvis API")

# Permite que el dev server de Vite (localhost:1420) se conecte
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Brain (lazy: se inicializa la primera vez que se usa) ─────────────────────
_brain: Brain | None = None

def get_brain() -> Brain:
    global _brain
    if _brain is None:
        log.info("Iniciando cerebro Gemini...")
        _brain = Brain()
        log.info("Cerebro listo.")
    return _brain


# ── Endpoint de salud (HTTP GET /) ────────────────────────────────────────────
@app.get("/")
async def health():
    return {"status": "online", "system": "J.A.R.V.I.S."}


# ── Endpoint de stats del sistema (CPU / RAM) ─────────────────────────────────
@app.get("/stats")
async def stats():
    return {
        "cpu": round(psutil.cpu_percent(interval=0.1), 1),
        "ram": round(psutil.virtual_memory().percent, 1),
    }


# ── WebSocket principal ───────────────────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    log.info("Cliente conectado.")

    # Saludo inicial
    await ws.send_text(json.dumps({
        "role": "jarvis",
        "text": "Sistemas en línea. Bienvenido, Señor. ¿En qué puedo asistirle?",
    }))

    try:
        while True:
            raw = await ws.receive_text()
            try:
                data = json.loads(raw)
                user_text = data.get("text", "").strip()
            except json.JSONDecodeError:
                user_text = raw.strip()

            if not user_text:
                continue

            log.info("Usuario: %s", user_text)

            # Ejecutar Brain en un hilo para no bloquear el event loop de asyncio
            loop = asyncio.get_event_loop()
            try:
                response = await loop.run_in_executor(
                    None, lambda: get_brain().ask(user_text)
                )
            except Exception as exc:
                response = f"[Error Gemini] {exc}"

            log.info("Jarvis: %s", response[:80])
            await ws.send_text(json.dumps({"role": "jarvis", "text": response}))

    except WebSocketDisconnect:
        log.info("Cliente desconectado.")


# ── Punto de entrada ──────────────────────────────────────────────────────────
def main():
    log.info("Iniciando servidor en ws://localhost:8765")
    log.info("Ctrl+C para detener.")

    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=8765,
        log_level="warning",   # uvicorn callado; solo mostramos logs de Jarvis
        loop="asyncio",
    )
    server = uvicorn.Server(config)

    # Manejo limpio de Ctrl+C en Windows
    def _shutdown(*_):
        log.info("Apagando servidor...")
        server.should_exit = True

    signal.signal(signal.SIGINT, _shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _shutdown)

    server.run()


if __name__ == "__main__":
    main()
