function toTitleLabel(value) {
  if (!value) return "Unknown"

  return String(value)
    .toLowerCase()
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ")
}

function severityToLabel(severity) {
  if (typeof severity === "string") {
    return toTitleLabel(severity)
  }

  if (severity >= 5) return "Critical"
  if (severity >= 4) return "High"
  if (severity >= 3) return "Medium"
  if (severity >= 2) return "Low"

  return "Info"
}

function formatTime(value) {
  if (!value) return "Unknown"

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {
    return String(value)
  }

  return date.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  })
}

function uniqueValues(values) {
  return [...new Set(values.filter(Boolean))]
}

export function mapBackendEvent(event) {
  return {
    id: event.id || event.event_uuid,
    time: formatTime(event.created_at),
    attackType: toTitleLabel(event.attack_type),
    honeypot: event.honeypot_key || "Unknown Honeypot",
    destinationPort: event.destination_port || "unknown",
    protocol: event.protocol || event.sensor_type || "unknown",
    riskScore: event.risk_score ?? event.severity ?? 0,
    severity: severityToLabel(event.severity),
    payloadPreview: event.payload || event.path || "No payload preview",
    sourceIp: event.source_ip || "unknown",
    confidence: event.confidence,
    method: event.method,
    path: event.path,
    userAgent: event.user_agent,
    eventStyle: event.event_style,
    rawEvent: event.raw_event,
  }
}

export function mapBackendAlertGroup(group) {
  const events = Array.isArray(group.events)
    ? group.events.map(mapBackendEvent)
    : []

  const targetedHoneypots = uniqueValues(
    events.map((event) => event.honeypot)
  )

  const attackTypes = uniqueValues(
    events.map((event) => event.attackType)
  )

  return {
    id: group.id,
    groupId: group.group_id || `GROUP-${group.id}`,
    sourceIp: group.source_ip || events[0]?.sourceIp || "unknown",
    classification: group.classification || "UNKNOWN",
    totalEvents: group.total_events ?? events.length,
    maxRiskScore: group.max_risk_score ?? Math.max(0, ...events.map((event) => event.riskScore || 0)),
    firstSeen: formatTime(group.first_seen || events[0]?.created_at),
    lastSeen: formatTime(group.last_seen || group.updated_at),
    targetedHoneypots,
    attackTypes,
    events,
    rawGroup: group,
  }
}

export function mapBackendSummary(summary) {
  return [
    {
      label: "Total Attack Groups",
      value: String(summary.total_alert_groups ?? 0),
      change: "Live",
      status: "Grouped campaigns",
      tone: "cyan",
    },
    {
      label: "High Risk Groups",
      value: String(summary.high_risk_groups ?? 0),
      change: "Live",
      status: "Needs review",
      tone: "red",
    },
    {
      label: "Unique Source IPs",
      value: String(summary.unique_source_ips ?? 0),
      change: "Live",
      status: "Inside trap network",
      tone: "emerald",
    },
    {
      label: "Active Honeypots",
      value: String(summary.active_honeypots ?? 0),
      change: "Live",
      status: "Detected sensors",
      tone: "violet",
    },
  ]
}

export function mapBackendAttackTypes(summary) {
  const rows = summary.by_attack_type || []

  return rows.map((row) => ({
    name: toTitleLabel(row.attack_type),
    value: row.count,
  }))
}

export function mapBackendLatestEvents(summary) {
  const rows = summary.latest_events || []

  return rows.map((event) => ({
    id: event.id || event.event_uuid,
    type: toTitleLabel(event.attack_type),
    severity: severityToLabel(event.severity),
    sourceIp: event.source_ip || "unknown",
    country: event.country || "Internal Trap Network",
    target: event.path || `${event.honeypot_key}:${event.destination_port || ""}`,
    confidence: event.confidence || 0,
    time: formatTime(event.created_at),
  }))
}
