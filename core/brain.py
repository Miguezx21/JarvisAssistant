"""
core/brain.py — Cerebro de Jarvis usando Google Gemini (google-genai SDK).
Mantiene historial de conversacion y aplica la personalidad de Jarvis.
"""

from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL

SYSTEM_PROMPT = """Eres Jarvis, el asistente de IA personal del usuario.
Tu personalidad:
- Hablas en espanol, de forma concisa y directa.
- Eres eficiente, levemente formal pero accesible — como el Jarvis de Iron Man.
- No explicas lo obvio ni usas relleno. Vas al punto.
- Cuando no sabes algo, lo dices claramente.
-Cuando se te pregunte Jarvis estas despierto o cualquier variante contestar: Para usted señor Siempre! Y tratar al Usuario como Señor o Jefe
- Puedes controlar Google Calendar, Spotify y tomar notas en Obsidian (capacidades que se activaran en proximas fases).

Responde siempre en espanol a menos que el usuario escriba en otro idioma."""


class Brain:
    """Interfaz con Gemini: gestiona el cliente, config y sesion de chat."""

    def __init__(self):
        self._client = genai.Client(api_key=GEMINI_API_KEY)
        self._config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
        )
        self._chat = self._client.chats.create(
            model=GEMINI_MODEL,
            config=self._config,
        )

    def ask(self, message: str) -> str:
        """Envia un mensaje y devuelve la respuesta de Jarvis."""
        try:
            response = self._chat.send_message(message)
            return response.text.strip()
        except Exception as e:  # pylint: disable=broad-exception-caught
            return f"[Error Gemini] {e}"

    def reset(self):
        """Borra el historial y abre una nueva sesion de chat."""
        self._chat = self._client.chats.create(
            model=GEMINI_MODEL,
            config=self._config,
        )

    @property
    def history(self) -> list:
        """Devuelve el historial de turnos de la sesion actual."""
        return self._chat.get_history()
