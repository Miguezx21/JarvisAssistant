"""
config.py — Carga y valida todas las variables de entorno de Jarvis.
Importar este módulo al inicio de cualquier otro archivo del proyecto.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Busca el .env en la raíz del proyecto (misma carpeta que este archivo)
_BASE_DIR = Path(__file__).resolve().parent
load_dotenv(_BASE_DIR / ".env")


def _require(key: str) -> str:
    """Devuelve el valor de una variable de entorno obligatoria o lanza un error claro."""
    value = os.getenv(key)
    if not value:
        raise EnvironmentError(
            f"[Jarvis Config] Falta la variable de entorno '{key}'.\n"
            f"  → Copia .env.example a .env y rellena el valor."
        )
    return value


# ── Gemini ──────────────────────────────────────────────────────────────────
GEMINI_API_KEY: str = _require("GEMINI_API_KEY")
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# ── Google Calendar ──────────────────────────────────────────────────────────
GOOGLE_CREDENTIALS_FILE: Path = _BASE_DIR / os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
GOOGLE_TOKEN_FILE: Path = _BASE_DIR / os.getenv("GOOGLE_TOKEN_FILE", "token.json")

# ── Spotify ──────────────────────────────────────────────────────────────────
SPOTIFY_CLIENT_ID: str = os.getenv("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET: str = os.getenv("SPOTIFY_CLIENT_SECRET", "")
SPOTIFY_REDIRECT_URI: str = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8888/callback")

# ── Obsidian ─────────────────────────────────────────────────────────────────
OBSIDIAN_VAULT_PATH: Path = Path(
    os.getenv("OBSIDIAN_VAULT_PATH", r"C:\Users\migue\IA's\JarvisVault")
)

# ── General ──────────────────────────────────────────────────────────────────
JARVIS_LANGUAGE: str = os.getenv("JARVIS_LANGUAGE", "es")
JARVIS_TTS_VOICE: str = os.getenv("JARVIS_TTS_VOICE", "es-MX-JorgeNeural")


if __name__ == "__main__":
    # Ejecuta este archivo directamente para verificar que la config carga bien
    print("[OK] Gemini API Key:", GEMINI_API_KEY[:8] + "..." if GEMINI_API_KEY else "FALTA")
    print("[OK] Modelo Gemini:", GEMINI_MODEL)
    print("[OK] Obsidian Vault:", OBSIDIAN_VAULT_PATH)
    print("[OK] Spotify Client ID:", SPOTIFY_CLIENT_ID[:8] + "..." if SPOTIFY_CLIENT_ID else "no configurado")
    print("[OK] Voz TTS:", JARVIS_TTS_VOICE)
    print("\nConfig cargada correctamente.")
