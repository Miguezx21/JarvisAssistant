import { motion } from "framer-motion";

const STATE_CONFIG = {
  idle:      { color: "#00E5CC", accent: "#FFD700", speed: 22, label: "ACTIVE" },
  thinking:  { color: "#00AAFF", accent: "#00AAFF", speed: 5,  label: "PROCESSING" },
  listening: { color: "#FFC300", accent: "#FFC300", speed: 3,  label: "LISTENING" },
};

function xy(cx, cy, r, deg) {
  const rad = (deg - 90) * Math.PI / 180;
  return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) };
}
function arc(cx, cy, r, a1, a2) {
  const s = xy(cx, cy, r, a1), e = xy(cx, cy, r, a2);
  return `M ${s.x} ${s.y} A ${r} ${r} 0 ${a2 - a1 > 180 ? 1 : 0} 1 ${e.x} ${e.y}`;
}

export default function Orb({ state = "idle", onClick }) {
  const cfg = STATE_CONFIG[state] ?? STATE_CONFIG.idle;
  const S = 300, cx = 150, cy = 150;

  return (
    <motion.div onClick={onClick}
      className="relative cursor-pointer select-none"
      style={{ width: S, height: S }}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.97 }}>

      {/* Ambient glow */}
      <div className="absolute inset-0 rounded-full pointer-events-none"
        style={{ filter: `blur(40px)`, background: `${cfg.color}14`, transform: "scale(1.3)" }} />

      {/* Ring 1 — outermost tick ring, slow CW */}
      <motion.svg className="absolute inset-0 w-full h-full" viewBox={`0 0 ${S} ${S}`}
        animate={{ rotate: 360 }} transition={{ duration: 45, repeat: Infinity, ease: "linear" }}>
        <circle cx={cx} cy={cy} r="143" fill="none" stroke={cfg.color} strokeWidth="0.5" strokeOpacity="0.15" />
        {Array.from({ length: 90 }).map((_, i) => {
          const a = i * 4, isMaj = i % 5 === 0;
          const r1 = 143, r2 = isMaj ? 133 : 138;
          const p1 = xy(cx, cy, r1, a), p2 = xy(cx, cy, r2, a);
          return <line key={i} x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y}
            stroke={cfg.color} strokeWidth={isMaj ? 1.5 : 0.5}
            strokeOpacity={isMaj ? 0.6 : 0.2} />;
        })}
      </motion.svg>

      {/* Ring 2 — CCW, arc segments */}
      <motion.svg className="absolute inset-0 w-full h-full" viewBox={`0 0 ${S} ${S}`}
        animate={{ rotate: -360 }} transition={{ duration: 20, repeat: Infinity, ease: "linear" }}>
        <circle cx={cx} cy={cy} r="122" fill="none" stroke={cfg.color}
          strokeWidth="0.5" strokeOpacity="0.25" strokeDasharray="5 9" />
        {/* Gold accent arc */}
        <path d={arc(cx, cy, 122, 20, 110)} fill="none"
          stroke={cfg.accent} strokeWidth="3" strokeOpacity="0.9"
          style={{ filter: `drop-shadow(0 0 5px ${cfg.accent})` }} />
        <path d={arc(cx, cy, 122, 200, 260)} fill="none"
          stroke={cfg.color} strokeWidth="1.5" strokeOpacity="0.5" />
      </motion.svg>

      {/* Ring 3 — CW medium */}
      <motion.svg className="absolute inset-0 w-full h-full" viewBox={`0 0 ${S} ${S}`}
        animate={{ rotate: 360 }} transition={{ duration: cfg.speed * 0.6, repeat: Infinity, ease: "linear" }}>
        <circle cx={cx} cy={cy} r="100" fill="none" stroke={cfg.color}
          strokeWidth="0.5" strokeOpacity="0.18" strokeDasharray="3 13" />
        <path d={arc(cx, cy, 100, 260, 340)} fill="none"
          stroke={cfg.color} strokeWidth="2.5" strokeOpacity="0.9"
          style={{ filter: `drop-shadow(0 0 4px ${cfg.color})` }} />
      </motion.svg>

      {/* Ring 4 — inner decorative CCW */}
      <motion.svg className="absolute inset-0 w-full h-full" viewBox={`0 0 ${S} ${S}`}
        animate={{ rotate: -360 }} transition={{ duration: cfg.speed * 0.4, repeat: Infinity, ease: "linear" }}>
        <circle cx={cx} cy={cy} r="80" fill="none" stroke={cfg.color}
          strokeWidth="1" strokeOpacity="0.12" strokeDasharray="2 10" />
        <path d={arc(cx, cy, 80, 30, 90)} fill="none"
          stroke={cfg.color} strokeWidth="2" strokeOpacity="0.7"
          style={{ filter: `drop-shadow(0 0 3px ${cfg.color})` }} />
      </motion.svg>

      {/* Core — pulse */}
      <motion.div className="absolute inset-0 flex items-center justify-center"
        animate={{ scale: [1, 1.03, 1] }}
        transition={{ duration: state === "listening" ? 0.8 : 3, repeat: Infinity, ease: "easeInOut" }}>

        {/* Glow halo */}
        <div className="absolute rounded-full blur-3xl"
          style={{ width: 170, height: 170, background: `${cfg.color}1A` }} />

        {/* Main core */}
        <div className="relative rounded-full border-2 flex flex-col items-center justify-center gap-1.5"
          style={{
            width: 150, height: 150,
            borderColor: cfg.color,
            background: `radial-gradient(circle at 40% 35%, ${cfg.color}22, #020810 70%)`,
            boxShadow: `0 0 30px ${cfg.color}55, 0 0 70px ${cfg.color}22, inset 0 0 25px ${cfg.color}0D`,
          }}>

          {/* Inner thin ring */}
          <svg className="absolute inset-0 w-full h-full" viewBox="0 0 150 150">
            <circle cx="75" cy="75" r="68" fill="none" stroke={cfg.color}
              strokeWidth="0.5" strokeOpacity="0.3" strokeDasharray="2 6" />
          </svg>

          <span className="font-hud tracking-[4px] font-bold relative z-10"
            style={{
              fontSize: 14,
              color: cfg.color,
              textShadow: `0 0 12px ${cfg.color}, 0 0 25px ${cfg.color}88`,
            }}>
            J.A.R.V.I.S.
          </span>
          <motion.span className="font-hud tracking-[5px] relative z-10"
            style={{ fontSize: 10, color: cfg.color }}
            animate={{ opacity: [0.4, 1, 0.4] }}
            transition={{ duration: 2.5, repeat: Infinity }}>
            {cfg.label}
          </motion.span>
        </div>
      </motion.div>
    </motion.div>
  );
}
