import { useEffect, useState } from "react"
import { Activity, Clock, Crosshair, Server, ShieldCheck, ShieldAlert } from "lucide-react"
import LiveAttackMap from "../components/LiveAttackMap"

const honeypotNodes = [
  {
    id: "honeypot-1",
    label: "Honeypot 1",
    name: "Web Honeypot",
    ip: "172.20.0.3",
    service: "WEB / HTTP sensor",
    lastAttack: "SQL Injection",
    risk: "High",
  },
  {
    id: "honeypot-2",
    label: "Honeypot 2",
    name: "SSH Honeypot",
    ip: "172.20.0.4",
    service: "SSH sensor",
    lastAttack: "Brute Force",
    risk: "High",
  },
  {
    id: "honeypot-3",
    label: "Honeypot 3",
    name: "Network Sensor",
    ip: "172.20.0.5",
    service: "Network sensor",
    lastAttack: "Recon Scan",
    risk: "Medium",
  },
]

function StatusBadge({ active }) {
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-[10px] font-bold uppercase tracking-[0.18em] ${
        active
          ? "border-red-400/30 bg-red-400/10 text-red-300"
          : "border-cyan-400/25 bg-cyan-400/10 text-cyan-300"
      }`}
    >
      <span
        className={`h-2 w-2 rounded-full ${
          active
            ? "bg-red-400 shadow-[0_0_12px_rgba(248,113,113,0.9)]"
            : "bg-cyan-400 shadow-[0_0_12px_rgba(34,211,238,0.8)]"
        }`}
      />
      {active ? "Under Attack" : "Idle"}
    </span>
  )
}

function HoneypotCard({ node, active }) {
  return (
    <div
      className={`rounded-2xl border p-5 transition ${
        active
          ? "border-red-400/35 bg-red-400/10 shadow-[0_0_32px_rgba(248,113,113,0.13)]"
          : "border-slate-800 bg-slate-900/70"
      }`}
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-[11px] font-bold uppercase tracking-[0.28em] text-slate-500">
            {node.label}
          </p>

          <h3 className="mt-2 text-base font-bold text-slate-100">
            {node.name}
          </h3>

          <p className="mt-2 font-mono text-lg font-bold text-cyan-300">
            {node.ip}
          </p>
        </div>

        <div
          className={`rounded-xl border p-3 ${
            active
              ? "border-red-400/35 bg-red-400/10 text-red-300"
              : "border-cyan-400/25 bg-cyan-400/10 text-cyan-300"
          }`}
        >
          <Server size={22} />
        </div>
      </div>

      <div className="mt-5 grid gap-3 text-sm">
        <div className="flex items-center justify-between gap-3">
          <span className="text-slate-500">Service</span>
          <span className="text-right text-slate-300">{node.service}</span>
        </div>

        <div className="flex items-center justify-between gap-3">
          <span className="text-slate-500">Status</span>
          <StatusBadge active={active} />
        </div>

        <div className="flex items-center justify-between gap-3">
          <span className="text-slate-500">Last Attack</span>
          <span className={active ? "text-red-300" : "text-slate-500"}>
            {active ? node.lastAttack : "None"}
          </span>
        </div>

        <div className="flex items-center justify-between gap-3">
          <span className="text-slate-500">Risk Level</span>
          <span
            className={
              active
                ? node.risk === "High"
                  ? "text-red-300"
                  : "text-amber-300"
                : "text-cyan-300"
            }
          >
            {active ? node.risk : "Normal"}
          </span>
        </div>
      </div>
    </div>
  )
}

function CurrentAttackDetails({ activeTargetIds, attackerIp, lastAttackTime }) {
  const activeNodes = honeypotNodes.filter((node) =>
    activeTargetIds.includes(node.id)
  )

  const underAttack = activeNodes.length > 0
  const attackTypes = [...new Set(activeNodes.map((node) => node.lastAttack))]
  const severity = activeNodes.some((node) => node.risk === "High")
    ? "High"
    : "Medium"

  return (
    <div
      className={`rounded-2xl border p-5 ${
        underAttack
          ? "border-red-400/30 bg-red-400/10 shadow-[0_0_28px_rgba(248,113,113,0.12)]"
          : "border-slate-800 bg-slate-900/70"
      }`}
    >
      <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
        <div className="flex items-center gap-3">
          <div
            className={`rounded-xl border p-3 ${
              underAttack
                ? "border-red-400/30 bg-red-400/10 text-red-300"
                : "border-cyan-400/25 bg-cyan-400/10 text-cyan-300"
            }`}
          >
            <Crosshair size={22} />
          </div>

          <div>
            <p className="text-[11px] font-bold uppercase tracking-[0.28em] text-slate-500">
              Current Attack Details
            </p>
            <h3
              className={`mt-1 text-xl font-bold ${
                underAttack ? "text-red-300" : "text-slate-100"
              }`}
            >
              {underAttack ? "Active Attack Detected" : "No Active Attack"}
            </h3>
          </div>
        </div>

        <div className="grid gap-3 md:grid-cols-4 xl:min-w-[720px]">
          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="text-[11px] text-slate-500">Source IP</p>
            <p className="mt-1 truncate font-mono text-sm font-bold text-cyan-300">
              {underAttack ? attackerIp || "192.168.56.23" : "N/A"}
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="text-[11px] text-slate-500">Target</p>
            <p className="mt-1 truncate text-sm font-bold text-slate-100">
              {underAttack
                ? activeNodes.map((node) => node.label).join(", ")
                : "None"}
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="text-[11px] text-slate-500">Attack Type</p>
            <p
              className={`mt-1 truncate text-sm font-bold ${
                underAttack ? "text-red-300" : "text-slate-500"
              }`}
            >
              {underAttack ? attackTypes.join(", ") : "None"}
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3">
            <p className="flex items-center gap-1 text-[11px] text-slate-500">
              <Clock size={12} />
              Last Update
            </p>
            <p className="mt-1 font-mono text-sm font-bold text-slate-100">
              {underAttack ? lastAttackTime || "Now" : "None"}
            </p>
          </div>
        </div>
      </div>

      {underAttack && (
        <div className="mt-4 flex flex-wrap gap-2">
          <span
            className={`rounded-full border px-3 py-1 text-xs font-bold uppercase tracking-[0.16em] ${
              severity === "High"
                ? "border-red-400/30 bg-red-400/10 text-red-300"
                : "border-amber-400/30 bg-amber-400/10 text-amber-300"
            }`}
          >
            Severity: {severity}
          </span>

          <span className="rounded-full border border-cyan-400/25 bg-cyan-400/10 px-3 py-1 text-xs font-bold uppercase tracking-[0.16em] text-cyan-300">
            Active Targets: {activeNodes.length}
          </span>
        </div>
      )}
    </div>
  )
}

function HoneynetStatusStrip({ activeTargetIds }) {
  const activeCount = activeTargetIds.length
  const underAttack = activeCount > 0

  return (
    <div className="grid gap-4 md:grid-cols-3">
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="flex items-center gap-3">
          <ShieldCheck className="text-cyan-300" size={22} />
          <div>
            <p className="text-[11px] uppercase tracking-[0.22em] text-slate-500">
              Monitored Nodes
            </p>
            <p className="mt-1 text-2xl font-bold text-slate-100">3</p>
          </div>
        </div>
      </div>

      <div
        className={`rounded-2xl border p-4 ${
          underAttack
            ? "border-red-400/30 bg-red-400/10"
            : "border-slate-800 bg-slate-900/70"
        }`}
      >
        <div className="flex items-center gap-3">
          <Activity
            className={underAttack ? "text-red-300" : "text-cyan-300"}
            size={22}
          />
          <div>
            <p className="text-[11px] uppercase tracking-[0.22em] text-slate-500">
              Active Targets
            </p>
            <p
              className={`mt-1 text-2xl font-bold ${
                underAttack ? "text-red-300" : "text-slate-100"
              }`}
            >
              {activeCount}
            </p>
          </div>
        </div>
      </div>

      <div
        className={`rounded-2xl border p-4 ${
          underAttack
            ? "border-red-400/30 bg-red-400/10"
            : "border-slate-800 bg-slate-900/70"
        }`}
      >
        <div className="flex items-center gap-3">
          <ShieldAlert
            className={underAttack ? "text-red-300" : "text-cyan-300"}
            size={22}
          />
          <div>
            <p className="text-[11px] uppercase tracking-[0.22em] text-slate-500">
              Honeynet Status
            </p>
            <p
              className={`mt-1 text-xl font-bold ${
                underAttack ? "text-red-300" : "text-cyan-300"
              }`}
            >
              {underAttack ? "UNDER ATTACK" : "NORMAL"}
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

function HoneynetPage() {
  const [activeTargetIds, setActiveTargetIds] = useState([])
  const [attackerIp, setAttackerIp] = useState(null)
  const [lastAttackTime, setLastAttackTime] = useState(null)

  useEffect(() => {
    function handleAttack(event) {
      const targets = event.detail?.targets || []
      const sourceIp = event.detail?.attackerIp || "192.168.56.23"

      setActiveTargetIds((current) => [...new Set([...current, ...targets])])
      setAttackerIp(sourceIp)
      setLastAttackTime(
        new Date().toLocaleTimeString("en-GB", {
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
        })
      )
    }

    function handleClear() {
      setActiveTargetIds([])
      setAttackerIp(null)
      setLastAttackTime(null)
    }

    window.addEventListener("hackreaper-map-attack", handleAttack)
    window.addEventListener("hackreaper-map-clear", handleClear)

    return () => {
      window.removeEventListener("hackreaper-map-attack", handleAttack)
      window.removeEventListener("hackreaper-map-clear", handleClear)
    }
  }, [])

  return (
    <div className="space-y-6">
      <HoneynetStatusStrip activeTargetIds={activeTargetIds} />

      <div className="grid gap-4 xl:grid-cols-3">
        {honeypotNodes.map((node) => (
          <HoneypotCard
            key={node.id}
            node={node}
            active={activeTargetIds.includes(node.id)}
          />
        ))}
      </div>

      <CurrentAttackDetails
        activeTargetIds={activeTargetIds}
        attackerIp={attackerIp}
        lastAttackTime={lastAttackTime}
      />

      <LiveAttackMap demoMode />
    </div>
  )
}

export default HoneynetPage
