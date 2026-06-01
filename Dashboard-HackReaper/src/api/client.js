const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || ""

export function buildQuery(params = {}) {
  const query = new URLSearchParams()

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, value)
    }
  })

  const queryString = query.toString()
  return queryString ? `?${queryString}` : ""
}

export async function fetchJson(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      Accept: "application/json",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
    ...options,
  })

  if (!response.ok) {
    let errorBody = null

    try {
      errorBody = await response.json()
    } catch {
      errorBody = { message: response.statusText }
    }

    throw new Error(
      errorBody?.message || errorBody?.error || `Request failed with status ${response.status}`
    )
  }

  return response.json()
}
