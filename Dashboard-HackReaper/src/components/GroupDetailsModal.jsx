import { Clock, Network, ShieldAlert, TerminalSquare, X } from "lucide-react"


function getGroupMaxRisk(group) {
  return (
    group?.maxRisk ??
    group?.max_risk_score ??
    group?.riskScore ??
    group?.risk_score ??
    0
  )
}

function classificationStyle(classification) {
  const value = String(classification || "").toUpperCase()

  if (value === "CRITICAL" || value === "HIGH") {
    return "border-red-400/40 bg-red-400/10 text-red-300"
  }

  if (value === "MEDIUM" || value === "MODERATE") {
    return "border-amber-400/40 bg-amber-400/10 text-amber-300"
  }

  return "border-cyan-400/40 bg-cyan-400/10 text-cyan-300"
}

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

function riskStyle(score) {
  if (score >= 80) {
    return "text-red-300"
  }

  if (score >= 50) {
    return "text-amber-300"
  }

  return "text-cyan-300"
}

function GroupDetailsModal({ group, onClose }) {
  if (!group) {
    return null
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 px-4 py-6 backdrop-blur-sm">
      <section className="max-h-[90vh] w-full max-w-5xl overflow-y-auto rounded-2xl border border-slate-700 bg-slate-950 shadow-2xl shadow-cyan-950/30">
        <header className="flex items-start justify-between gap-4 border-b border-slate-800 p-6">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.32em] text-cyan-400">
              Attack Group Details
            </p>

            <div className="mt-3 flex flex-wrap items-center gap-3">
              <h2 className="font-mono text-xl font-bold text-slate-100">
                {group.groupId}
              </h2>

              <span
                className={`rounded-full border px-3 py-1 text-xs font-medium ${classificationStyle(
                  group.classification
                )}`}
              >
                {group.classification}
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-slate-700 p-2 text-slate-400 transition hover:border-red-400/40 hover:text-red-300"
            aria-label="Close group details"
          >
            <X size={20} />
          </button>
        </header>

        <div className="grid gap-4 p-6 md:grid-cols-4">
          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Source IP</p>
            <p className="mt-2 font-mono text-lg font-bold text-cyan-300">
              {group.sourceIp}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Total Events</p>
            <p className="mt-2 text-2xl font-bold text-slate-100">
              {group.totalEvents}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Max Risk</p>
            <p className={`mt-2 text-2xl font-bold ${riskStyle(getGroupMaxRisk(group))}`}>
              {getGroupMaxRisk(group)}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Activity Window</p>
            <p className="mt-2 flex items-center gap-2 text-sm text-slate-300">
              <Clock size={15} />
              {group.firstSeen} → {group.lastSeen}
            </p>
          </div>
        </div>

        <div className="grid gap-4 px-6 pb-6 lg:grid-cols-2">
          <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
            <div className="mb-4 flex items-center gap-2 text-xs uppercase tracking-[0.22em] text-slate-500">
              <Network size={15} />
              Targeted Honeypots
            </div>

            <div className="flex flex-wrap gap-2">
              {group.targetedHoneypots.map((honeypot) => (
                <span
                  key={honeypot}
                  className="rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-1 text-sm text-cyan-300"
                >
                  {honeypot}
                </span>
              ))}
            </div>
          </section>

          <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-5">
            <div className="mb-4 flex items-center gap-2 text-xs uppercase tracking-[0.22em] text-slate-500">
              <ShieldAlert size={15} />
              Attack Types
            </div>

            <div className="flex flex-wrap gap-2">
              {group.attackTypes.map((attackType) => (
                <span
                  key={attackType}
                  className="rounded-full border border-red-400/20 bg-red-400/10 px-3 py-1 text-sm text-red-300"
                >
                  {attackType}
                </span>
              ))}
            </div>
          </section>
        </div>

        <section className="border-t border-slate-800 px-6 py-6">
          <div className="mb-4 flex items-center gap-2">
            <TerminalSquare size={18} className="text-cyan-300" />
            <h3 className="text-sm font-semibold uppercase tracking-[0.22em] text-slate-200">
              Grouped Event Timeline
            </h3>
          </div>

          <div className="space-y-3">
            {(group.events || []).map((event) => (
              <article
                key={event.id}
                className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4"
              >
                <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs text-slate-500">
                        {event.time}
                      </span>

                      <h4 className="font-semibold text-slate-100">
                        {event.attackType}
                      </h4>

                      <span
                        className={`rounded-full border px-2.5 py-1 text-xs font-medium ${severityStyle(
                          event.severity
                        )}`}
                      >
                        {event.severity}
                      </span>
                    </div>

                    <p className="mt-2 text-sm text-slate-400">
                      Target{" "}
                      <span className="text-cyan-300">{event.honeypot}</span>{" "}
                      · {event.protocol} / port {event.destinationPort}
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-800 bg-slate-950/70 px-4 py-2 text-right">
                    <p className="text-xs text-slate-500">Risk Score</p>
                    <p className={`text-lg font-bold ${riskStyle(event.riskScore)}`}>
                      {event.riskScore}
                    </p>
                  </div>
                </div>

                <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/70 p-3">
                  <p className="mb-2 text-xs uppercase tracking-[0.18em] text-slate-500">
                    Payload Preview
                  </p>

                  <code className="block whitespace-pre-wrap break-words font-mono text-sm text-slate-300">
                    {event.payloadPreview}
                  </code>
                </div>
              </article>
            ))}
          </div>

          <p className="mt-5 text-xs text-slate-500">
            Frontend safety note: payloads are rendered as plain text only, never as HTML.
          </p>
        </section>
      </section>
    </div>
  )
}

export default GroupDetailsModal