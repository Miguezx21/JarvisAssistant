/**
 * CenterPanel.jsx — Panel central: Orb + chat + respuesta de Jarvis.
 *
 * React Concepts:
 *  - useState: guarda valores que cambian y re-renderizan el componente
 *  - useRef: referencia a un elemento DOM sin causar re-render (scroll automático)
 *  - Custom hook: useJarvisSocket encapsula toda la lógica WebSocket
 *  - AnimatePresence: Framer Motion anima la entrada/salida de elementos
 */
import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import Orb from "./Orb";
import { useJarvisSocket } from "../hooks/useJarvisSocket";

const STATUS_COLOR = {
  online:     "text-jarvis",
  offline:    "text-red-400",
  connecting: "text-jarvis-gold",
};
const STATUS_LABEL = {
  online:     "SERVIDOR EN LÍNEA",
  offline:    "SERVIDOR OFFLINE — REINTENTANDO...",
  connecting: "CONECTANDO...",
};

export default function CenterPanel() {
  const { status, messages: wsMessages, send } = useJarvisSocket();

  // Estado del orb: "idle" | "thinking" | "listening"
  const [orbState, setOrbState] = useState("idle");

  // Historial completo de mensajes para mostrar en el chat
  const [chatLog, setChatLog] = useState([
    { role: "jarvis", text: "Sistema en línea. ¿En qué puedo ayudarle, Señor?" },
  ]);

  const [input, setInput] = useState("");
  const bottomRef = useRef(null);

  // Cuando llegan mensajes nuevos del WebSocket, añadirlos al chat
  useEffect(() => {
    if (wsMessages.length === 0) return;
    const last = wsMessages[wsMessages.length - 1];
    setChatLog(prev => [...prev, last]);
    setOrbState("idle");
  }, [wsMessages]);

  // Scroll automático al último mensaje
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatLog]);

  // Cambiar orb cuando el servidor cambia de estado
  useEffect(() => {
    if (status === "offline") setOrbState("idle");
  }, [status]);

  function handleSend() {
    const text = input.trim();
    if (!text || orbState === "thinking") return;

    // Mostrar el mensaje del usuario inmediatamente
    setChatLog(prev => [...prev, { role: "user", text }]);
    setInput("");

    if (status === "online" && send(text)) {
      setOrbState("thinking");
    } else {
      // Server no disponible — respuesta local
      setChatLog(prev => [
        ...prev,
        { role: "jarvis", text: "Servidor Python no disponible, Señor. Inicie server.py primero." },
      ]);
    }
  }

  function handleKey(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div className="flex flex-col flex-[46] h-full border-x border-jarvis/10 overflow-hidden">

      {/* ── Orb ── */}
      <div className="flex flex-col justify-center items-center py-5 shrink-0">
        <Orb state={orbState} onClick={() => console.log("voz — próximamente")} />
        <div className={`font-hud text-[9px] mt-2 tracking-[4px] ${STATUS_COLOR[status]}`}>
          <motion.span
            animate={{ opacity: status === "connecting" ? [1, 0.3, 1] : 1 }}
            transition={{ duration: 1, repeat: status === "connecting" ? Infinity : 0 }}
          >
            ● {STATUS_LABEL[status]}
          </motion.span>
        </div>
      </div>

      {/* ── Historial de mensajes ── */}
      <div className="flex-1 overflow-y-auto px-4 space-y-2 min-h-0 py-2">
        <AnimatePresence initial={false}>
          {chatLog.map((msg, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.25 }}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[80%] px-3 py-2 rounded text-sm font-hud leading-relaxed ${
                  msg.role === "user"
                    ? "bg-jarvis-blue/10 border border-jarvis-blue/30 text-jarvis-text"
                    : "bg-jarvis/5 border border-jarvis/20 text-jarvis"
                }`}
              >
                {msg.role === "jarvis" && (
                  <span className="text-jarvis-dim text-[9px] tracking-widest block mb-1">
                    JARVIS
                  </span>
                )}
                {msg.text}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {/* Indicador "pensando..." */}
        {orbState === "thinking" && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex justify-start"
          >
            <div className="bg-jarvis/5 border border-jarvis/20 rounded px-3 py-2">
              <span className="text-jarvis-dim text-[9px] tracking-widest block mb-1">JARVIS</span>
              <div className="flex gap-1">
                {[0, 0.2, 0.4].map(delay => (
                  <motion.div
                    key={delay}
                    className="w-1.5 h-1.5 rounded-full bg-jarvis"
                    animate={{ opacity: [0.3, 1, 0.3] }}
                    transition={{ duration: 0.8, repeat: Infinity, delay }}
                  />
                ))}
              </div>
            </div>
          </motion.div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* ── Input de texto ── */}
      <div className="shrink-0 p-4 border-t border-jarvis/10">
        <div className="flex gap-2 items-end">
          <textarea
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKey}
            placeholder="Escriba su consulta, Señor..."
            rows={1}
            className="
              flex-1 bg-jarvis-panel border border-jarvis/20 rounded px-3 py-2
              font-hud text-xs text-jarvis-text placeholder-jarvis-dim/50
              resize-none outline-none focus:border-jarvis/60
              transition-colors duration-200
            "
            style={{ maxHeight: "80px", overflowY: "auto" }}
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || orbState === "thinking"}
            className="
              px-4 py-2 rounded font-hud text-xs tracking-widest
              bg-jarvis/10 border border-jarvis/30 text-jarvis
              hover:bg-jarvis/20 hover:shadow-jarvis-sm
              disabled:opacity-30 disabled:cursor-not-allowed
              transition-all duration-200 shrink-0
            "
          >
            {orbState === "thinking" ? "···" : "ENVIAR"}
          </button>
        </div>
        <p className="text-jarvis-dim text-[9px] font-hud mt-1.5 tracking-wider">
          ENTER para enviar · SHIFT+ENTER nueva línea · CLICK ORB para voz (próx.)
        </p>
      </div>
    </div>
  );
}
