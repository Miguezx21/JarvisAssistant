import { useState, useEffect } from "react";

export default function RightPanel() {
  return (
    <div className="flex flex-col flex-[27] h-full px-4 py-4 overflow-y-auto space-y-4">
      <WeatherNewsSection />
      <GoogleHubSection />
    </div>
  );
}

/* ── WEATHER & NEWS ── */
function WeatherNewsSection() {
  const [weather, setWeather] = useState(null);
  const [news, setNews] = useState([]);

  useEffect(() => {
    doFetchWeather(setWeather);
    doFetchNews(setNews);
    const id = setInterval(() => doFetchWeather(setWeather), 10 * 60 * 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <Section title="WEATHER & NEWS">
      {/* Weather */}
      <div className="flex items-center gap-3 mb-3">
        <span style={{ fontSize: 36 }}>{weather ? weatherIcon(weather.desc) : "🌐"}</span>
        <div>
          <div className="font-hud text-white leading-none"
            style={{ fontSize: "clamp(22px, 2.2vw, 28px)", textShadow: "0 0 15px #00E5CC66" }}>
            {weather ? `${weather.temp}°C` : "--°"}
            <span className="font-hud text-jarvis-dim ml-2" style={{ fontSize: 12 }}>
              Quito, EC
            </span>
          </div>
          <div className="font-hud text-[10px] text-jarvis-text mt-0.5">
            {weather?.desc ?? "Cargando..."}
          </div>
          {weather && (
            <div className="flex gap-3 font-hud text-[9px] text-jarvis-dim mt-0.5">
              <span>💧 {weather.humidity}%</span>
              <span>💨 {weather.wind} km/h</span>
            </div>
          )}
        </div>
      </div>

      <div className="hud-divider" />

      {/* News */}
      {news.length === 0 ? (
        <p className="font-hud text-[9px] text-jarvis-dim animate-pulse">Cargando noticias...</p>
      ) : (
        <div className="space-y-2">
          {news.map((item, i) => (
            <a key={i} href={item.link} target="_blank" rel="noopener noreferrer"
              className="block font-hud text-[9px] leading-relaxed
                text-jarvis-dim hover:text-white transition-colors
                border-l-2 border-jarvis/25 hover:border-jarvis pl-2">
              {item.title}
            </a>
          ))}
        </div>
      )}
    </Section>
  );
}

/* ── GOOGLE HUB ── */
function GoogleHubSection() {
  return (
    <Section title="GOOGLE HUB" className="flex-1">
      <div className="hud-sublabel mb-2">CALENDAR</div>
      {/* Two months side by side */}
      <div className="flex gap-3 mb-3">
        <MonthGrid offset={0} />
        <div className="w-px bg-jarvis/15 shrink-0" />
        <MonthGrid offset={1} />
      </div>

      <div className="hud-divider" />

      <div className="hud-sublabel mb-2">UPCOMING TASKS</div>
      <div className="space-y-1.5">
        {[
          { label: "Google Calendar próximamente", star: true },
        ].map((t, i) => (
          <div key={i} className="flex items-start gap-2 font-hud text-[9px] text-jarvis-dim">
            <span className="text-jarvis mt-0.5 shrink-0">{t.star ? "✦" : "▸"}</span>
            <span className="hover:text-white transition-colors cursor-default">{t.label}</span>
          </div>
        ))}
      </div>
    </Section>
  );
}

function MonthGrid({ offset }) {
  const base = new Date(new Date().toLocaleString("en-US", { timeZone: "America/Guayaquil" }));
  const today = base.getDate();
  const isCurrentMonth = offset === 0;

  const d = new Date(base.getFullYear(), base.getMonth() + offset, 1);
  const year = d.getFullYear();
  const month = d.getMonth();
  const firstDow = d.getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const monthShort = d.toLocaleDateString("en-US", { month: "short" }).toUpperCase();

  const cells = Array(firstDow).fill(null);
  for (let n = 1; n <= daysInMonth; n++) cells.push(n);

  return (
    <div className="flex-1 min-w-0">
      <div className="font-hud text-[9px] text-jarvis-dim text-center mb-1 tracking-widest">
        {monthShort} {year}
      </div>
      <div className="grid grid-cols-7 gap-0">
        {["S","M","T","W","T","F","S"].map((h, i) => (
          <div key={i} className="text-center font-hud text-[7px] text-jarvis-dim/70 pb-0.5">{h}</div>
        ))}
        {cells.map((day, i) => (
          <div key={i} className={`text-center font-hud text-[7px] py-0.5 rounded-sm
            ${day && isCurrentMonth && day === today
              ? "bg-jarvis/20 text-jarvis border border-jarvis/40"
              : day ? "text-jarvis-dim hover:text-white" : ""}
          `}>
            {day ?? ""}
          </div>
        ))}
      </div>
    </div>
  );
}

/* ── Shared ── */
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

/* ── Data ── */
function doFetchWeather(set) {
  fetch("https://wttr.in/Quito?format=j1")
    .then(r => r.json())
    .then(data => {
      const c = data.current_condition[0];
      set({ temp: c.temp_C, feels: c.FeelsLikeC, desc: c.weatherDesc[0].value,
            humidity: c.humidity, wind: c.windspeedKmph });
    }).catch(() => {});
}

const BBC = "https://api.allorigins.win/raw?url=" +
  encodeURIComponent("https://feeds.bbcmundo.com/bbcmundo/portada");

function doFetchNews(set) {
  fetch(BBC).then(r => r.text()).then(xml => {
    const doc = new DOMParser().parseFromString(xml, "text/xml");
    set([...doc.querySelectorAll("item")].slice(0, 5).map(n => ({
      title: n.querySelector("title")?.textContent ?? "",
      link:  n.querySelector("link")?.textContent  ?? "#",
    })));
  }).catch(() => {});
}

function weatherIcon(desc = "") {
  const d = desc.toLowerCase();
  if (d.includes("rain"))  return "🌧";
  if (d.includes("cloud")) return "☁️";
  if (d.includes("sun") || d.includes("clear")) return "☀️";
  if (d.includes("storm")) return "⛈";
  if (d.includes("fog"))   return "🌫";
  if (d.includes("snow"))  return "❄️";
  return "🌤";
}
