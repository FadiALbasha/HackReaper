import { ExternalLink, ShieldAlert } from "lucide-react"
import DashboardPanel from "./DashboardPanel"
import SeverityBadge from "./SeverityBadge"

function RecentIncidents({ incidents, onSelectIncident }) {
  return (
    <DashboardPanel
      title="Recent Security Incidents"
      subtitle="Latest classified events from honeypot sensors"
      className="flex h-full min-h-[360px] flex-col"
    >
      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto pr-2">
        {incidents.map((incident) => (
          <button
            key={incident.id}
            type="button"
            onClick={() => onSelectIncident?.(incident)}
            className="group w-full rounded-xl border border-slate-800 bg-slate-950/50 p-4 text-left transition hover:border-cyan-400/40 hover:bg-slate-900/80"
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex min-w-0 gap-3">
                <div className="mt-1 rounded-lg bg-red-400/10 p-2 text-red-300">
                  <ShieldAlert size={18} />
                </div>

                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-semibold text-slate-100">
                      {incident.type}
                    </h3>
                    <SeverityBadge severity={incident.severity} />
                  </div>

                  <p className="mt-2 text-sm text-slate-400">
                    Source{" "}
                    <span className="font-mono text-cyan-300">
                      {incident.sourceIp}
                    </span>{" "}
                    from {incident.country}
                  </p>

                  <p className="mt-1 text-sm text-slate-500">
                    Target:{" "}
                    <span className="font-mono text-slate-300">
                      {incident.target}
                    </span>{" "}
                    · Confidence {(incident.confidence * 100).toFixed(0)}%
                  </p>
                </div>
              </div>

              <div className="flex shrink-0 flex-col items-end gap-3">
                <span className="text-xs text-slate-500">{incident.time}</span>
                <span
                  className="rounded-lg border border-slate-700 p-2 text-slate-400 transition group-hover:border-cyan-400/40 group-hover:text-cyan-300"
                  aria-label={`View details for ${incident.id}`}
                >
                  <ExternalLink size={16} />
                </span>
              </div>
            </div>
          </button>
        ))}

        {incidents.length === 0 && (
          <div className="flex h-full min-h-[220px] items-center justify-center rounded-xl border border-slate-800 bg-slate-950/50">
            <p className="text-sm text-slate-500">
              No incidents match the current filters.
            </p>
          </div>
        )}
      </div>
    </DashboardPanel>
  )
}

export default RecentIncidents
