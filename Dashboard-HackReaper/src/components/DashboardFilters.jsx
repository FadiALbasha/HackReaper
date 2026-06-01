import { Filter, RefreshCcw, Search } from "lucide-react"

function DashboardFilters({
  timeRange,
  severity,
  sourceQuery,
  onTimeRangeChange,
  onSeverityChange,
  onSourceQueryChange,
  onRefresh,
}) {
  return (
    <section className="mb-6 rounded-2xl border border-slate-800 bg-slate-900/70 p-4 shadow-xl shadow-slate-950/30 backdrop-blur">
      <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-cyan-400/10 p-3 text-cyan-300">
            <Filter size={20} />
          </div>

          <div>
            <h2 className="text-sm font-semibold uppercase tracking-[0.22em] text-slate-200">
              Dashboard Filters
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Filter grouped attacks by time window, risk level, and source IP.
            </p>
          </div>
        </div>

        <div className="grid gap-3 md:grid-cols-4 xl:min-w-[760px]">
          <label className="block">
            <span className="mb-1 block text-xs text-slate-500">Time Range</span>
            <select
              value={timeRange}
              onChange={(event) => onTimeRangeChange(event.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 outline-none transition focus:border-cyan-400"
            >
              <option value="1">Last 1 hour</option>
              <option value="6">Last 6 hours</option>
              <option value="24">Last 24 hours</option>
              <option value="168">Last 7 days</option>
            </select>
          </label>

          <label className="block">
            <span className="mb-1 block text-xs text-slate-500">Classification</span>
            <select
              value={severity}
              onChange={(event) => onSeverityChange(event.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 outline-none transition focus:border-cyan-400"
            >
              <option value="ALL">All</option>
              <option value="HIGH">High</option>
              <option value="MEDIUM">Medium</option>
              <option value="LOW">Low</option>
            </select>
          </label>

          <label className="block md:col-span-1">
            <span className="mb-1 block text-xs text-slate-500">Source IP</span>
            <div className="flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 focus-within:border-cyan-400">
              <Search size={16} className="text-slate-500" />
              <input
                value={sourceQuery}
                onChange={(event) => onSourceQueryChange(event.target.value)}
                placeholder="192.168..."
                className="w-full bg-transparent text-sm text-slate-200 outline-none placeholder:text-slate-600"
              />
            </div>
          </label>

          <label className="block">
            <span className="mb-1 block text-xs text-slate-500">Action</span>
            <button
              type="button"
              onClick={onRefresh}
              className="flex w-full items-center justify-center gap-2 rounded-xl border border-cyan-400/30 bg-cyan-400/10 px-3 py-2 text-sm font-medium text-cyan-300 transition hover:bg-cyan-400/20"
            >
              <RefreshCcw size={16} />
              Refresh
            </button>
          </label>
        </div>
      </div>
    </section>
  )
}

export default DashboardFilters
