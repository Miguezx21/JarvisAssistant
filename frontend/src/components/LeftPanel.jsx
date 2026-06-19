import { useState, useEffect } from "react";

export default function LeftPanel() {
  const [time, setTime] = useState(getQuitoTime());

  useEffect(() => {
    const id = setInterval(() => setTime(getQuitoTime()), 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="flex flex-col flex-[27] h-full px-4 py-4 overflow-y-auto space-y-4">

      {/* ── SESSION ── */}
      <Section title="SESSION">
        {/* Big clock — only HH:MM */}
        <div className="font-hud text-jarvis leading-none tracking-widest mt-1"
          style={{
            fontSize: "clamp(52px, 5.5vw, 72px)",
            textShadow: "0 0 20px #00E5CC, 0 0 40px #00E5CC55",
          }}>
          {time.hhmm}
        </div>
        <div className="font-hud text-[9px] text-jarvis-dim tracking-[3px] mt-1.5 uppercase">
          {time.date}
        </div>

        {/* MEM bar */}
        <div className="mt-3 space-y-2">
          <ResourceBar label="CPU" raw={null} color="#00E5CC" />
          <ResourceBar label="MEM" raw={null} color="#1E90FF" />
        </div>
      </Section>

      {/* ── PROJECT CORE ── */}
      <Section title="PROJECT CORE" className="flex-1">
        {/* OBSIDIAN + FILES side by side */}
        <div className="flex gap-3 mb-3">
          <div className="flex-1 min-w-0">
            <div className="hud-sublabel mb-1.5">OBSIDIAN</div>
            <TreeFolder icon="📂" name="Obsidian"
              children={["📄 Ideas.md", "📄 Proyectos.md", "📄 Notas.md", "📄 .gitignore", "⚙️ Index.py"]} />
          </div>
          <div className="w-px bg-jarvis/15 shrink-0" />
          <div className="flex-1 min-w-0">
            <div className="hud-sublabel mb-1.5">FILES</div>
            <TreeFolder icon="📁" name="IAs"
              children={["📄 Mail.ll", "📄 Documents", "📄 Receiver"]} />
          </div>
        </div>

        <div className="hud-divider" />

        {/* SPOTIFY */}
        <div className="hud-sublabel mb-2">SPOTIFY</div>
        <div className="flex items-center gap-3">
          <div className="w-14 h-14 rounded bg-jarvis/10 border border-jarvis/20
            flex items-center justify-center text-2xl shrink-0"
            style={{ boxShadow: "0 0 12px #00E5CC18" }}>
            ♪
          </div>
          <div className="flex-1 min-w-0">
            <div className="font-hud text-[11px] text-white truncate">Track Art</div>
            <div className="font-hud text-[9px] text-jarvis-dim truncate mt-0.5">Sin reproducción</div>
          </div>
        </div>
        <div className="flex justify-center gap-8 mt-2.5">
          {["⏮", "⏯", "⏭"].map((icon, i) => (
            <button key={i}
              className="font-hud text-base text-jarvis-dim hover:text-jarvis transition-colors hover:drop-shadow-jarvis">
              {icon}
            </button>
          ))}
        </div>
      </Section>
    </div>
  );
}

/* ── Sub-components ── */

function Section({ title, children, className = "" }) {
  return (
    <div className={`hud-panel px-3 py-3 ${className}`}>
      <div className="flex items-center gap-3 mb-3">
        <span className="hud-header">{title}</span>
        <div className="flex-1 h-px bg-jarvis/20" />
      </div>
      {children}
    </div>
  );
}

function ResourceBar({ label, raw, color }) {
  const pct = typeof raw === "number" ? raw : 0;
  const display = typeof raw === "number" ? `${raw}%` : "--";
  return (
    <div>
      <div className="flex justify-between font-hud text-[10px] mb-1">
        <span className="text-jarvis-dim tracking-widest">{label}</span>
        <span style={{ color }}>{display}</span>
      </div>
      <div className="w-full rounded-full overflow-hidden" style={{ height: 6, background: "rgba(0,229,204,0.08)" }}>
        <div className="h-full rounded-full transition-all duration-700"
          style={{ width: `${pct}%`, background: color, boxShadow: `0 0 8px ${color}` }} />
      </div>
    </div>
  );
}

function TreeFolder({ icon, name, children }) {
  const [open, setOpen] = useState(true);
  return (
    <div>
      <button onClick={() => setOpen(o => !o)}
        className="flex items-center gap-1 font-hud text-[10px] text-white/80
          hover:text-jarvis transition-colors w-full text-left">
        <span className="text-jarvis-dim/60 text-[8px]">{open ? "▾" : "▸"}</span>
        <span className="text-[9px]">{icon}</span>
        <span className="truncate">{name}</span>
      </button>
      {open && children && (
        <div className="pl-3 space-y-0.5 mt-0.5">
          {children.map(c => (
            <div key={c} className="font-hud text-[9px] text-jarvis-dim
              hover:text-white transition-colors cursor-pointer truncate">
              {c}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function getQuitoTime() {
  const now = new Date();
  const quito = new Date(now.toLocaleString("en-US", { timeZone: "America/Guayaquil" }));
  const hhmm = quito.toLocaleTimeString("es-EC", {
    hour: "2-digit", minute: "2-digit", hour12: false,
  });
  const date = quito.toLocaleDateString("es-EC", {
    weekday: "long", year: "numeric", month: "long", day: "numeric",
  });
  return { hhmm, date: date.toUpperCase() };
}
