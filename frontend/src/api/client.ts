type Body = Record<string, unknown> | null

export class ApiError extends Error {
  readonly status: number
  readonly body: Body

  constructor(status: number, body: Body) {
    super(describe(status, body))
    this.status = status
    this.body = body
  }

  fieldError(field: string): string | undefined {
    const value = this.body?.[field]
    return Array.isArray(value) ? value.join(' ') : undefined
  }
}

function describe(status: number, body: Body): string {
  if (typeof body?.detail === 'string') return body.detail
  if (status === 0) return 'Could not reach the server.'
  if (status === 400 && body) return 'Please check the highlighted fields.'
  return `Request failed (${status}).`
}

export function toApiError(error: unknown): ApiError {
  return error instanceof ApiError ? error : new ApiError(0, null)
}

function readCookie(name: string): string {
  const prefix = `${name}=`
  const part = document.cookie.split('; ').find((p) => p.startsWith(prefix))
  return part ? decodeURIComponent(part.slice(prefix.length)) : ''
}

export async function api<T>(
  method: 'GET' | 'POST' | 'PUT',
  path: string,
  body?: unknown,
): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' }
  const init: RequestInit = { method, headers }
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    init.body = JSON.stringify(body)
  }
  if (method !== 'GET') headers['X-CSRFToken'] = readCookie('csrftoken')

  const response = await fetch(`/api${path}`, init)
  const data: Body = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(response.status, data)
  return data as T
}
