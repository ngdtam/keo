export interface LrcLine {
  time: number
  text: string
}

const TIMESTAMP_RE = /\[(\d{1,2}):(\d{2})(?:\.(\d{1,3}))?\]/g
const OFFSET_RE = /^\[offset:\s*([+-]?\d+)\s*\]$/i
const HEADER_RE = /^\[(?:ar|ti|al|au|by|re|ve|length|offset):[^\]]*\]$/i

export function parseLrc(raw: string): LrcLine[] {
  if (!raw) return []
  const lines: LrcLine[] = []
  let offsetMs = 0
  for (const rawLine of raw.split(/\r?\n/)) {
    const trimmed = rawLine.trim()
    if (!trimmed) continue
    const offsetMatch = OFFSET_RE.exec(trimmed)
    if (offsetMatch) {
      const parsed = Number(offsetMatch[1])
      if (Number.isFinite(parsed)) offsetMs = parsed
      continue
    }
    if (HEADER_RE.test(trimmed)) continue
    TIMESTAMP_RE.lastIndex = 0
    const stamps: number[] = []
    let match: RegExpExecArray | null
    let lastEnd = 0
    while ((match = TIMESTAMP_RE.exec(trimmed)) !== null) {
      if (match.index !== lastEnd && stamps.length === 0) break
      const minutes = Number(match[1])
      const seconds = Number(match[2])
      const fracRaw = match[3] || '0'
      const frac = Number(fracRaw) / (fracRaw.length === 3 ? 1000 : fracRaw.length === 2 ? 100 : 10)
      stamps.push(minutes * 60 + seconds + frac)
      lastEnd = match.index + match[0].length
    }
    if (stamps.length === 0) continue
    const text = trimmed.slice(lastEnd).trim()
    for (const time of stamps) {
      lines.push({ time, text: text || '♪' })
    }
  }
  if (offsetMs !== 0) {
    const delta = offsetMs / 1000
    for (const line of lines) {
      line.time = Math.max(0, line.time - delta)
    }
  }
  lines.sort((a, b) => a.time - b.time)
  return lines
}

export function findActiveLineIndex(lines: LrcLine[], currentTime: number): number {
  if (lines.length === 0) return -1
  let low = 0
  let high = lines.length - 1
  let found = -1
  while (low <= high) {
    const mid = (low + high) >> 1
    if (lines[mid].time <= currentTime + 0.08) {
      found = mid
      low = mid + 1
    } else {
      high = mid - 1
    }
  }
  return found
}

export function formatTime(seconds: number | null | undefined): string {
  if (seconds === null || seconds === undefined || !Number.isFinite(seconds) || seconds < 0) {
    return '0:00'
  }
  const whole = Math.floor(seconds)
  const mins = Math.floor(whole / 60)
  const secs = whole % 60
  return `${mins}:${String(secs).padStart(2, '0')}`
}
