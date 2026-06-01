import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts"
import DashboardPanel from "./DashboardPanel"

const FIXED_ATTACK_TYPES = [
  "SQL Injection",
  "XSS",
  "Brute Force",
  "Recon Scan",
  "Other / Unknown",
]

const COLORS = {
  "SQL Injection": "#fb7185",
  XSS: "#f97316",
  "Brute Force": "#facc15",
  "Recon Scan": "#22d3ee",
  "Other / Unknown": "#94a3b8",
}

function normalizeAttackType(name) {
  const value = String(name || "Unknown")
    .toUpperCase()
    .replaceAll("-", "_")
    .replaceAll(" ", "_")

  if (value.includes("SQL") || value.includes("SQLI")) {
    return "SQL Injection"
  }

  if (value.includes("XSS") || value.includes("CROSS_SITE_SCRIPTING")) {
    return "XSS"
  }

  if (
    value.includes("BRUTE") ||
    value.includes("CREDENTIAL") ||
    value.includes("LOGIN_ATTEMPT") ||
    value.includes("PASSWORD")
  ) {
    return "Brute Force"
  }

  if (
    value.includes("RECON") ||
    value.includes("SCAN") ||
    value.includes("PORT_SWEEP") ||
    value.includes("PORTSCAN")
  ) {
    return "Recon Scan"
  }

  return "Other / Unknown"
}

function groupAttackTypes(data) {
  const grouped = {
    "SQL Injection": 0,
    XSS: 0,
    "Brute Force": 0,
    "Recon Scan": 0,
    "Other / Unknown": 0,
  }

  data.forEach((item) => {
    const normalizedName = normalizeAttackType(item.name)
    grouped[normalizedName] += Number(item.value || 0)
  })

  return FIXED_ATTACK_TYPES.map((name) => ({
    name,
    value: grouped[name],
  }))
}

function getOtherUnknownEvents(groups = []) {
  return groups.flatMap((group) => {
    const events = group.events || []

    return events
      .filter((event) => normalizeAttackType(event.attackType) === "Other / Unknown")
      .map((event) => ({
        ...event,
        groupId: group.groupId,
        sourceIp: group.sourceIp,
      }))
  })
}

function AttackVectorDonut({ data, groups = [], onOpenOtherDetails }) {
  const groupedData = groupAttackTypes(data)
  const total = groupedData.reduce((sum, item) => sum + item.value, 0)
  const otherEvents = getOtherUnknownEvents(groups)

  return (
    <DashboardPanel
      title="Attack Vector Distribution"
      subtitle="Main attack categories with other types grouped together"
      className="flex h-full min-h-[520px] flex-col"
    >
      <div className="flex justify-center">
        <div className="h-[220px] w-full max-w-[310px]">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={groupedData}
                dataKey="value"
                nameKey="name"
                innerRadius={74}
                outerRadius={108}
                paddingAngle={3}
                stroke="#020617"
                strokeWidth={4}
              >
                {groupedData.map((entry) => (
                  <Cell key={entry.name} fill={COLORS[entry.name]} />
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
        </div>
      </div>

      <div className="mt-4 grid flex-1 gap-3 sm:grid-cols-2">
        {groupedData.map((item) => {
          const percent = total > 0 ? Math.round((item.value / total) * 100) : 0
          const isOther = item.name === "Other / Unknown"

          return (
            <button
              key={item.name}
              type="button"
              onClick={() => isOther && onOpenOtherDetails(otherEvents)}
              className={`rounded-xl border border-slate-800 bg-slate-950/60 p-3 text-left transition ${
                isOther
                  ? "hover:border-cyan-400/40 hover:bg-slate-900/80 sm:col-span-2"
                  : "cursor-default"
              }`}
            >
              <div className="flex items-center gap-3">
                <span
                  className="h-3 w-3 rounded-full"
                  style={{ backgroundColor: COLORS[item.name] }}
                />

                <p className="text-sm font-semibold text-slate-200">
                  {item.name}
                </p>
              </div>

              <div className="mt-3 flex items-end justify-between gap-3">
                <div>
                  <p className="text-xl font-bold text-slate-100">
                    {percent}%
                  </p>
                  <p className="mt-1 text-[11px] text-slate-500">
                    distribution
                  </p>
                </div>

                <div className="text-right">
                  <p className="text-base font-bold text-cyan-300">
                    {item.value}
                  </p>
                  <p className="mt-1 text-[11px] text-slate-500">
                    events
                  </p>
                </div>
              </div>

              {isOther && (
                <p className="mt-2 text-[11px] text-slate-500">
                  Click for details
                </p>
              )}
            </button>
          )
        })}
      </div>
    </DashboardPanel>
  )
}

export default AttackVectorDonut
