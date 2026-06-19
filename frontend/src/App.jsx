import "./App.css";
import { getCurrentWindow } from "@tauri-apps/api/window";
import LeftPanel from "./components/LeftPanel";
import CenterPanel from "./components/CenterPanel";
import RightPanel from "./components/RightPanel";

const appWindow = getCurrentWindow();

export default function App() {
  return (
    <div className="flex flex-col w-full h-full relative overflow-hidden"
      style={{ background: "#050A0F" }}>

      {/* Atmospheric radial glow in center */}
      <div className="absolute inset-0 pointer-events-none z-0"
        style={{ background: "radial-gradient(ellipse 60% 60% at 50% 48%, rgba(0,60,80,0.35) 0%, transparent 70%)" }} />

      {/* SVG: corner accents + divider lines + diagonals */}
      <HudFrame />

      {/* ── Title bar ── */}
      <div
        className="flex items-center justify-between px-5 py-1.5 shrink-0 z-10 cursor-grab active:cursor-grabbing"
        style={{ borderBottom: "1px solid rgba(0,229,204,0.12)" }}
        onMouseDown={(e) => { if (e.target.closest("button")) return; appWindow.startDragging(); }}
      >
        <span className="font-hud text-[9px] tracking-[4px] text-jarvis-dim uppercase select-none">
          JARVIS · PERSONAL AI · v3.0 · Quito, Ecuador
        </span>
        <div className="flex gap-1.5" onMouseDown={e => e.stopPropagation()}>
          <button onClick={() => appWindow.minimize()}
            className="w-6 h-5 rounded bg-jarvis/10 text-jarvis text-xs hover:bg-jarvis/25 transition-colors">─</button>
          <button onClick={() => appWindow.close()}
            className="w-6 h-5 rounded bg-red-900/40 text-red-400 text-xs hover:bg-red-700/60 transition-colors">✕</button>
        </div>
      </div>

      {/* ── Three panels ── */}
      <div className="flex flex-1 overflow-hidden z-10 min-h-0">
        <LeftPanel />
        <CenterPanel />
        <RightPanel />
      </div>

      {/* ── Bottom taskbar ── */}
      <Taskbar />
    </div>
  );
}

function Taskbar() {
  const icons = ["⊞", "◉", "◈", "⊛", "◎", "⊕", "⏻"];
  return (
    <div className="shrink-0 flex items-center justify-center gap-6 py-1.5 z-10"
      style={{ borderTop: "1px solid rgba(0,229,204,0.12)", background: "rgba(0,0,0,0.5)" }}>
      {icons.map((icon, i) => (
        <button key={i}
          className="font-hud text-[14px] text-jarvis-dim hover:text-jarvis transition-colors
            hover:drop-shadow-jarvis">
          {icon}
        </button>
      ))}
    </div>
  );
}

function HudFrame() {
  return (
    <svg className="absolute inset-0 w-full h-full pointer-events-none z-0"
      xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">

      {/* Outer border */}
      <rect x="1" y="1" width="calc(100% - 2px)" height="calc(100% - 2px)"
        fill="none" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.18" />

      {/* Corner brackets */}
      <polyline points="0,40 0,0 40,0"           fill="none" stroke="#00E5CC" strokeWidth="2" strokeOpacity="0.9"/>
      <polyline points="calc(100%-40),0 100%,0 100%,40" fill="none" stroke="#00E5CC" strokeWidth="2" strokeOpacity="0.9"/>
      <polyline points="0,calc(100%-40) 0,100% 40,100%"  fill="none" stroke="#00E5CC" strokeWidth="2" strokeOpacity="0.9"/>
      <polyline points="calc(100%-40),100% 100%,100% 100%,calc(100%-40)" fill="none" stroke="#00E5CC" strokeWidth="2" strokeOpacity="0.9"/>

      {/* Vertical dividers */}
      <line x1="27%" y1="30" x2="27%" y2="100%" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.18" />
      <line x1="73%" y1="30" x2="73%" y2="100%" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.18" />

      {/* Diagonal connector lines — orb to corners */}
      <line x1="27%" y1="28%"  x2="50%" y2="42%" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.22" />
      <line x1="27%" y1="72%"  x2="50%" y2="58%" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.22" />
      <line x1="73%" y1="28%"  x2="50%" y2="42%" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.22" />
      <line x1="73%" y1="72%"  x2="50%" y2="58%" stroke="#00E5CC" strokeWidth="1" strokeOpacity="0.22" />

      {/* Horizontal accent on title bar bottom */}
      <line x1="0" y1="28" x2="100%" y2="28" stroke="#00E5CC" strokeWidth="0.5" strokeOpacity="0.1" />
    </svg>
  );
}
