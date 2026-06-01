import { useEffect, useState } from "react"
import {
  AlertTriangle,
  Crosshair,
  RadioTower,
  ShieldAlert,
} from "lucide-react"
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"
import DashboardPanel from "../components/DashboardPanel"
import CompactAttackActivityTrend from "../components/CompactAttackActivityTrend"
import CompactAttackSeverityChart from "../components/CompactAttackSeverityChart"
import LiveAttackMap from "../components/LiveAttackMap"
import SeverityBadge from "../components/SeverityBadge"

const vectorColors = ["#ef4444", "#f97316", "#22d3ee", "#3b82f6", "#94a3b8"]

function LiveMonitoringBar() {
  const [now, setNow] = useState(new Date())

  useEffect(() => {
    const timer = window.setInterval(() => {
      setNow(new Date())
    }, 1000)

    return () => window.clearInterval(timer)
  }, [])

  const datePart = now.toLocaleDateString("en-US", {
    month: "short",
    day: "2-digit",
    year: "numeric",
    timeZone: "Asia/Amman",
  })

  const timePart = now.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    timeZone: "Asia/Amman",
  })

  return (
    <div className="mb-4 flex w-fit items-center gap-8 rounded-xl border border-emerald-400/20 bg-emerald-400/10 px-5 py-3 shadow-[0_0_28px_rgba(16,185,129,0.12)]">
      <div className="flex items-center gap-3">
        <span className="h-3 w-3 rounded-full bg-emerald-400 shadow-[0_0_18px_rgba(52,211,153,0.9)]" />
        <span className="text-sm font-bold uppercase tracking-[0.2em] text-emerald-300">
          Live Monitoring
        </span>
      </div>

      <p className="font-mono text-sm text-slate-400">
        {datePart} {timePart} AMMAN
      </p>
    </div>
  )
}

function KpiCard({ title, value, delta, icon: Icon, tone = "cyan" }) {
  const toneClasses = {
    cyan: "border-cyan-400/20 bg-cyan-400/10 text-cyan-300",
    red: "border-red-400/20 bg-red-400/10 text-red-300",
    amber: "border-amber-400/20 bg-amber-400/10 text-amber-300",
    blue: "border-blue-400/20 bg-blue-400/10 text-blue-300",
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-[11px] uppercase tracking-[0.2em] text-slate-500">
            {title}
          </p>
          <p className="mt-2 text-2xl font-bold text-slate-100">{value}</p>
          <p className="mt-1 text-xs text-slate-500">{delta}</p>
        </div>

        <div className={`rounded-xl border p-2.5 ${toneClasses[tone]}`}>
          <Icon size={19} />
        </div>
      </div>
    </div>
  )
}

function OverviewRecentIncidents({ incidents = [], onSelectIncident }) {
  return (
    <DashboardPanel
      title="Recent Incidents"
      subtitle=""
      className="h-[280px] overflow-hidden"
    >
      <div className="max-h-[205px] space-y-2 overflow-y-auto pr-1">
        {incidents.slice(0, 8).map((incident) => (
          <button
            key={incident.id}
            type="button"
            onClick={() => onSelectIncident?.(incident)}
            className="group flex w-full items-center justify-between gap-3 rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-1.5 text-left transition hover:border-cyan-400/40 hover:bg-slate-900/80"
          >
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <p className="truncate text-xs font-semibold text-slate-100">
                  {incident.type}
                </p>
                <SeverityBadge severity={incident.severity} />
              </div>

              <p className="mt-1 truncate font-mono text-[11px] text-slate-500">
                {incident.sourceIp} → {incident.target}
              </p>
            </div>

            <span className="shrink-0 text-[11px] text-slate-500">
              {incident.time}
            </span>
          </button>
        ))}

        {incidents.length === 0 && (
          <p className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs text-slate-500">
            No recent incidents.
          </p>
        )}
      </div>
    </DashboardPanel>
  )
}

