import {
  AlertTriangle,
  Bug,
  Layers,
  Network,
} from "lucide-react"
import AlertGroupsPanel from "../components/AlertGroupsPanel"
import DashboardFilters from "../components/DashboardFilters"
import RecentIncidents from "../components/RecentIncidents"

function SummaryMetric({ title, value, subtitle, icon: Icon, tone = "cyan" }) {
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
          <p className="mt-3 text-3xl font-bold text-slate-100">
            {value}
          </p>
          <p className="mt-2 text-sm text-slate-500">
            {subtitle}
          </p>
        </div>

        <div className={`rounded-xl border p-3 ${toneClasses[tone]}`}>
          <Icon size={20} />
        </div>
      </div>
    </div>
  )
}

function IncidentsPage({
  filteredIncidents,
  filteredGroups,
  filters,
  onFiltersChange,
  onRefresh,
  onSelectGroup,
  onSelectIncident,
}) {
  const highSeverityIncidents = filteredIncidents.filter(
    (incident) => String(incident.severity).toUpperCase() === "HIGH"
  ).length

  const uniqueSources = new Set([
    ...filteredIncidents.map((incident) => incident.sourceIp),
    ...filteredGroups.map((group) => group.sourceIp),
  ]).size

  const highRiskGroups = filteredGroups.filter(
    (group) => String(group.classification).toUpperCase() === "HIGH"
  ).length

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
        <SummaryMetric
          title="Visible Incidents"
          value={filteredIncidents.length}
          subtitle="matching current filters"
          icon={Bug}
          tone="cyan"
        />

        <SummaryMetric
          title="High Severity"
          value={highSeverityIncidents}
          subtitle="incidents needing review"
          icon={AlertTriangle}
          tone="red"
        />

        <SummaryMetric
          title="Attack Groups"
          value={filteredGroups.length}
          subtitle={`${highRiskGroups} high-risk group(s)`}
          icon={Layers}
          tone="amber"
        />

        <SummaryMetric
          title="Unique Sources"
          value={uniqueSources}
          subtitle="internal suspicious hosts"
          icon={Network}
          tone="emerald"
        />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[0.95fr_1.25fr]">
        <section className="min-h-[520px]">
          <RecentIncidents incidents={filteredIncidents} onSelectIncident={onSelectIncident} />
        </section>

        <section className="min-h-[520px]">
          <AlertGroupsPanel
            groups={filteredGroups}
            onSelectGroup={onSelectGroup}
          />
        </section>
      </div>
    </>
  )
}

export default IncidentsPage
