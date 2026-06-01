import { RadioTower } from "lucide-react"
import DashboardPanel from "./DashboardPanel"

function ThreatMap({ locations }) {
  const maxAttacks = Math.max(...locations.map((item) => item.attacks))

  return (
    <DashboardPanel
      title="Global Threat Map"
      subtitle="GeoIP-based attack origin visualization"
      className="min-h-[360px]"
    >
      <div className="relative h-[280px] overflow-hidden rounded-2xl border border-slate-800 bg-slate-950">
        <div className="absolute inset-0 opacity-30 [background-image:linear-gradient(to_right,#334155_1px,transparent_1px),linear-gradient(to_bottom,#334155_1px,transparent_1px)] [background-size:32px_32px]" />

        <div className="absolute left-[11%] top-[27%] h-24 w-40 rounded-[45%] border border-cyan-400/20 bg-cyan-400/5 blur-[1px]" />
        <div className="absolute left-[37%] top-[24%] h-20 w-32 rounded-[45%] border border-cyan-400/20 bg-cyan-400/5 blur-[1px]" />
        <div className="absolute left-[55%] top-[28%] h-28 w-48 rounded-[45%] border border-cyan-400/20 bg-cyan-400/5 blur-[1px]" />
        <div className="absolute left-[63%] top-[50%] h-20 w-28 rounded-[45%] border border-cyan-400/20 bg-cyan-400/5 blur-[1px]" />
        <div className="absolute left-[31%] top-[62%] h-24 w-28 rounded-[45%] border border-cyan-400/20 bg-cyan-400/5 blur-[1px]" />

        <div className="absolute left-6 top-6 flex items-center gap-2 rounded-full border border-cyan-400/20 bg-slate-950/80 px-3 py-2 text-xs text-cyan-300">
          <RadioTower size={15} />
          Live GeoIP Feed
        </div>

        {locations.map((location) => {
          const intensity = location.attacks / maxAttacks
          const size = 12 + intensity * 22

          return (
            <div
              key={location.country}
              className="group absolute -translate-x-1/2 -translate-y-1/2"
              style={{ left: location.x, top: location.y }}
            >
              <span
                className="absolute animate-ping rounded-full bg-red-400/40"
                style={{
                  width: `${size + 16}px`,
                  height: `${size + 16}px`,
                  left: "-8px",
                  top: "-8px",
                }}
              />
              <span
                className="relative block rounded-full border border-red-200 bg-red-500 shadow-lg shadow-red-500/40"
                style={{ width: `${size}px`, height: `${size}px` }}
              />

              <div className="pointer-events-none absolute left-1/2 top-7 z-20 hidden w-40 -translate-x-1/2 rounded-xl border border-slate-700 bg-slate-950/95 p-3 text-xs shadow-2xl group-hover:block">
                <p className="font-semibold text-slate-100">{location.country}</p>
                <p className="mt-1 text-red-300">{location.attacks} attacks</p>
              </div>
            </div>
          )
        })}

        <div className="absolute bottom-5 left-5 right-5 grid gap-2 sm:grid-cols-5">
          {locations.map((location) => (
            <div
              key={location.country}
              className="rounded-xl border border-slate-800 bg-slate-950/75 px-3 py-2"
            >
              <p className="truncate text-xs text-slate-400">{location.country}</p>
              <p className="mt-1 font-mono text-sm font-semibold text-red-300">
                {location.attacks}
              </p>
            </div>
          ))}
        </div>
      </div>
    </DashboardPanel>
  )
}

export default ThreatMap
