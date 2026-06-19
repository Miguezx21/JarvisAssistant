/**
 * useJarvisSocket.js — Hook personalizado para la conexión WebSocket con server.py
 *
 * React Concept — Custom Hook:
 *   Un hook es simplemente una función que empieza con "use" y puede usar
 *   otros hooks (useState, useEffect). Encapsula lógica reutilizable.
 *   Este hook devuelve { status, messages, send } para que cualquier
 *   componente pueda hablar con el backend Python sin saber de WebSockets.
 *
 * Uso:
 *   const { status, messages, send } = useJarvisSocket();
 */
import { useState, useEffect, useRef, useCallback } from "react";

const WS_URL = "ws://localhost:8765/ws";
const RECONNECT_DELAY_MS = 3000;

export function useJarvisSocket() {
  // "connecting" | "online" | "offline"
  const [status, setStatus]   = useState("connecting");
  const [messages, setMessages] = useState([]);

  // useRef guarda el WebSocket entre renders sin causar re-renders
  const wsRef         = useRef(null);
  const reconnectRef  = useRef(null);
  const mountedRef    = useRef(true);

  const connect = useCallback(() => {
    if (!mountedRef.current) return;
    setStatus("connecting");

    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      if (!mountedRef.current) return;
      setStatus("online");
      clearTimeout(reconnectRef.current);
    };

    ws.onmessage = (evt) => {
      if (!mountedRef.current) return;
      try {
        const data = JSON.parse(evt.data);
        // El server manda { role: "jarvis", text: "..." }
        setMessages(prev => [...prev, data]);
      } catch {
        setMessages(prev => [...prev, { role: "jarvis", text: evt.data }]);
      }
    };

    ws.onerror = () => {
      ws.close();
    };

    ws.onclose = () => {
      if (!mountedRef.current) return;
      setStatus("offline");
      // Reintentar conexión automáticamente cada 3 segundos
      reconnectRef.current = setTimeout(connect, RECONNECT_DELAY_MS);
    };
  }, []);

  useEffect(() => {
    mountedRef.current = true;
    connect();

    // Cleanup: cuando el componente se desmonta, cerrar el socket
    return () => {
      mountedRef.current = false;
      clearTimeout(reconnectRef.current);
      wsRef.current?.close();
    };
  }, [connect]);

  /** Enviar un mensaje de texto al backend Python */
  const send = useCallback((text) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ role: "user", text }));
      return true;
    }
    return false;
  }, []);

  return { status, messages, send };
}
