async function parseErrorDetail(res: Response, fallback: string): Promise<string> {
  try {
    const data = await res.json()
    if (data && typeof data.detail === 'string' && data.detail) {
      return data.detail
    }
    if (data && Array.isArray(data.detail)) {
      const msg = data.detail.find(
        (item: unknown) =>
          item &&
          typeof item === 'object' &&
          'msg' in item &&
          typeof (item as { msg: unknown }).msg === 'string' &&
          (item as { msg: string }).msg.trim(),
      ) as { msg: string } | undefined
      if (msg) return msg.msg
    }
  } catch {
    // ignore non-JSON error bodies
  }
  return fallback
}

async function handleResponse(res: Response): Promise<Response> {
  if (res.status === 401) {
    const detail = await parseErrorDetail(res, 'Unauthorized')
    if (window.location.pathname !== '/login') {
      window.location.href = '/login'
    }
    throw new Error(detail)
  }
  if (!res.ok) {
    throw new Error(await parseErrorDetail(res, `Request failed (${res.status})`))
  }
  return res
}

export async function apiGet<T>(url: string, signal?: AbortSignal): Promise<T> {
  const res = await handleResponse(
    await fetch(url, { credentials: 'same-origin', signal }),
  )
  return res.json() as Promise<T>
}

export async function apiPostJson<T>(url: string, body?: unknown): Promise<T> {
  const res = await handleResponse(
    await fetch(url, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    }),
  )
  return res.json() as Promise<T>
}

export async function apiDelete<T = void>(url: string): Promise<T> {
  const res = await handleResponse(
    await fetch(url, {
      method: 'DELETE',
      credentials: 'same-origin',
    }),
  )
  const text = await res.text()
  return (text ? JSON.parse(text) : undefined) as T
}

export async function apiPostForm<T = void>(
  url: string,
  data?: Record<string, string | string[] | File | Blob>,
): Promise<T> {
  const form = new FormData()
  if (data) {
    for (const [key, value] of Object.entries(data)) {
      if (Array.isArray(value)) {
        for (const item of value) {
          form.append(key, item)
        }
      } else {
        form.append(key, value)
      }
    }
  }
  const res = await handleResponse(
    await fetch(url, {
      method: 'POST',
      credentials: 'same-origin',
      body: form,
    }),
  )
  const text = await res.text()
  return (text ? JSON.parse(text) : undefined) as T
}
