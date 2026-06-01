import { useEffect, useMemo, useState } from "react"
import AppShell from "./components/AppShell"
import GroupDetailsModal from "./components/GroupDetailsModal"
import IncidentDetailsModal from "./components/IncidentDetailsModal"
import OtherUnknownModal from "./components/OtherUnknownModal"
import OverviewPage from "./pages/OverviewPage"
import IncidentsPage from "./pages/IncidentsPage"
import AnalyticsPage from "./pages/AnalyticsPage"
import HoneynetPage from "./pages/HoneynetPage"
import { refreshDashboardData } from "./services/api"
import {
  trafficTrend as mockTrafficTrend,
  attackVectorData as mockAttackVectorData,
  severityOverTime as mockSeverityOverTime,
  recentIncidents as mockRecentIncidents,
  alertGroups as mockAlertGroups,
} from "./data/mockDashboard"

const DATA_MODE = import.meta.env.VITE_DATA_MODE || "mock"

const pageInfo = {
  overview: {
    title: "Operations Overview",
    description:
      "High-level monitoring view for live honeypot activity, attack trends, recent incidents, and grouped campaigns.",
  },
  incidents: {
    title: "Incidents & Attack Groups",
    description:
      "Detailed security events and aggregated attack campaigns generated from honeypot sensor activity.",
  },
  analytics: {
    title: "Threat Analytics",
    description:
      "Statistical analysis of attack volume, high-risk anomalies, and attack vector distribution.",
  },
  honeynet: {
    title: "Live Honeynet",
    description:
      "Interactive visualization of attacker movement across internal honeypot nodes.",
  },
}

function getEventDate(event) {
  const value =
    event.timestamp || event.created_at || event.received_at || event.detected_at

  const date = value ? new Date(value) : null
  return date && !Number.isNaN(date.getTime()) ? date : null
}

function formatHour(date) {
  return date.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
  })
}

function getSeverity(event) {
  const severity = String(event.severity || "").toLowerCase()

  if (severity.includes("critical")) return "high"
  if (severity.includes("high")) return "high"
  if (severity.includes("medium")) return "medium"
  if (severity.includes("low")) return "low"

  const riskScore = Number(event.riskScore || event.risk_score || 0)
  if (riskScore >= 100) return "high"
  if (riskScore >= 60) return "medium"

  return "low"
}

function normalizeAttackVectorName(event) {
  const raw = String(
    event.attackType ||
      event.attack_type ||
      event.type ||
      event.classification ||
      ""
  ).toLowerCase()

  if (raw.includes("sql")) return "SQL Injection"
  if (raw.includes("xss")) return "XSS"
  if (raw.includes("brute") || raw.includes("credential")) return "Brute Force"
  if (
    raw.includes("scan") ||
    raw.includes("recon") ||
    raw.includes("enumeration")
  ) {
    return "Recon Scan"
  }

  return "Other / Unknown"
}

function buildHourlyBuckets(events = [], timeRange = "24") {
  const hours = Math.max(1, Number(timeRange) || 24)

  const dates = events.map(getEventDate).filter(Boolean)
  const end =
    dates.length > 0
      ? new Date(Math.max(...dates.map((date) => date.getTime())))
      : new Date()

  end.setMinutes(0, 0, 0)

  const buckets = Array.from({ length: hours }, (_, index) => {
    const date = new Date(end)
    date.setHours(end.getHours() - (hours - 1 - index))

    return {
      key: date.toISOString().slice(0, 13),
      time: formatHour(date),
      attacks: 0,
      anomalies: 0,
      low: 0,
      medium: 0,
      high: 0,
    }
  })

  const bucketMap = new Map(buckets.map((bucket) => [bucket.key, bucket]))

  events.forEach((event) => {
    const date = getEventDate(event)
    if (!date) return

    const key = date.toISOString().slice(0, 13)
    const bucket = bucketMap.get(key)
    if (!bucket) return

    bucket.attacks += 1

    const severity = getSeverity(event)
    bucket[severity] += 1

    if (severity === "high") {
      bucket.anomalies += 1
    }
  })

  return buckets
}

function buildTrafficTrend(events = [], timeRange = "24") {
  return buildHourlyBuckets(events, timeRange).map((bucket) => ({
    time: bucket.time,
    attacks: bucket.attacks,
    anomalies: bucket.anomalies,
  }))
}

function buildSeverityOverTime(events = [], timeRange = "24") {
  return buildHourlyBuckets(events, timeRange).map((bucket) => ({
    time: bucket.time,
    low: bucket.low,
    medium: bucket.medium,
    high: bucket.high,
  }))
}

function buildAttackVectorData(events = [], groups = []) {
  const counts = {
    "SQL Injection": 0,
    XSS: 0,
    "Brute Force": 0,
    "Recon Scan": 0,
    "Other / Unknown": 0,
  }

  events.forEach((event) => {
    counts[normalizeAttackVectorName(event)] += 1
  })

  if (events.length === 0) {
    groups.forEach((group) => {
      const groupAttackTypes = group.attackTypes || group.attack_types || []

      groupAttackTypes.forEach((attackType) => {
        counts[
          normalizeAttackVectorName({
            attackType,
          })
        ] += Number(group.totalEvents || group.total_events || 1)
      })
    })
  }

  return Object.entries(counts).map(([name, value]) => ({
    name,
    value,
  }))
}

