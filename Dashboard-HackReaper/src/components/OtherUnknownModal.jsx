import { ShieldQuestion, X } from "lucide-react"

function OtherUnknownModal({ events, onClose }) {
  if (!events) {
    return null
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 px-4 py-6 backdrop-blur-sm">
      <section className="max-h-[90vh] w-full max-w-5xl overflow-y-auto rounded-2xl border border-slate-700 bg-slate-950 shadow-2xl shadow-cyan-950/30">
        <header className="flex items-start justify-between gap-4 border-b border-slate-800 p-6">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.32em] text-cyan-400">
              Attack Vector Details
            </p>

            <div className="mt-3 flex items-center gap-3">
              <div className="rounded-xl bg-slate-400/10 p-3 text-slate-300">
                <ShieldQuestion size={22} />
              </div>

              <div>
                <h2 className="text-xl font-bold text-slate-100">
                  Other / Unknown Attacks
                </h2>
                <p className="mt-1 text-sm text-slate-500">
                  Attack types that do not match the main fixed categories.
                </p>
              </div>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-slate-700 p-2 text-slate-400 transition hover:border-red-400/40 hover:text-red-300"
            aria-label="Close unknown attacks details"
          >
            <X size={20} />
          </button>
        </header>

        <div className="p-6">
          <div className="mb-4 rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
            <p className="text-xs text-slate-500">Total Other / Unknown Events</p>
            <p className="mt-2 text-3xl font-bold text-slate-100">
              {events.length}
            </p>
          </div>

          <div className="space-y-3">
            {events.map((event) => (
              <article
                key={`${event.groupId}-${event.id}`}
                className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4"
              >
                <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="font-semibold text-slate-100">
                        {event.attackType}
                      </h3>

                      <span className="rounded-full border border-amber-400/30 bg-amber-400/10 px-3 py-1 text-xs text-amber-300">
                        Risk {event.riskScore}
                      </span>
                    </div>

                    <p className="mt-2 font-mono text-xs text-slate-500">
                      Event ID: {event.id} · Group ID: {event.groupId}
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-800 bg-slate-950/70 px-4 py-2 text-right">
                    <p className="text-xs text-slate-500">Source IP</p>
                    <p className="font-mono text-sm font-semibold text-cyan-300">
                      {event.sourceIp}
                    </p>
                  </div>
                </div>

                <div className="mt-4 grid gap-3 text-sm md:grid-cols-3">
                  <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                    <p className="text-xs text-slate-500">Target</p>
                    <p className="mt-1 font-mono text-slate-300">
                      {event.honeypot}:{event.destinationPort}
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                    <p className="text-xs text-slate-500">Protocol</p>
                    <p className="mt-1 text-slate-300">
                      {event.protocol}
                    </p>
                  </div>

                  <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                    <p className="text-xs text-slate-500">Time</p>
                    <p className="mt-1 text-slate-300">
                      {event.time}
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

            {events.length === 0 && (
              <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-8 text-center">
                <p className="text-sm text-slate-500">
                  No Other / Unknown events are available in the current data.
                </p>
              </div>
            )}
          </div>
        </div>
      </section>
    </div>
  )
}

export default OtherUnknownModal
