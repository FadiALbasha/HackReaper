const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || ""

const DEFAULT_TIMEOUT_MS = 10000
const DEFAULT_PER_PAGE = 100
const MAX_PAGES = 50

function buildQuery(params = {}) {
  const query = new URLSearchParams()

  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === "") return
    query.set(key, value)
  })

  const queryString = query.toString()
  return queryString ? `?${queryString}` : ""
}

async function fetchJson(path, options = {}) {
  const controller = new AbortController()
  const timeout = window.setTimeout(
    () => controller.abort(),
    options.timeoutMs || DEFAULT_TIMEOUT_MS
  )

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      method: options.method || "GET",
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
      body: options.body ? JSON.stringify(options.body) : undefined,
      signal: controller.signal,
    })

    if (!response.ok) {
      const message = await response.text().catch(() => "")
      throw new Error(
        `API request failed: ${response.status} ${response.statusText} ${message}`
      )
    }

    return await response.json()
  } finally {
    window.clearTimeout(timeout)
  }
}

function extractItems(data) {
  if (Array.isArray(data)) return data
  return data.items || data.events || data.groups || data.results || []
}

async function fetchPaginated(path, filters = {}) {
  let page = 1
  let allItems = []
  let hasNext = true

  while (hasNext && page <= MAX_PAGES) {
    const data = await fetchJson(
      `${path}${buildQuery({
        ...filters,
        page,
        per_page: filters.per_page || DEFAULT_PER_PAGE,
      })}`
    )

    allItems = [...allItems, ...extractItems(data)]

    hasNext = Boolean(data.has_next)
    page += 1
  }

  return allItems
}

function normalizeConfidence(value) {
  const number = Number(value || 0)
  if (number <= 1) return Math.round(number * 100)
  return Math.round(number)
}

function normalizeSeverity(value) {
  if (typeof value === "number") {
    if (value >= 5) return "Critical"
    if (value >= 4) return "High"
    if (value >= 3) return "Medium"
    return "Low"
  }

  const severity = String(value || "Low").toLowerCase()

  if (severity.includes("critical")) return "Critical"
  if (severity.includes("high")) return "High"
  if (severity.includes("medium")) return "Medium"
  if (severity.includes("low")) return "Low"

  return "Low"
}

function parseDate(value) {
  if (!value) return null
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? null : date
}

function formatTime(value) {
  const date = parseDate(value)
  if (!date) return "N/A"

  return date.toLocaleString("en-GB", {
    year: "numeric",
    month: "short",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  })
}

function safeString(value) {
  if (value === undefined || value === null) return ""
  if (typeof value === "string") return value

  try {
    return JSON.stringify(value, null, 2)
  } catch {
    return String(value)
  }
}

export function normalizeEvent(event = {}) {
  const raw = event.raw_event || event.raw || {}
  const rawPayload = raw.raw_payload || event.raw_payload || {}

  const timestamp =
    event.timestamp ||
    event.created_at ||
    event.received_at ||
    event.detected_at ||
    raw.timestamp ||
    new Date().toISOString()

  const attackType =
    event.attackType ||
    event.attack_type ||
    event.type ||
    event.classification ||
    raw.attack_type ||
    "Unknown"

  const payload =
    event.payload ||
    event.raw_payload ||
    rawPayload.body ||
    rawPayload.command ||
    rawPayload.payload ||
    ""

  const riskScore =
    Number(event.riskScore || event.risk_score || raw.risk_score || 0) || 0

  const sourceIp =
    event.sourceIp ||
    event.source_ip ||
    event.src_ip ||
    event.attacker_ip ||
    raw.source_ip ||
    rawPayload.source_ip ||
    "Unknown"

  const targetIp =
    event.targetIp ||
    event.target_ip ||
    event.destination_ip ||
    event.dest_ip ||
    raw.destination_ip ||
    rawPayload.destination_ip ||
    null

  const honeypot =
    event.honeypot ||
    event.honeypot_name ||
    event.honeypot_key ||
    event.sensor ||
    event.target_honeypot ||
    raw.honeypot_id ||
    rawPayload.target_service ||
    "Unknown"

  const target =
    event.target ||
    event.endpoint ||
    event.path ||
    event.url_path ||
    rawPayload.path ||
    targetIp ||
    honeypot ||
    "Unknown"

  return {
    id:
      event.id ||
      event.event_id ||
      event.event_uuid ||
      event.uuid ||
      crypto.randomUUID(),

    groupId:
      event.groupId ||
      event.group_id ||
      event.alert_group_id ||
      raw.alert_group_id ||
      null,

    sourceIp,
    targetIp,
    target,
    honeypot,

    type: attackType,
    attackType,

    severity: normalizeSeverity(event.severity || raw.severity),
    confidence: normalizeConfidence(event.confidence || raw.confidence),

    riskScore,
    risk_score: riskScore,

    timestamp,
    createdAt: timestamp,
    receivedAt: event.received_at || null,
    time: formatTime(timestamp),
    displayTime: formatTime(timestamp),

    method: event.method || rawPayload.method || null,
    path: event.path || rawPayload.path || null,
    protocol: event.protocol || raw.protocol || null,
    destinationPort:
      event.destination_port || raw.destination_port || rawPayload.destination_port || null,

    payload,
    payloadPreview: payload,
    rawEvent: safeString(event.rawEvent || event.raw_event || event.raw || raw),
    raw_event: event.raw_event || event.raw || raw,
  }
}

