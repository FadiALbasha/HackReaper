import { useEffect, useMemo, useState } from "react"
import { Activity, Server } from "lucide-react"
import DashboardPanel from "./DashboardPanel"
import hackerIcon from "../assets/live-map/hacker.png"
import liveMapBg from "../assets/live-map/live-map-bg.png"

const honeypots = [
  {
    id: "honeypot-1",
    label: "Honeypot 1",
    ip: "172.20.0.3",
    service: "WEB / HTTP",
    x: 79,
    y: 22,
    path: "M 150 240 C 340 120, 580 105, 790 115",
  },
  {
    id: "honeypot-2",
    label: "Honeypot 2",
    ip: "172.20.0.4",
    service: "SSH",
    x: 82,
    y: 50,
    path: "M 150 240 C 370 245, 580 245, 820 260",
  },
  {
    id: "honeypot-3",
    label: "Honeypot 3",
    ip: "172.20.0.5",
    service: "NETWORK SENSOR",
    x: 74,
    y: 76,
    path: "M 150 240 C 350 390, 530 440, 740 395",
  },
]

const defaultAttackerIp = "192.168.56.23"

function unique(values) {
  return [...new Set(values)]
}

function LiveAttackMap({ compact = false, demoMode = true }) {
  const [activeTargetIds, setActiveTargetIds] = useState([])
  const [attackerIp, setAttackerIp] = useState(null)

  const isUnderAttack = activeTargetIds.length > 0
  const packetRate = isUnderAttack ? activeTargetIds.length * 795 : 0

  const activeTargets = useMemo(
    () => honeypots.filter((node) => activeTargetIds.includes(node.id)),
    [activeTargetIds]
  )

  useEffect(() => {
    function handleAttack(event) {
      const targets = event.detail?.targets || []
      const sourceIp = event.detail?.attackerIp || defaultAttackerIp

      setAttackerIp(sourceIp)
      setActiveTargetIds((current) => unique([...current, ...targets]))
    }

    function handleClear() {
      setAttackerIp(null)
      setActiveTargetIds([])
    }

    window.addEventListener("hackreaper-map-attack", handleAttack)
    window.addEventListener("hackreaper-map-clear", handleClear)

    return () => {
      window.removeEventListener("hackreaper-map-attack", handleAttack)
      window.removeEventListener("hackreaper-map-clear", handleClear)
    }
  }, [])

  function triggerAttack(targets) {
    window.dispatchEvent(
      new CustomEvent("hackreaper-map-attack", {
        detail: { targets, attackerIp: defaultAttackerIp },
      })
    )
  }

  function clearAttacks() {
    window.dispatchEvent(new CustomEvent("hackreaper-map-clear"))
  }

  return (
    <DashboardPanel
      title="Live Honeynet Attack Map"
      subtitle={compact ? "" : "Real-time internal attack movement across honeypot nodes"}
      className={compact ? "min-h-[560px]" : "min-h-[670px]"}
    >
      <style>
        {`
          @keyframes hr-flow {
            from { stroke-dashoffset: 42; }
            to { stroke-dashoffset: 0; }
          }

          @keyframes hr-pulse-red {
            0%, 100% {
              box-shadow: 0 0 22px rgba(248, 113, 113, 0.45), 0 0 50px rgba(248, 113, 113, 0.18);
              transform: scale(1);
            }
            50% {
              box-shadow: 0 0 34px rgba(248, 113, 113, 0.9), 0 0 86px rgba(248, 113, 113, 0.35);
              transform: scale(1.05);
            }
          }

          @keyframes hr-pulse-blue {
            0%, 100% {
              box-shadow: 0 0 18px rgba(34, 211, 238, 0.32), 0 0 48px rgba(34, 211, 238, 0.12);
            }
            50% {
              box-shadow: 0 0 26px rgba(34, 211, 238, 0.55), 0 0 68px rgba(34, 211, 238, 0.2);
            }
          }

          @keyframes hr-ring {
            0% {
              opacity: 0.9;
              transform: scale(0.8);
            }
            100% {
              opacity: 0;
              transform: scale(1.85);
            }
          }

          @keyframes hr-alert {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.45; }
          }

          .hr-line-blue {
            stroke: rgba(34, 211, 238, 0.48);
            filter: drop-shadow(0 0 7px rgba(34, 211, 238, 0.4));
          }

          .hr-line-red {
            stroke: rgba(248, 113, 113, 0.98);
            filter: drop-shadow(0 0 10px rgba(248, 113, 113, 0.9));
            stroke-dasharray: 16 12;
            animation: hr-flow 0.9s linear infinite;
          }

          .hr-node-idle {
            animation: hr-pulse-blue 2.8s ease-in-out infinite;
          }

          .hr-node-attack {
            animation: hr-pulse-red 1.1s ease-in-out infinite;
          }

          .hr-grid-bg {
            background-image:
              linear-gradient(rgba(34, 211, 238, 0.07) 1px, transparent 1px),
              linear-gradient(90deg, rgba(34, 211, 238, 0.07) 1px, transparent 1px);
            background-size: 28px 28px;
          }
        `}
      </style>

      <div
        className={`relative ${
          compact ? "h-[500px]" : "h-[590px]"
        } overflow-hidden rounded-2xl border border-cyan-400/20 bg-slate-950/70`}
        style={{
          backgroundImage: `linear-gradient(rgba(2,6,23,0.34), rgba(2,6,23,0.62)), url(${liveMapBg})`,
          backgroundSize: "cover",
          backgroundPosition: "center",
        }}
      >
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_18%_46%,rgba(34,211,238,0.13),transparent_24rem),radial-gradient(circle_at_82%_38%,rgba(248,113,113,0.12),transparent_24rem)]" />

        <div className="absolute left-5 top-5 z-20 flex items-center gap-3">
          <span
            className={`h-2.5 w-2.5 rounded-full ${
              isUnderAttack
                ? "bg-red-400 shadow-[0_0_18px_rgba(248,113,113,0.9)]"
                : "bg-cyan-400 shadow-[0_0_18px_rgba(34,211,238,0.8)]"
            }`}
          />
          <span
            className={`text-xs font-bold uppercase tracking-[0.25em] ${
              isUnderAttack ? "text-red-300" : "text-cyan-300"
            }`}
            style={isUnderAttack ? { animation: "hr-alert 1s ease-in-out infinite" } : undefined}
          >
            {isUnderAttack ? "Under Attack" : "Normal"}
          </span>
        </div>

        <div className="absolute right-5 top-5 z-20 rounded-full border border-slate-700 bg-slate-950/70 px-3 py-1.5 text-xs text-slate-400">
          {isUnderAttack ? `${activeTargetIds.length} active target(s)` : "All nodes idle"}
        </div>

        <svg
          className="absolute inset-0 z-10 h-full w-full"
          viewBox="0 0 1000 520"
          preserveAspectRatio="none"
        >
          {honeypots.map((node) => {
            const attacked = activeTargetIds.includes(node.id)

            return (
              <path
                key={node.id}
                d={node.path}
                fill="none"
                strokeWidth={attacked ? 4 : 2}
                strokeLinecap="round"
                className={attacked ? "hr-line-red" : "hr-line-blue"}
                opacity={attacked ? 1 : 0.45}
              />
            )
          })}
        </svg>

        <div
          className="absolute z-30"
          style={{ left: "15%", top: "46%", transform: "translate(-50%, -50%)" }}
        >
          <div className="relative h-24 w-24">
            <div className="absolute -top-16 left-1/2 w-56 -translate-x-1/2 text-center">
              <p className="text-[11px] font-semibold uppercase tracking-[0.28em] text-slate-400">
                Attacker Source
              </p>

              {isUnderAttack && (
                <>
                  <p className="mt-2 font-mono text-base font-bold text-cyan-300">
                    {attackerIp}
                  </p>
                  <p className="mt-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-red-300">
                    Scanning / Exploiting
                  </p>
                </>
              )}
            </div>

            <div className="absolute inset-0 rounded-full border border-cyan-400/40" style={{ animation: "hr-ring 2.3s infinite" }} />
            <div className="absolute inset-0 rounded-full border border-cyan-400/25" style={{ animation: "hr-ring 2.3s infinite 0.7s" }} />

            <div className="absolute inset-0 flex items-center justify-center rounded-full border border-cyan-400/50 bg-cyan-400/10 shadow-[0_0_45px_rgba(34,211,238,0.25)]">
              <img
                src={hackerIcon}
                alt="Attacker source"
                className="h-20 w-20 object-contain opacity-95 mix-blend-screen drop-shadow-[0_0_16px_rgba(34,211,238,0.75)]"
                draggable="false"
              />
            </div>
          </div>
        </div>

        {honeypots.map((node) => {
          const attacked = activeTargetIds.includes(node.id)

          return (
            <div
              key={node.id}
              className="absolute z-30"
              style={{
                left: `${node.x}%`,
                top: `${node.y}%`,
                transform: "translate(-50%, -50%)",
              }}
            >
              <div
                className={`relative flex h-20 w-20 items-center justify-center rounded-full border ${
                  attacked
                    ? "border-red-400/70 bg-red-400/15 text-red-300 hr-node-attack"
                    : "border-cyan-400/50 bg-cyan-400/10 text-cyan-300 hr-node-idle"
                }`}
              >
                {attacked && (
                  <>
                    <div className="absolute inset-[-12px] rounded-full border border-red-400/40" style={{ animation: "hr-ring 1.3s infinite" }} />
                    <div className="absolute inset-[-22px] rounded-full border border-red-400/20" style={{ animation: "hr-ring 1.6s infinite 0.35s" }} />
                  </>
                )}

                <Server size={28} />
              </div>

              <div className="absolute left-24 top-1/2 w-44 -translate-y-1/2">
                <p className="text-xs font-bold uppercase tracking-[0.16em] text-slate-100">
                  {node.label}
                </p>
                <p className="mt-1 font-mono text-xs text-slate-400">
                  {node.ip}
                </p>
                <p
                  className={`mt-1 text-[11px] font-bold uppercase tracking-[0.18em] ${
                    attacked ? "text-red-300" : "text-cyan-300"
                  }`}
                >
                  {attacked ? "● Under Attack" : "● Idle"}
                </p>
                <p className="mt-1 text-[11px] text-slate-500">{node.service}</p>
              </div>
            </div>
          )
        })}

        <div className="absolute bottom-5 left-5 z-40 w-48 rounded-xl border border-slate-800 bg-slate-950/85 p-3">
          <div className="mb-2 flex items-center gap-2 text-[11px] uppercase tracking-[0.18em] text-slate-500">
            <Activity size={13} />
            Live Attack Flow
          </div>

          <div className="h-8 rounded-lg border border-slate-800 bg-slate-900/60 px-2 py-1">
            <svg viewBox="0 0 180 36" className="h-full w-full">
              <polyline
                points={
                  isUnderAttack
                    ? "0,25 18,20 36,23 54,12 72,18 90,8 108,16 126,10 144,18 162,7 180,13"
                    : "0,22 18,21 36,23 54,22 72,21 90,23 108,22 126,21 144,23 162,22 180,21"
                }
                fill="none"
                stroke={isUnderAttack ? "#f87171" : "#22d3ee"}
                strokeWidth="2"
              />
            </svg>
          </div>

          <div className="mt-2 flex items-end justify-between">
            <div>
              <p className="text-[11px] text-slate-500">Packets/s</p>
              <p className={`mt-1 text-lg font-bold ${isUnderAttack ? "text-red-300" : "text-cyan-300"}`}>
                {packetRate.toLocaleString()}
              </p>
            </div>

            <p className="text-[11px] text-slate-500">
              {isUnderAttack ? "active" : "idle"}
            </p>
          </div>
        </div>

        {demoMode && (
        <div className="absolute bottom-5 right-5 z-40 flex flex-wrap justify-end gap-2">
          <button
            type="button"
            className="rounded-lg border border-cyan-400/25 bg-cyan-400/10 px-3 py-2 text-xs text-cyan-300 transition hover:bg-cyan-400/20"
            onClick={() => triggerAttack(["honeypot-1"])}
          >
            H1
          </button>

          <button
            type="button"
            className="rounded-lg border border-cyan-400/25 bg-cyan-400/10 px-3 py-2 text-xs text-cyan-300 transition hover:bg-cyan-400/20"
            onClick={() => triggerAttack(["honeypot-2"])}
          >
            H2
          </button>

          <button
            type="button"
            className="rounded-lg border border-cyan-400/25 bg-cyan-400/10 px-3 py-2 text-xs text-cyan-300 transition hover:bg-cyan-400/20"
            onClick={() => triggerAttack(["honeypot-3"])}
          >
            H3
          </button>

          <button
            type="button"
            className="rounded-lg border border-red-400/30 bg-red-400/10 px-3 py-2 text-xs text-red-300 transition hover:bg-red-400/20"
            onClick={() => triggerAttack(["honeypot-1", "honeypot-2", "honeypot-3"])}
          >
            All
          </button>

          <button
            type="button"
            className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-slate-300 transition hover:border-slate-500"
            onClick={clearAttacks}
          >
            Clear
          </button>
        </div>

        )}

        {isUnderAttack && (
          <div className="absolute left-1/2 top-5 z-20 -translate-x-1/2 rounded-xl border border-red-400/30 bg-red-400/10 px-4 py-2 text-xs text-red-200 shadow-[0_0_24px_rgba(248,113,113,0.18)]">
            Active targets: {activeTargets.map((target) => target.label).join(", ")}
          </div>
        )}
      </div>
    </DashboardPanel>
  )
}

export default LiveAttackMap
