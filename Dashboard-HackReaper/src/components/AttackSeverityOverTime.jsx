import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"
import DashboardPanel from "./DashboardPanel"

function AttackSeverityOverTime({ data, timeRange = 24 }) {
  const selectedHours = Number(timeRange) || 24
  const visibleData = data.slice(-selectedHours)

  const totals = visibleData.reduce(
    (sum, item) => ({
      high: sum.high + Number(item.high || 0),
      medium: sum.medium + Number(item.medium || 0),
      low: sum.low + Number(item.low || 0),
    }),
    { high: 0, medium: 0, low: 0 }
  )

  const totalEvents = totals.high + totals.medium + totals.low
  const highRate =
    totalEvents > 0 ? Math.round((totals.high / totalEvents) * 100) : 0

  return (
    <DashboardPanel
      title="Attack Severity Over Time"
      subtitle="Stacked severity levels across the selected time window"
      className="h-full"
    >
      <div className="mb-4 grid gap-3 md:grid-cols-4">
        <div className="rounded-xl border border-red-400/20 bg-red-400/10 p-3">
          <p className="text-xs text-red-300">High</p>
          <p className="mt-1 text-xl font-bold text-red-200">{totals.high}</p>
        </div>

        <div className="rounded-xl border border-amber-400/20 bg-amber-400/10 p-3">
          <p className="text-xs text-amber-300">Medium</p>
          <p className="mt-1 text-xl font-bold text-amber-200">
            {totals.medium}
          </p>
        </div>

        <div className="rounded-xl border border-cyan-400/20 bg-cyan-400/10 p-3">
          <p className="text-xs text-cyan-300">Low</p>
          <p className="mt-1 text-xl font-bold text-cyan-200">{totals.low}</p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
          <p className="text-xs text-slate-500">High-Risk Rate</p>
          <p className="mt-1 text-xl font-bold text-slate-100">{highRate}%</p>
        </div>
      </div>

      <div className="h-[320px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={visibleData}
            margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
          >
            <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />

            <XAxis
              dataKey="time"
              tick={{ fill: "#94a3b8", fontSize: 12 }}
              axisLine={{ stroke: "#334155" }}
              tickLine={false}
            />

            <YAxis
              tick={{ fill: "#94a3b8", fontSize: 12 }}
              axisLine={{ stroke: "#334155" }}
              tickLine={false}
            />

            <Tooltip
              cursor={{ fill: "rgba(148, 163, 184, 0.08)" }}
              contentStyle={{
                background: "#020617",
                border: "1px solid #334155",
                borderRadius: "12px",
                color: "#e2e8f0",
              }}
              labelStyle={{ color: "#67e8f9" }}
            />

            <Bar
              dataKey="low"
              stackId="severity"
              fill="#38bdf8"
              name="Low"
              radius={[0, 0, 4, 4]}
            />

            <Bar
              dataKey="medium"
              stackId="severity"
              fill="#f97316"
              name="Medium"
            />

            <Bar
              dataKey="high"
              stackId="severity"
              fill="#ef4444"
              name="High"
              radius={[4, 4, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-4 flex flex-wrap gap-3 text-xs">
        <div className="flex items-center gap-2 text-red-300">
          <span className="h-2.5 w-2.5 rounded-full bg-red-500" />
          High
        </div>

        <div className="flex items-center gap-2 text-amber-300">
          <span className="h-2.5 w-2.5 rounded-full bg-orange-500" />
          Medium
        </div>

        <div className="flex items-center gap-2 text-cyan-300">
          <span className="h-2.5 w-2.5 rounded-full bg-sky-400" />
          Low
        </div>
      </div>
    </DashboardPanel>
  )
}

export default AttackSeverityOverTime
