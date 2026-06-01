import { Clock, ExternalLink, ShieldAlert, X } from "lucide-react"

function severityStyle(severity) {
  const value = String(severity || "").toUpperCase()

  if (value === "CRITICAL" || value === "HIGH") {
    return "border-red-400/40 bg-red-400/10 text-red-300"
  }

  if (value === "MEDIUM" || value === "MODERATE") {
    return "border-amber-400/40 bg-amber-400/10 text-amber-300"
  }

  return "border-cyan-400/40 bg-cyan-400/10 text-cyan-300"
}

function IncidentDetailsModal({ incident, onClose }) {
  if (!incident) {
    return null
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 px-4 py-6 backdrop-blur-sm">
      <section className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-slate-700 bg-slate-950 shadow-2xl shadow-cyan-950/30">
        <header className="flex items-start justify-between gap-4 border-b border-slate-800 p-6">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.32em] text-cyan-400">
              Incident Details
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-3">
              <div className="rounded-xl bg-red-400/10 p-3 text-red-300">
                <ShieldAlert size={22} />
              </div>

              <div>
                <h2 className="text-xl font-bold text-slate-100">
                  {incident.type}
                </h2>

                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <span
                    className={`rounded-full border px-3 py-1 text-xs font-medium ${severityStyle(
                      incident.severity
                    )}`}
                  >
                    {incident.severity}
                  </span>

                  <span className="font-mono text-xs text-slate-500">
                    Incident ID: {incident.id}
                  </span>
                </div>
              </div>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-slate-700 p-2 text-slate-400 transition hover:border-red-400/40 hover:text-red-300"
            aria-label="Close incident details"
          >
            <X size={20} />
          </button>
        </header>

        <div className="grid gap-4 p-6 md:grid-cols-4">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Source IP</p>
            <p className="mt-2 font-mono text-lg font-bold text-cyan-300">
              {incident.sourceIp}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Location / Scope</p>
            <p className="mt-2 text-sm font-semibold text-slate-200">
              {incident.country || "Internal Trap Network"}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Confidence</p>
            <p className="mt-2 text-2xl font-bold text-emerald-300">
              {Math.round((incident.confidence || 0) * 100)}%
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Detected Time</p>
            <p className="mt-2 flex items-center gap-2 text-sm text-slate-300">
              <Clock size={15} />
              {incident.time}
            </p>
          </div>
        </div>

        <div className="grid gap-4 px-6 pb-6 lg:grid-cols-2">
          <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
            <p className="text-xs uppercase tracking-[0.22em] text-slate-500">
              Target
            </p>

            <p className="mt-3 break-words font-mono text-sm text-slate-300">
              {incident.target || "Unknown target"}
            </p>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
            <p className="text-xs uppercase tracking-[0.22em] text-slate-500">
              Analyst Action
            </p>

            <div className="mt-3 flex items-center gap-2 text-sm text-slate-300">
              <ExternalLink size={16} className="text-cyan-300" />
              Review event payload, source behavior, and related attack group.
            </div>
          </section>
        </div>

        <section className="border-t border-slate-800 px-6 py-6">
          <p className="mb-3 text-xs uppercase tracking-[0.22em] text-slate-500">
            Payload Preview
          </p>

          <code className="block rounded-2xl border border-slate-800 bg-slate-900/70 p-4 font-mono text-sm text-slate-300">
            {incident.payloadPreview ||
              incident.target ||
              "No payload preview is available for this mock incident."}
          </code>

          <p className="mt-4 text-xs text-slate-500">
            Frontend safety note: suspicious payload content is rendered as plain text only.
          </p>
        </section>
      </section>
    </div>
  )
}

export default IncidentDetailsModal
