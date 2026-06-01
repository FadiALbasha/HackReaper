import { buildQuery, fetchJson } from "./client"

export function getDashboardSummary({ lastHours = 24 } = {}) {
  return fetchJson(`/api/stats/summary${buildQuery({ last_hours: lastHours })}`)
}

export function getTrafficTrends({ hours = 24 } = {}) {
  return fetchJson(`/api/stats/trends${buildQuery({ hours })}`)
}

export function getAlertGroups({
  page = 1,
  perPage = 25,
  sourceIp = "",
  classification = "",
} = {}) {
  return fetchJson(
    `/api/alerts/groups${buildQuery({
      page,
      per_page: perPage,
      source_ip: sourceIp,
      classification,
    })}`
  )
}

export function getAlertGroupDetails(groupId) {
  return fetchJson(`/api/alerts/groups/${groupId}`)
}

export function getHoneypots() {
  return fetchJson("/api/honeypots")
}

export function createEventStream() {
  return new EventSource(
    `${import.meta.env.VITE_API_BASE_URL || ""}/api/events/stream`
  )
}
