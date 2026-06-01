import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"

function CompactAttackActivityTrend({ data = [] }) {
  const chartData = data.slice(-24)

  const totalAttacks = chartData.reduce(
    (sum, item) => sum + Number(item.attacks || 0),
    0
  )

  return (
    <section className="h-[250px] overflow-hidden rounded-2xl border border-slate-800 bg-slate-900/70 p-5">
      <div className="mb-4 flex items-start justify-between gap-4">
        <div>
          <h3 className="text-sm font-bold uppercase tracking-[0.28em] text-slate-100">
            Attack Activity
          </h3>
        </div>

        <div className="text-right">
          <p className="text-xl font-bold text-red-300">
            {totalAttacks.toLocaleString()}
          </p>
          <p className="text-[11px] uppercase tracking-[0.18em] text-slate-500">
            Total Attacks
          </p>
        </div>
      </div>

      <div className="h-[160px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={chartData}
            margin={{ top: 8, right: 8, left: -28, bottom: 0 }}
          >
            <defs>
              <linearGradient
                id="overviewAttackActivityGradient"
                x1="0"
                y1="0"
                x2="0"
                y2="1"
              >
                <stop offset="5%" stopColor="#ef4444" stopOpacity={0.5} />
                <stop offset="95%" stopColor="#ef4444" stopOpacity={0.03} />
              </linearGradient>
            </defs>

            <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />

            <XAxis
              dataKey="time"
              tick={{ fill: "#94a3b8", fontSize: 10 }}
              axisLine={{ stroke: "#334155" }}
              tickLine={false}
            />

            <YAxis
              hide
              domain={[0, "dataMax + 10"]}
            />

            <Tooltip
              contentStyle={{
                background: "#020617",
                border: "1px solid #334155",
                borderRadius: "12px",
                color: "#e2e8f0",
              }}
              labelStyle={{ color: "#fca5a5" }}
            />

            <Area
              type="monotone"
              dataKey="attacks"
              stroke="#ef4444"
              fill="url(#overviewAttackActivityGradient)"
              strokeWidth={2}
              name="Attacks"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}

export default CompactAttackActivityTrend