export function normalizeGroup(group = {}) {
  const events = Array.isArray(group.events)
    ? group.events.map(normalizeEvent)
    : []

  const maxRisk =
    Number(
      group.maxRisk ||
        group.max_risk ||
        group.max_risk_score ||
        group.risk_score ||
        0
    ) || Math.max(0, ...events.map((event) => Number(event.riskScore || 0)))

  const groupId =
    group.groupId ||
    group.group_id ||
    group.id ||
    group.alert_group_id ||
    crypto.randomUUID()

  const sourceIp =
    group.sourceIp ||
    group.source_ip ||
    group.src_ip ||
    group.attacker_ip ||
    events[0]?.sourceIp ||
    "Unknown"

  const attackTypes =
    group.attackTypes ||
    group.attack_types ||
    [...new Set(events.map((event) => event.attackType).filter(Boolean))]

  const targetedHoneypots =
    group.targetedHoneypots ||
    group.targeted_honeypots ||
    [...new Set(events.map((event) => event.honeypot).filter(Boolean))]

  const firstSeen =
    group.firstSeen ||
    group.first_seen ||
    group.startTime ||
    group.start_time ||
    events[0]?.timestamp ||
    null

  const lastSeen =
    group.lastSeen ||
    group.last_seen ||
    group.endTime ||
    group.end_time ||
    events.at(-1)?.timestamp ||
    null

  return {
    id: group.id || groupId,
    groupId,
    sourceIp,

    classification:
      group.classification ||
      normalizeSeverity(group.severity || group.max_severity || maxRisk),

    severity: normalizeSeverity(group.severity || group.classification || maxRisk),

    maxRisk,
    max_risk_score: maxRisk,
    riskScore: maxRisk,

    totalEvents:
      Number(group.totalEvents || group.total_events || group.event_count) ||
      events.length,

    firstSeen,
    lastSeen,
    startTime: firstSeen,
    endTime: lastSeen,

    createdAt: group.created_at || firstSeen,
    updatedAt: group.updated_at || lastSeen,

    time: formatTime(lastSeen || firstSeen),
    displayTime: formatTime(lastSeen || firstSeen),

    activityWindow:
      firstSeen && lastSeen
        ? `${formatTime(firstSeen)} → ${formatTime(lastSeen)}`
        : "N/A",

    attackTypes,
    targetedHoneypots,
    events,
  }
}

export async function getHealth() {
  return fetchJson("/api/health")
}

export async function getEvents(filters = {}) {
  const events = await fetchPaginated("/api/events", filters)
  return events.map(normalizeEvent)
}

export async function getAlertGroups(filters = {}) {
  const groups = await fetchPaginated("/api/alerts/groups", filters)
  return groups.map(normalizeGroup)
}

export async function getAnalytics(filters = {}) {
  return fetchJson(`/api/analytics${buildQuery(filters)}`)
}

export async function refreshDashboardData(filters = {}) {
  const [events, groups] = await Promise.all([
    getEvents(filters),
    getAlertGroups(filters),
  ])

  return {
    events,
    groups,
  }
}

export const apiConfig = {
  API_BASE_URL,
}