function App() {
  const [activePage, setActivePage] = useState("overview")
  const [selectedGroup, setSelectedGroup] = useState(null)
  const [selectedIncident, setSelectedIncident] = useState(null)
  const [otherUnknownEvents, setOtherUnknownEvents] = useState(null)

  const [timeRange, setTimeRange] = useState("168")
  const [severity, setSeverity] = useState("ALL")
  const [sourceQuery, setSourceQuery] = useState("")
  const [lastRefresh, setLastRefresh] = useState(new Date())

  const [dashboardData, setDashboardData] = useState({
    recentIncidents: DATA_MODE === "api" ? [] : mockRecentIncidents,
    alertGroups: DATA_MODE === "api" ? [] : mockAlertGroups,
  })

  async function loadDashboardData() {
    if (DATA_MODE !== "api") {
      setDashboardData({
        recentIncidents: mockRecentIncidents,
        alertGroups: mockAlertGroups,
      })
      setLastRefresh(new Date())
      return
    }

    try {
      const data = await refreshDashboardData({
        last_hours: timeRange,
        classification: severity === "ALL" ? "" : severity,
        source_ip: sourceQuery,
      })

      setDashboardData({
        recentIncidents: data.events || [],
        alertGroups: data.groups || [],
      })
    } catch (error) {
      console.warn("Backend API unavailable. Showing empty dashboard.", error)

      setDashboardData({
        recentIncidents: [],
        alertGroups: [],
      })
    } finally {
      setLastRefresh(new Date())
    }
  }

  useEffect(() => {
    loadDashboardData()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const filteredGroups = useMemo(() => {
    return dashboardData.alertGroups.filter((group) => {
      const groupSeverity = String(
        group.classification || group.severity || ""
      ).toUpperCase()

      const matchesSeverity =
        severity === "ALL" || groupSeverity === severity

      const matchesSource =
        sourceQuery.trim() === "" ||
        String(group.sourceIp || "").includes(sourceQuery.trim())

      return matchesSeverity && matchesSource
    })
  }, [dashboardData.alertGroups, severity, sourceQuery])

  const filteredIncidents = useMemo(() => {
    return dashboardData.recentIncidents.filter((incident) => {
      const matchesSeverity =
        severity === "ALL" ||
        String(incident.severity).toUpperCase() === severity

      const matchesSource =
        sourceQuery.trim() === "" ||
        String(incident.sourceIp || "").includes(sourceQuery.trim())

      return matchesSeverity && matchesSource
    })
  }, [dashboardData.recentIncidents, severity, sourceQuery])

  const trafficTrend = useMemo(() => {
    return DATA_MODE === "api"
      ? buildTrafficTrend(filteredIncidents, timeRange)
      : mockTrafficTrend
  }, [filteredIncidents, timeRange])

  const attackVectorData = useMemo(() => {
    return DATA_MODE === "api"
      ? buildAttackVectorData(filteredIncidents, filteredGroups)
      : mockAttackVectorData
  }, [filteredIncidents, filteredGroups])

  const severityOverTime = useMemo(() => {
    return DATA_MODE === "api"
      ? buildSeverityOverTime(filteredIncidents, timeRange)
      : mockSeverityOverTime
  }, [filteredIncidents, timeRange])

  function handleRefresh() {
    loadDashboardData()
  }

  const filters = {
    timeRange,
    severity,
    sourceQuery,
  }

  const onFiltersChange = {
    setTimeRange,
    setSeverity,
    setSourceQuery,
  }

  const currentPage = pageInfo[activePage]

  return (
    <>
      <AppShell
        activePage={activePage}
        onPageChange={setActivePage}
        pageTitle={currentPage.title}
        pageDescription={currentPage.description}
        lastRefresh={lastRefresh}
        showHeader={activePage !== "overview"}
      >
        {activePage === "overview" && (
          <OverviewPage
            trafficTrend={trafficTrend}
            attackVectorData={attackVectorData}
            severityOverTime={severityOverTime}
            filteredIncidents={filteredIncidents}
            filteredGroups={filteredGroups}
            onSelectIncident={setSelectedIncident}
            onOpenOtherDetails={setOtherUnknownEvents}
          />
        )}

        {activePage === "incidents" && (
          <IncidentsPage
            filteredIncidents={filteredIncidents}
            filteredGroups={filteredGroups}
            filters={filters}
            onFiltersChange={onFiltersChange}
            onRefresh={handleRefresh}
            onSelectGroup={setSelectedGroup}
            onSelectIncident={setSelectedIncident}
          />
        )}

        {activePage === "analytics" && (
          <AnalyticsPage
            trafficTrend={trafficTrend}
            attackVectorData={attackVectorData}
            severityOverTime={severityOverTime}
            filteredGroups={filteredGroups}
            filters={filters}
            onFiltersChange={onFiltersChange}
            onRefresh={handleRefresh}
            timeRange={timeRange}
            onOpenOtherDetails={setOtherUnknownEvents}
          />
        )}

        {activePage === "honeynet" && <HoneynetPage />}
      </AppShell>

      <GroupDetailsModal
        group={selectedGroup}
        onClose={() => setSelectedGroup(null)}
      />

      <IncidentDetailsModal
        incident={selectedIncident}
        onClose={() => setSelectedIncident(null)}
      />

      <OtherUnknownModal
        events={otherUnknownEvents}
        onClose={() => setOtherUnknownEvents(null)}
      />
    </>
  )
}

export default App
