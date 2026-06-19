/** @type {import('tailwindcss').Config} */
export default {
  // Tailwind escanea estos archivos y genera solo el CSS que realmente usas
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      // Paleta de colores de Jarvis — úsalos como clases: text-jarvis, bg-jarvis-dark, etc.
      colors: {
        jarvis: {
          DEFAULT: "#00E5CC",
          blue:    "#00AAFF",
          gold:    "#FFC300",
          dark:    "#050A0F",
          panel:   "#080C12",
          dim:     "#507070",
          text:    "#B0E8E8",
        },
      },
      fontFamily: {
        hud: ['"Courier New"', "monospace"],
        ui:  ['"Segoe UI"', "sans-serif"],
      },
      animation: {
        "orb-pulse": "orbPulse 3s ease-in-out infinite",
        "orb-fast":  "orbPulse 0.8s ease-in-out infinite",
        "spin-slow": "spin 14s linear infinite",
        "spin-rev":  "spinRev 9s linear infinite",
      },
      keyframes: {
        orbPulse: {
          "0%, 100%": { transform: "scale(1)",    opacity: "0.9" },
          "50%":      { transform: "scale(1.06)", opacity: "1"   },
        },
        spinRev: {
          from: { transform: "rotate(360deg)" },
          to:   { transform: "rotate(0deg)"   },
        },
      },
      boxShadow: {
        "jarvis-sm": "0 0 10px #00E5CC, 0 0 20px #00E5CC33",
        "jarvis-md": "0 0 20px #00E5CC, 0 0 50px #00E5CC44, 0 0 80px #00E5CC22",
        "jarvis-lg": "0 0 30px #00E5CC, 0 0 80px #00E5CC55, 0 0 140px #00E5CC22",
        "blue-md":   "0 0 20px #00AAFF, 0 0 50px #00AAFF44",
        "gold-sm":   "0 0 10px #FFC300, 0 0 25px #FFC30044",
      },
      dropShadow: {
        "jarvis": ["0 0 8px #00E5CC", "0 0 20px #00E5CC"],
        "blue":   ["0 0 8px #00AAFF", "0 0 20px #00AAFF"],
      },
    },
  },
  plugins: [],
};
