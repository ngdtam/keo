export interface PlayerUser {
  id: number
  username: string
  display_name: string
  is_admin_listener: boolean
  created_at?: string
  disabled_at?: string | null
}

export interface PlayerTrack {
  track_uuid: string
  title: string
  artist: string
  album: string
  album_artist: string
  album_id: string
  artist_id: string
  track_number: number | null
  disc_number: number | null
  year: string
  genre: string
  duration: number | null
  cover_url: string
  stream_url: string
  starred: boolean
  position?: number
  starred_at?: string
  play_count?: number
  total_seconds?: number
}

export interface PlayerAlbum {
  album_id: string
  album: string
  artist: string
  artist_id: string
  album_type: string
  year: string
  genre: string
  cover_url: string
  track_count: number
}

export interface PlayerArtist {
  artist_id: string
  artist: string
  cover_url: string
  album_count: number
  track_count: number
}

export interface PlayerPlaylist {
  id: number
  name: string
  created_at: string
  updated_at: string
  track_count: number
  stored_count: number
}

export interface PlayerHistoryItem {
  id: number
  track_uuid: string
  canonical_track_uuid: string
  played_at: string
  seconds_played: number
  completed: boolean
  available: boolean
  track: PlayerTrack | null
}

export interface PlayerLyricsResponse {
  track_uuid: string
  lyrics: string
  synced: boolean
  source: string
}

export interface PlayerHomeResponse {
  recently_added: PlayerTrack[]
  random_albums: PlayerAlbum[]
  recently_played: PlayerTrack[]
}

export interface PlayerSearchResponse {
  query: string
  tracks: PlayerTrack[]
  albums: PlayerAlbum[]
  artists: PlayerArtist[]
}

export class PlayerAuthError extends Error {
  constructor(message = 'Listener login required') {
    super(message)
    this.name = 'PlayerAuthError'
  }
}

export class PlayerHttpError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'PlayerHttpError'
    this.status = status
  }
}

async function parseDetail(res: Response, fallback: string): Promise<string> {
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
    // ignore non-JSON body
  }
  return fallback
}

async function handle(res: Response): Promise<Response> {
  if (res.status === 401) {
    throw new PlayerAuthError(await parseDetail(res, 'Listener login required'))
  }
  if (!res.ok) {
    throw new PlayerHttpError(res.status, await parseDetail(res, `Request failed (${res.status})`))
  }
  return res
}

export async function playerGet<T>(url: string, signal?: AbortSignal): Promise<T> {
  const res = await handle(await fetch(url, { credentials: 'same-origin', signal }))
  return res.json() as Promise<T>
}

export async function playerPost<T>(url: string, body?: unknown): Promise<T> {
  const res = await handle(
    await fetch(url, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    }),
  )
  return res.json() as Promise<T>
}

export async function playerPatch<T>(url: string, body?: unknown): Promise<T> {
  const res = await handle(
    await fetch(url, {
      method: 'PATCH',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    }),
  )
  return res.json() as Promise<T>
}

export async function playerPut<T>(url: string, body?: unknown): Promise<T> {
  const res = await handle(
    await fetch(url, {
      method: 'PUT',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    }),
  )
  return res.json() as Promise<T>
}

export async function playerDelete<T = void>(url: string): Promise<T> {
  const res = await handle(
    await fetch(url, {
      method: 'DELETE',
      credentials: 'same-origin',
    }),
  )
  const text = await res.text()
  return (text ? JSON.parse(text) : undefined) as T
}
