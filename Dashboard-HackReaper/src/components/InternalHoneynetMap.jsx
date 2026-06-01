import { Activity, GitBranch, Radar, Server, ShieldAlert } from "lucide-react"
import DashboardPanel from "./DashboardPanel"

function riskTone(score) {
  if (score >= 90) {
    return "border-red-400/40 bg-red-400/10 text-red-300"
  }

  if (score >= 75) {
    return "border-orange-400/40 bg-orange-400/10 text-orange-300"
  }

  return "border-amber-400/40 bg-amber-400/10 text-amber-300"
}

function InternalHoneynetMap({ nodes, links }) {
  const sourceNode = nodes.find((node) => node.type === "source")
  const targetNodes = nodes.filter((node) => node.type !== "source")
  const totalEvents = links.reduce((sum, link) => sum + link.eventCount, 0)
  const maxRisk = Math.max(...links.map((link) => link.riskScore))

  return (
    <DashboardPanel
      title="Internal Honeynet Map"
      subtitle="Local trap-network paths from suspicious hosts to honeypot sensors"
      className="min-h-[360px]"
    >
      <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-slate-950 p-5">
        <div className="absolute inset-0 opacity-25 [background-image:linear-gradient(to_right,#334155_1px,transparent_1px),linear-gradient(to_bottom,#334155_1px,transparent_1px)] [background-size:28px_28px]" />

        <div className="relative grid gap-5 lg:grid-cols-[0.9fr_1.2fr]">
          <div className="flex flex-col justify-center">
            <div className="rounded-2xl border border-red-400/30 bg-red-400/10 p-5 shadow-2xl shadow-red-950/30">
              <div className="flex items-center gap-3">
                <div className="rounded-xl bg-red-400/15 p-3 text-red-300">
                  <ShieldAlert size={24} />
                </div>

                <div>
                  <p className="text-xs uppercase tracking-[0.28em] text-red-300">
                    Source Host
                  </p>
                  <h3 className="mt-1 text-lg font-semibold text-slate-100">
                    {sourceNode?.label || "Suspicious Host"}
                  </h3>
                </div>
              </div>

              <p className="mt-4 font-mono text-xl font-bold text-red-200">
                {sourceNode?.ip || "unknown"}
              </p>

              <div className="mt-5 grid grid-cols-2 gap-3">
                <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                  <p className="text-xs text-slate-500">Events</p>
                  <p className="mt-1 text-2xl font-bold text-cyan-300">
                    {totalEvents}
                  </p>
                </div>

                <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
                  <p className="text-xs text-slate-500">Max Risk</p>
                  <p className="mt-1 text-2xl font-bold text-red-300">
                    {maxRisk}
                  </p>
                </div>
              </div>
            </div>

            <div className="mt-4 flex items-center gap-2 rounded-xl border border-cyan-400/20 bg-cyan-400/10 px-4 py-3 text-sm text-cyan-300">
              <Radar size={17} />
              Recon detected inside the local trap network
            </div>
          </div>

          <div className="relative">
            <div className="absolute left-[-18px] top-1/2 hidden h-px w-10 bg-gradient-to-r from-red-400 to-cyan-400 lg:block" />

            <div className="space-y-3">
              {targetNodes.map((node) => {
                const nodeLinks = links.filter((link) => link.target === node.label)
                const nodeEvents = nodeLinks.reduce((sum, link) => sum + link.eventCount, 0)
                const nodeMaxRisk = nodeLinks.length
                  ? Math.max(...nodeLinks.map((link) => link.riskScore))
                  : 0

                return (
                  <article
                    key={node.id}
                    className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex gap-3">
                        <div className="rounded-xl bg-cyan-400/10 p-3 text-cyan-300">
                          <Server size={21} />
                        </div>

                        <div>
                          <h3 className="font-semibold text-slate-100">
                            {node.label}
                          </h3>
                          <p className="mt-1 font-mono text-sm text-slate-400">
                            {node.ip}
                            {node.port ? `:${node.port}` : ""}
                          </p>
                        </div>
                      </div>

                      <div className="text-right">
                        <p className="text-sm font-semibold text-cyan-300">
                          {nodeEvents} events
                        </p>
                        <p className="mt-1 text-xs text-slate-500">
                          {node.service || node.type}
                        </p>
                      </div>
                    </div>

                    <div className="mt-4 space-y-2">
                      {nodeLinks.map((link) => (
                        <div
                          key={link.id}
                          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-950/60 px-3 py-2"
                        >
                          <div className="flex items-center gap-2 text-sm">
                            <GitBranch size={15} className="text-slate-500" />
                            <span className="text-slate-300">
                              {link.attackType}
                            </span>
                            <span className="font-mono text-xs text-slate-500">
                              port {link.port || "multi"}
                            </span>
                          </div>

                          <span
                            className={`rounded-full border px-2.5 py-1 text-xs font-medium ${riskTone(link.riskScore)}`}
                          >
                            risk {link.riskScore}
                          </span>
                        </div>
                      ))}
                    </div>
                  </article>
                )
              })}
            </div>
          </div>
        </div>

        <div className="relative mt-5 grid gap-3 border-t border-slate-800 pt-4 sm:grid-cols-3">
          {links.map((link) => (
            <div
              key={link.id}
              className="rounded-xl border border-slate-800 bg-slate-950/70 p-3"
            >
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <Activity size={14} />
                {link.sourceIp} → {link.targetIp}
              </div>
              <p className="mt-2 text-sm font-semibold text-slate-200">
                {link.attackType}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {link.eventCount} grouped events
              </p>
            </div>
          ))}
        </div>
      </div>
    </DashboardPanel>
  )
}

export default InternalHoneynetMap
