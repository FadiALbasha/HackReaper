import { Activity, AlertTriangle, Globe2, Server } from "lucide-react"

const iconByLabel = {
  "Total Attacks": Activity,
  "High Severity": AlertTriangle,
  "Unique IPs": Globe2,
  "Active Honeypots": Server,
}

const toneClasses = {
  cyan: {
    border: "border-cyan-400/30",
    bg: "bg-cyan-400/10",
    text: "text-cyan-300",
    glow: "shadow-cyan-950/40",
  },
  red: {
    border: "border-red-400/30",
    bg: "bg-red-400/10",
    text: "text-red-300",
    glow: "shadow-red-950/40",
  },
  emerald: {
    border: "border-emerald-400/30",
    bg: "bg-emerald-400/10",
    text: "text-emerald-300",
    glow: "shadow-emerald-950/40",
  },
  violet: {
    border: "border-violet-400/30",
    bg: "bg-violet-400/10",
    text: "text-violet-300",
    glow: "shadow-violet-950/40",
  },
}

function SummaryCards({ cards }) {
  return (
    <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cards.map((card) => {
        const Icon = iconByLabel[card.label] || Activity
        const tone = toneClasses[card.tone] || toneClasses.cyan

        return (
          <article
            key={card.label}
            className={`rounded-2xl border ${tone.border} bg-slate-900/70 p-5 shadow-xl ${tone.glow} backdrop-blur`}
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <p className="text-sm text-slate-400">{card.label}</p>
                <p className="mt-3 text-3xl font-bold tracking-tight text-slate-50">
                  {card.value}
                </p>
              </div>

              <div className={`rounded-xl ${tone.bg} p-3 ${tone.text}`}>
                <Icon size={22} />
              </div>
            </div>

            <div className="mt-5 flex items-center justify-between gap-3 text-sm">
              <span className={tone.text}>{card.change}</span>
              <span className="text-slate-500">{card.status}</span>
            </div>
          </article>
        )
      })}
    </section>
  )
}

export default SummaryCards