function OverviewAttackActivity({ data = [] }) {
  const visibleData = data.slice(-12)
  const total = visibleData.reduce(
    (sum, item) => sum + Number(item.attacks || 0),
    0
  )
  const peak = visibleData.reduce(
    (max, item) => Math.max(max, Number(item.attacks || 0)),
    0
  )

  return (
    <DashboardPanel
      title="Attack Activity"
      subtitle=""
      className="h-[250px] overflow-hidden"
    >
      <div className="mb-2 flex items-end justify-between">
        <div>
          <p className="text-2xl font-bold text-red-300">{total}</p>
          <p className="text-xs text-slate-500">events in view</p>
        </div>

        <div className="text-right">
          <p className="text-sm font-semibold text-slate-200">{peak}</p>
          <p className="text-xs text-slate-500">peak</p>
        </div>
      </div>

      <div className="h-[150px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={visibleData}
            margin={{ top: 8, right: 8, left: -24, bottom: 0 }}
          >
            <defs>
              <linearGradient
                id="overviewActivityRed"
                x1="0"
                y1="0"
                x2="0"
                y2="1"
              >
                <stop offset="5%" stopColor="#ef4444" stopOpacity={0.45} />
                <stop offset="95%" stopColor="#ef4444" stopOpacity={0.02} />
              </linearGradient>
            </defs>

            <XAxis
              dataKey="time"
              tick={{ fill: "#94a3b8", fontSize: 10 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis hide />
            <Tooltip
              contentStyle={{
                background: "#020617",
                border: "1px solid #334155",
                borderRadius: "12px",
                color: "#e2e8f0",
              }}
            />
            <Area
              type="monotone"
              dataKey="attacks"
              stroke="#ef4444"
              fill="url(#overviewActivityRed)"
              strokeWidth={2}
              name="Attacks"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </DashboardPanel>
  )
}

function OverviewSeverityBars({ data = [] }) {
  const visibleData = data.slice(-12)

  return (
    <DashboardPanel
      title="Attack Severity Over Time"
      subtitle=""
      className="h-[250px] overflow-hidden"
    >
      <div className="mb-2 flex justify-end gap-4 text-[11px]">
        <span className="flex items-center gap-2 text-red-300">
          <span className="h-2 w-2 rounded-full bg-red-500" />
          High
        </span>
        <span className="flex items-center gap-2 text-amber-300">
          <span className="h-2 w-2 rounded-full bg-orange-500" />
          Medium
        </span>
        <span className="flex items-center gap-2 text-cyan-300">
          <span className="h-2 w-2 rounded-full bg-sky-400" />
          Low
        </span>
      </div>

      <div className="h-[165px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={visibleData}
            margin={{ top: 8, right: 8, left: -24, bottom: 0 }}
          >
            <XAxis
              dataKey="time"
              tick={{ fill: "#94a3b8", fontSize: 10 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis hide />
            <Tooltip
              cursor={{ fill: "rgba(148, 163, 184, 0.08)" }}
              contentStyle={{
                background: "#020617",
                border: "1px solid #334155",
                borderRadius: "12px",
                color: "#e2e8f0",
              }}
            />
            <Bar dataKey="low" stackId="severity" fill="#38bdf8" name="Low" />
            <Bar
              dataKey="medium"
              stackId="severity"
              fill="#f97316"
              name="Medium"
            />
            <Bar dataKey="high" stackId="severity" fill="#ef4444" name="High" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </DashboardPanel>
  )
}

function OverviewVectorDistribution({
  data = [],
  onOpenOtherDetails,
  filteredGroups = [],
}) {
  const total = data.reduce((sum, item) => sum + Number(item.value || 0), 0)

  const totalAttacks =
    filteredGroups.reduce(
      (sum, group) => sum + Number(group.totalEvents || 0),
      0
    ) || total

  const otherEvents = filteredGroups.flatMap((group) =>
    (group.events || [])
      .filter((event) => {
        const name = String(event.attackType || "").toLowerCase()
        return !(
          name.includes("sql") ||
          name.includes("xss") ||
          name.includes("brute") ||
          name.includes("recon") ||
          name.includes("scan")
        )
      })
      .map((event) => ({
        ...event,
        groupId: group.groupId,
        sourceIp: group.sourceIp,
      }))
  )

  return (
    <DashboardPanel
      title="Attack Vector Distribution"
      subtitle=""
      className="h-[288px] overflow-hidden"
    >
      <div className="-mt-6 grid h-full gap-4 lg:grid-cols-[0.95fr_1.05fr] lg:items-center">
        <div className="relative h-[188px]">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={data}
                dataKey="value"
                nameKey="name"
                innerRadius={58}
                outerRadius={90}
                paddingAngle={2}
                stroke="#020617"
                strokeWidth={3}
              >
                {data.map((item, index) => (
                  <Cell
                    key={item.name}
                    fill={vectorColors[index % vectorColors.length]}
                  />
                ))}
              </Pie>

              <Tooltip
                contentStyle={{
                  background: "#020617",
                  border: "1px solid #334155",
                  borderRadius: "12px",
                  color: "#e2e8f0",
                }}
              />
            </PieChart>
          </ResponsiveContainer>

          <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
            <div className="text-center">
              <p className="text-2xl font-bold text-slate-100">
                {totalAttacks.toLocaleString()}
              </p>
              <p className="mt-1 text-[10px] font-bold uppercase tracking-[0.24em] text-slate-500">
                Total
              </p>
            </div>
          </div>
        </div>

        <div className="max-h-[188px] space-y-1.5 overflow-y-auto pr-1">
          {data.slice(0, 5).map((item, index) => {
            const percent =
              total > 0
                ? Math.round((Number(item.value || 0) / total) * 100)
                : 0

            const isOther = String(item.name).toLowerCase().includes("unknown")

            return (
              <button
                key={item.name}
                type="button"
                onClick={() => isOther && onOpenOtherDetails?.(otherEvents)}
                className={`flex w-full items-center justify-between rounded-lg border border-slate-800 bg-slate-950/60 px-3 py-1.5 text-left ${
                  isOther
                    ? "transition hover:border-cyan-400/40 hover:bg-slate-900/80"
                    : ""
                }`}
              >
                <span className="flex items-center gap-2 text-[11px] text-slate-300">
                  <span
                    className="h-2 w-2 rounded-full"
                    style={{
                      backgroundColor:
                        vectorColors[index % vectorColors.length],
                    }}
                  />
                  {item.name}
                </span>

                <span className="text-[11px] font-bold text-slate-100">
                  {percent}%
                </span>
              </button>
            )
          })}
        </div>
      </div>
    </DashboardPanel>
  )
}

function OverviewTopTargets({ groups = [] }) {
  const targetMap = new Map()

  groups.forEach((group) => {
    ;(group.events || []).forEach((event) => {
      const target = event.honeypot || "Unknown"
      const current = targetMap.get(target) || 0
      targetMap.set(target, current + 1)
    })
  })

  const rows = [...targetMap.entries()]
    .map(([target, events]) => ({ target, events }))
    .sort((a, b) => b.events - a.events)
    .slice(0, 20)

  const maxValue = Math.max(1, ...rows.map((row) => row.events))

  return (
    <DashboardPanel
      title="Top Targeted Nodes"
      subtitle=""
      className="h-[250px] overflow-hidden"
    >
      <div className="h-[170px] space-y-2 overflow-y-auto pr-2">
        {rows.map((row) => {
          const width = Math.round((row.events / maxValue) * 100)

          return (
            <div key={row.target}>
              <div className="mb-1 flex items-center justify-between">
                <p className="text-[11px] font-semibold text-slate-300">
                  {row.target}
                </p>
                <p className="text-[11px] font-bold text-cyan-300">
                  {row.events}
                </p>
              </div>

              <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-red-500 shadow-[0_0_14px_rgba(239,68,68,0.45)]"
                  style={{ width: `${width}%` }}
                />
              </div>
            </div>
          )
        })}

        {rows.length === 0 && (
          <p className="rounded-xl border border-slate-800 bg-slate-950/60 p-3 text-xs text-slate-500">
            No targeted node data available.
          </p>
        )}
      </div>
    </DashboardPanel>
  )
}

function OverviewPage({
  trafficTrend = [],
  attackVectorData = [],
  severityOverTime = [],
  filteredIncidents = [],
  filteredGroups = [],
  onSelectIncident,
  onOpenOtherDetails,
}) {
  const totalAttacks = filteredGroups.reduce(
    (sum, group) => sum + Number(group.totalEvents || 0),
    0
  )

  const highSeverity = filteredIncidents.filter(
    (incident) => String(incident.severity).toUpperCase() === "HIGH"
  ).length

  const uniqueTargets = new Set(
    filteredGroups.flatMap((group) =>
      (group.events || []).map((event) => event.honeypot).filter(Boolean)
    )
  ).size

  return (
    <>
      <LiveMonitoringBar />

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <KpiCard
          title="Total Attacks"
          value={totalAttacks}
          delta="+23.7% vs yesterday"
          icon={ShieldAlert}
          tone="cyan"
        />
        <KpiCard
          title="Active Attacks"
          value={filteredIncidents.length}
          delta="+14.3% vs yesterday"
          icon={Crosshair}
          tone="red"
        />
        <KpiCard
          title="High Severity"
          value={highSeverity}
          delta="+2 vs yesterday"
          icon={AlertTriangle}
          tone="amber"
        />
        <KpiCard
          title="Monitored Nodes"
          value={uniqueTargets || 3}
          delta="internal honeynet"
          icon={RadioTower}
          tone="blue"
        />
      </div>

      <div className="mt-6 grid items-start gap-6 xl:grid-cols-[2fr_0.95fr]">
        <div className="space-y-4">
          <LiveAttackMap compact />

          <div className="grid gap-4 xl:grid-cols-[0.85fr_1.15fr]">
            <CompactAttackActivityTrend data={trafficTrend} />
            <CompactAttackSeverityChart data={severityOverTime} />
          </div>
        </div>

        <div className="space-y-4">
          <OverviewRecentIncidents
            incidents={filteredIncidents}
            onSelectIncident={onSelectIncident}
          />

          <OverviewVectorDistribution
            data={attackVectorData}
            filteredGroups={filteredGroups}
            onOpenOtherDetails={onOpenOtherDetails}
          />

          <OverviewTopTargets groups={filteredGroups} />
        </div>
      </div>
    </>
  )
}

export default OverviewPage
