import { useState } from "react"
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts"
import DashboardPanel from "./DashboardPanel"

const intervalOptions = [
  { label: "1h", value: 1 },
  { label: "3h", value: 3 },
  { label: "6h", value: 6 },
  { label: "12h", value: 12 },
  { label: "24h", value: 24 },
]

function getHour(time) {
  return Number(String(time).split(":")[0])
}

function formatRange(startHour, interval) {
  if (interval === 1) {
    return `${String(startHour).padStart(2, "0")}:00`
  }

  if (interval === 24) {
    return "24h"
  }

  const endHour = startHour + interval - 1
  return `${String(startHour).padStart(2, "0")}-${String(endHour).padStart(2, "0")}`
}

function aggregateByInterval(data, interval) {
  const buckets = new Map()

  data.forEach((item) => {
    const hour = getHour(item.time)
    const bucketStart = Math.floor(hour / interval) * interval
    const key = formatRange(bucketStart, interval)

    if (!buckets.has(key)) {
      buckets.set(key, {
        time: key,
        attacks: 0,
        anomalies: 0,
      })
    }

    const bucket = buckets.get(key)
    bucket.attacks += item.attacks
    bucket.anomalies += item.anomalies
  })

  return [...buckets.values()]
}

function TrafficAnomalyChart({ data, timeRange = 24 }) {
  const selectedHours = Number(timeRange) || 24
  const visibleData = data.slice(-selectedHours)
  const [selectedInterval, setSelectedInterval] = useState(3)

  const chartData = aggregateByInterval(visibleData, selectedInterval)

  const totalAttacks = chartData.reduce((sum, item) => sum + item.attacks, 0)
  const totalAnomalies = chartData.reduce((sum, item) => sum + item.anomalies, 0)

  const peakPoint = chartData.reduce(
    (peak, item) => (item.attacks > peak.attacks ? item : peak),
    chartData[0]
  )

  const anomalyRate =
    totalAttacks > 0 ? Math.round((totalAnomalies / totalAttacks) * 100) : 0

  return (
    <DashboardPanel
      title="Attack Activity Trend"
      subtitle="Total attack events and high-risk anomalies over time"
      className="min-h-[520px]"
    >
      <div className="mb-4 rounded-xl border border-slate-800 bg-slate-950/50 p-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h3 className="text-lg font-semibold text-slate-100">
            Time Interval
          </h3>

          <div className="flex flex-col gap-2 sm:items-end">
            <div className="flex flex-nowrap gap-2 overflow-x-auto">
              {intervalOptions.map((option) => {
                const isActive = selectedInterval === option.value

                return (
                  <button
                    key={option.value}
                    type="button"
                    onClick={() => setSelectedInterval(option.value)}
                    className={`min-w-12 rounded-lg border px-3 py-1.5 text-xs font-semibold transition ${
                      isActive
                        ? "border-cyan-400/50 bg-cyan-400/15 text-cyan-300"
                        : "border-slate-700 bg-slate-900 text-slate-400 hover:border-cyan-400/30 hover:text-cyan-300"
                    }`}
                  >
                    {option.label}
                  </button>
                )
              })}
            </div>

            <p className="text-[11px] leading-relaxed text-slate-500">
              Controls how events are grouped on the X-axis.
            </p>
          </div>
        </div>
      </div>

      <div className="h-[260px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="attacksGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#22d3ee" stopOpacity={0.35} />
                <stop offset="95%" stopColor="#22d3ee" stopOpacity={0.02} />
              </linearGradient>

              <linearGradient id="anomaliesGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#fb7185" stopOpacity={0.45} />
                <stop offset="95%" stopColor="#fb7185" stopOpacity={0.02} />
              </linearGradient>
            </defs>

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
              contentStyle={{
                background: "#020617",
                border: "1px solid #334155",
                borderRadius: "12px",
                color: "#e2e8f0",
              }}
              labelStyle={{ color: "#67e8f9" }}
            />

            <Area
              type="monotone"
              dataKey="attacks"
              stroke="#22d3ee"
              fill="url(#attacksGradient)"
              strokeWidth={2}
              name="Total attack events"
            />

            <Area
              type="monotone"
              dataKey="anomalies"
              stroke="#fb7185"
              fill="url(#anomaliesGradient)"
              strokeWidth={2}
              name="High-risk anomalies"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          <p className="text-xs text-slate-500">Peak Activity</p>
          <p className="mt-2 text-2xl font-bold text-cyan-300">
            {peakPoint.attacks}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            highest point at {peakPoint.time}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          <p className="text-xs text-slate-500">High-Risk Events</p>
          <p className="mt-2 text-2xl font-bold text-red-300">
            {totalAnomalies}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            abnormal activity
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          <p className="text-xs text-slate-500">Total Events</p>
          <p className="mt-2 text-2xl font-bold text-slate-100">
            {totalAttacks}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            selected time window
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          <p className="text-xs text-slate-500">Anomaly Rate</p>
          <p className="mt-2 text-2xl font-bold text-amber-300">
            {anomalyRate}%
          </p>
          <p className="mt-1 text-xs text-slate-500">
            of total events
          </p>
        </div>
      </div>
    </DashboardPanel>
  )
}

export default TrafficAnomalyChart
