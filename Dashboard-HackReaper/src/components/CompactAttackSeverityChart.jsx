import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"

function CompactAttackSeverityChart({ data = [] }) {
  const chartData = data.slice(-24)

  return (
    <section className="h-[250px] overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
      <div className="mb-3 flex items-start justify-between gap-4">
        <div>
          <h3 className="text-sm font-bold uppercase tracking-[0.28em] text-slate-100">
            Attack Severity Over Time
          </h3>
        </div>

        <div className="flex gap-4 text-[11px]">
          <span className="flex items-center gap-2 text-red-300">
            <span className="h-2.5 w-2.5 rounded-full bg-red-500" />
            High
          </span>

          <span className="flex items-center gap-2 text-orange-300">
            <span className="h-2.5 w-2.5 rounded-full bg-orange-500" />
            Medium
          </span>

          <span className="flex items-center gap-2 text-sky-300">
            <span className="h-2.5 w-2.5 rounded-full bg-sky-500" />
            Low
          </span>
        </div>
      </div>

      <div className="h-[185px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={chartData}
            margin={{ top: 8, right: 8, left: -18, bottom: 0 }}
            barCategoryGap="28%"
          >
            <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />

            <XAxis
              dataKey="time"
              tick={{ fill: "#94a3b8", fontSize: 10 }}
              axisLine={{ stroke: "#334155" }}
              tickLine={false}
              interval={2}
            />

            <YAxis
              domain={[0, 100]}
              tick={{ fill: "#94a3b8", fontSize: 10 }}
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
              labelStyle={{ color: "#fca5a5" }}
            />

            <Bar
              dataKey="low"
              stackId="severity"
              fill="#0ea5e9"
              name="Low"
              radius={[0, 0, 2, 2]}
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
              radius={[2, 2, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}

export default CompactAttackSeverityChart
