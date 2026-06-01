import {
  AlertTriangle,
  BarChart3,
  Network,
  ShieldAlert,
} from "lucide-react"
import AttackVectorDonut from "../components/AttackVectorDonut"
import AttackSeverityOverTime from "../components/AttackSeverityOverTime"
import DashboardFilters from "../components/DashboardFilters"
import DashboardPanel from "../components/DashboardPanel"
import TrafficAnomalyChart from "../components/TrafficAnomalyChart"

function MetricCard({ title, value, subtitle, icon: Icon, tone = "cyan" }) {
  const toneClasses = {
    cyan: "border-cyan-400/20 bg-cyan-400/10 text-cyan-300",
    red: "border-red-400/20 bg-red-400/10 text-red-300",
    amber: "border-amber-400/20 bg-amber-400/10 text-amber-300",
    emerald: "border-emerald-400/20 bg-emerald-400/10 text-emerald-300",
  }

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.22em] text-slate-500">
            {title}
          </p>
          <p className="mt-3 text-3xl font-bold text-slate-100">{value}</p>
          <p className="mt-2 text-sm text-slate-500">{subtitle}</p>
        </div>

        <div className={`rounded-xl border p-3 ${toneClasses[tone]}`}>
          <Icon size={20} />
        </div>
      </div>
    </div>
  )
}

function getTopSources(groups) {
  const sourceMap = new Map()

  groups.forEach((group) => {
    const current = sourceMap.get(group.sourceIp) || {
      sourceIp: group.sourceIp,
      events: 0,
      groups: 0,
      maxRisk: 0,
    }

    current.events += Number(group.totalEvents || 0)
    current.groups += 1
    current.maxRisk = Math.max(current.maxRisk, Number(group.maxRiskScore || 0))

    sourceMap.set(group.sourceIp, current)
  })

  return [...sourceMap.values()]
    .sort((a, b) => b.events - a.events)
    .slice(0, 5)
}

function getTopTargets(groups) {
  const targetMap = new Map()

  groups.forEach((group) => {
    ;(group.events || []).forEach((event) => {
      const targetName = event.honeypot || "Unknown Honeypot"
      const current = targetMap.get(targetName) || {
        target: targetName,
        events: 0,
        maxRisk: 0,
      }

      current.events += 1
      current.maxRisk = Math.max(current.maxRisk, Number(event.riskScore || 0))

      targetMap.set(targetName, current)
    })
  })

  return [...targetMap.values()]
    .sort((a, b) => b.events - a.events)
    .slice(0, 5)
}

function ProgressList({ title, subtitle, rows, type }) {
  const maxValue = Math.max(1, ...rows.map((row) => row.events))

  return (
    <DashboardPanel title={title} subtitle={subtitle} className="h-full">
      <div className="space-y-3">
        {rows.map((row) => {
          const width = Math.round((row.events / maxValue) * 100)

          return (
            <div
              key={type === "source" ? row.sourceIp : row.target}
              className="rounded-xl border border-slate-800 bg-slate-950/60 p-4"
            >
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="font-mono text-sm font-semibold text-slate-100">
                    {type === "source" ? row.sourceIp : row.target}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    {type === "source"
                      ? `${row.groups} group(s) · max risk ${row.maxRisk}`
                      : `max risk ${row.maxRisk}`}
                  </p>
                </div>

                <p className="text-lg font-bold text-cyan-300">
                  {row.events}
                </p>
              </div>

              <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-cyan-400 shadow-[0_0_16px_rgba(34,211,238,0.45)]"
                  style={{ width: `${width}%` }}
                />
              </div>
            </div>
          )
        })}

        {rows.length === 0 && (
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-8 text-center">
            <p className="text-sm text-slate-500">
              No analytics data matches the current filters.
            </p>
          </div>
        )}
      </div>
    </DashboardPanel>
  )
}

function AnalyticsPage({
  trafficTrend,
  attackVectorData,
  severityOverTime,
  filteredGroups,
  filters,
  onFiltersChange,
  onRefresh,
  timeRange = 24,
  onOpenOtherDetails,
}) {
  const topSources = getTopSources(filteredGroups)
  const topTargets = getTopTargets(filteredGroups)

  const totalEvents = filteredGroups.reduce(
    (sum, group) => sum + Number(group.totalEvents || 0),
    0
  )

  const highRiskGroups = filteredGroups.filter((group) =>
    ["HIGH", "CRITICAL"].includes(String(group.classification).toUpperCase())
  ).length

  const uniqueSources = new Set(filteredGroups.map((group) => group.sourceIp)).size

  const maxRisk = Math.max(
    0,
    ...filteredGroups.map((group) => Number(group.maxRiskScore || 0))
  )

  const highRiskRatio =
    filteredGroups.length > 0
      ? Math.round((highRiskGroups / filteredGroups.length) * 100)
      : 0

  return (
    <>
      <DashboardFilters
        timeRange={filters.timeRange}
        severity={filters.severity}
        sourceQuery={filters.sourceQuery}
        onTimeRangeChange={onFiltersChange.setTimeRange}
        onSeverityChange={onFiltersChange.setSeverity}
        onSourceQueryChange={onFiltersChange.setSourceQuery}
        onRefresh={onRefresh}
      />

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          title="Analyzed Events"
          value={totalEvents}
          subtitle="events inside visible groups"
          icon={BarChart3}
          tone="cyan"
        />

        <MetricCard
          title="High-Risk Groups"
          value={highRiskGroups}
          subtitle={`${highRiskRatio}% of visible groups`}
          icon={AlertTriangle}
          tone="red"
        />

        <MetricCard
          title="Unique Sources"
          value={uniqueSources}
          subtitle="suspicious internal hosts"
          icon={Network}
          tone="emerald"
        />

        <MetricCard
          title="Max Risk Score"
          value={maxRisk}
          subtitle="highest observed risk"
          icon={ShieldAlert}
          tone="amber"
        />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.05fr_1fr]">
        <TrafficAnomalyChart data={trafficTrend} timeRange={timeRange} />

        <AttackVectorDonut
          data={attackVectorData}
          groups={filteredGroups}
          onOpenOtherDetails={onOpenOtherDetails}
        />
      </div>

      <div className="mt-6">
        <AttackSeverityOverTime
          data={severityOverTime}
          timeRange={timeRange}
        />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-2">
        <ProgressList
          title="Top Source IPs"
          subtitle="Most active suspicious hosts in the selected view"
          rows={topSources}
          type="source"
        />

        <ProgressList
          title="Top Targeted Honeypots"
          subtitle="Honeypot nodes receiving the highest attack activity"
          rows={topTargets}
          type="target"
        />
      </div>
    </>
  )
}

export default AnalyticsPage
