"""
main.py — Jarvis launcher.

Nueva arquitectura: Python backend + Tauri/React frontend.

Para iniciar Jarvis completo abrir DOS terminales:

  Terminal 1 (backend Python):
      python server.py

  Terminal 2 (frontend Tauri):
      cd frontend
      npm run tauri dev

El frontend se conecta automáticamente al backend en ws://localhost:8765
"""
import sys


def main():
    print("""
╔══════════════════════════════════════════════════════╗
║           J.A.R.V.I.S.  —  v3.0  (Tauri + React)   ║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║  Arquitectura actualizada. Para iniciar:             ║
║                                                      ║
║  Terminal 1 — Backend Python:                        ║
║    python server.py                                  ║
║                                                      ║
║  Terminal 2 — Frontend Tauri:                        ║
║    cd frontend                                       ║
║    npm run tauri dev                                 ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
""")
    sys.exit(0)


if __name__ == "__main__":
    main()
