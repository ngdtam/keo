import { computed, ref } from 'vue'
import { playerGet, playerPost, type PlayerLyricsResponse, type PlayerTrack } from '../player/api'

export type RepeatMode = 'off' | 'all' | 'one'

const VOLUME_STORAGE_KEY = 'keo_player_volume'
const DEFAULT_VOLUME = 0.8

const queue = ref<PlayerTrack[]>([])
const currentIndex = ref(-1)
const isPlaying = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const volume = ref(readSavedVolume())
const muted = ref(false)
const shuffle = ref(false)
const repeat = ref<RepeatMode>('off')
const loading = ref(false)
const audioError = ref('')
const lyrics = ref<PlayerLyricsResponse | null>(null)
const lyricsLoading = ref(false)
const fullscreenOpen = ref(false)
const lastHistoryAt = ref(0)

let audioEl: HTMLAudioElement | null = null
let activeLyricsUuid = ''
let playedTrackUuid = ''
let playSessionId = ''
let playedSeconds = 0
let lastTickTime = 0
let reportedCompleted = false
let reportedAtThreshold = false

function newPlaySessionId(): string {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID()
  }
  return `p-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`
}

function readSavedVolume(): number {
  if (typeof window === 'undefined') return DEFAULT_VOLUME
  const stored = localStorage.getItem(VOLUME_STORAGE_KEY)
  if (stored === null || stored.trim() === '') return DEFAULT_VOLUME
  const raw = Number(stored)
  if (Number.isFinite(raw) && raw >= 0 && raw <= 1) return raw
  return DEFAULT_VOLUME
}

const currentTrack = computed<PlayerTrack | null>(() => {
  if (currentIndex.value < 0 || currentIndex.value >= queue.value.length) return null
  return queue.value[currentIndex.value]
})

function sendHistoryReport(
  trackUuid: string,
  seconds: number,
  completed: boolean,
  clientPlayId = playSessionId,
) {
  const whole = Math.max(0, Math.floor(seconds))
  if (!trackUuid || (whole < 5 && !completed)) return
  playerPost('/api/player/history', {
    track_uuid: trackUuid,
    seconds_played: Math.max(whole, completed ? 1 : 5),
    completed,
    ...(clientPlayId ? { client_play_id: clientPlayId } : {}),
  })
    .then(() => {
      lastHistoryAt.value = Date.now()
    })
    .catch(() => undefined)
}

function flushHistory(completed = false) {
  if (!playedTrackUuid) return
  if (completed && reportedCompleted) return
  const shouldSend = completed || playedSeconds >= 5
  if (!shouldSend) return
  sendHistoryReport(playedTrackUuid, playedSeconds, completed)
  if (completed) {
    reportedCompleted = true
    reportedAtThreshold = true
  }
}

function resetPlayTracking(trackUuid: string) {
  playedTrackUuid = trackUuid
  playSessionId = trackUuid ? newPlaySessionId() : ''
  playedSeconds = 0
  lastTickTime = 0
  reportedCompleted = false
  reportedAtThreshold = false
}

function updateMediaSessionMetadata(track: PlayerTrack | null) {
  if (typeof navigator === 'undefined' || !('mediaSession' in navigator)) return
  if (!track || typeof MediaMetadata === 'undefined') {
    navigator.mediaSession.metadata = null
    return
  }
  const artwork: MediaImage[] = track.cover_url
    ? [{ src: new URL(track.cover_url, window.location.origin).href, sizes: '512x512' }]
    : []
  navigator.mediaSession.metadata = new MediaMetadata({
    title: track.title,
    artist: track.artist,
    album: track.album || '',
    artwork,
  })
}

function updateMediaSessionPosition() {
  if (typeof navigator === 'undefined' || !('mediaSession' in navigator)) return
  if (typeof navigator.mediaSession.setPositionState !== 'function') return
  const dur = duration.value
  if (!Number.isFinite(dur) || dur <= 0) return
  try {
    navigator.mediaSession.setPositionState({
      duration: dur,
      playbackRate: audioEl?.playbackRate || 1,
      position: Math.min(Math.max(0, currentTime.value), dur),
    })
  } catch {
    // ignore unsupported state errors
  }
}

function bindMediaSessionHandlers() {
  if (typeof navigator === 'undefined' || !('mediaSession' in navigator)) return
  const ms = navigator.mediaSession
  const safe = (action: MediaSessionAction, handler: MediaSessionActionHandler) => {
    try {
      ms.setActionHandler(action, handler)
    } catch {
      // action not supported by browser
    }
  }
  safe('play', () => {
    if (audioEl && currentTrack.value) {
      audioEl.play().catch(() => undefined)
    }
  })
  safe('pause', () => {
    audioEl?.pause()
  })
  safe('previoustrack', () => prev())
  safe('nexttrack', () => next())
  safe('seekto', (details) => {
    if (typeof details.seekTime === 'number') seek(details.seekTime)
  })
  safe('seekbackward', (details) => {
    seek(currentTime.value - (details.seekOffset || 10))
  })
  safe('seekforward', (details) => {
    seek(currentTime.value + (details.seekOffset || 10))
  })
}

function ensureAudio(): HTMLAudioElement {
  if (audioEl) return audioEl
  const el = new Audio()
  el.preload = 'metadata'
  el.volume = muted.value ? 0 : volume.value
  el.onplay = () => {
    isPlaying.value = true
    audioError.value = ''
    lastTickTime = el.currentTime
    if (typeof navigator !== 'undefined' && 'mediaSession' in navigator) {
      navigator.mediaSession.playbackState = 'playing'
    }
  }
  el.onpause = () => {
    isPlaying.value = false
    flushHistory(false)
    if (typeof navigator !== 'undefined' && 'mediaSession' in navigator) {
      navigator.mediaSession.playbackState = 'paused'
    }
  }
  el.onloadstart = () => {
    loading.value = true
  }
  el.oncanplay = () => {
    loading.value = false
  }
  el.onloadedmetadata = () => {
    if (Number.isFinite(el.duration) && el.duration > 0) {
      duration.value = el.duration
    }
    updateMediaSessionPosition()
  }
  el.ontimeupdate = () => {
    const now = el.currentTime
    const delta = now - lastTickTime
    if (delta > 0 && delta < 3 && !el.paused) {
      playedSeconds += delta
    }
    lastTickTime = now
    currentTime.value = now
    updateMediaSessionPosition()

    const threshold = duration.value > 0 ? Math.min(30, Math.max(5, duration.value * 0.5)) : 30
    if (!reportedAtThreshold && playedSeconds >= threshold && playedTrackUuid) {
      reportedAtThreshold = true
      sendHistoryReport(playedTrackUuid, playedSeconds, false)
    }
  }
  el.onended = () => {
    flushHistory(true)
    if (repeat.value === 'one') {
      el.currentTime = 0
      resetPlayTracking(currentTrack.value?.track_uuid || '')
      el.play().catch(() => undefined)
      return
    }
    next(true)
  }
  el.onerror = () => {
    if (!el.getAttribute('src')) return
    loading.value = false
    isPlaying.value = false
    audioError.value = 'Unable to play this audio stream.'
  }
  audioEl = el
  bindMediaSessionHandlers()
  return el
}

async function fetchLyricsFor(trackUuid: string) {
  if (!trackUuid || trackUuid === activeLyricsUuid) return
  activeLyricsUuid = trackUuid
  lyricsLoading.value = true
  try {
    const res = await playerGet<PlayerLyricsResponse>(`/api/player/tracks/${trackUuid}/lyrics`)
    if (activeLyricsUuid === trackUuid) {
      lyrics.value = res
    }
  } catch {
    if (activeLyricsUuid === trackUuid) {
      lyrics.value = { track_uuid: trackUuid, lyrics: '', synced: false, source: '' }
    }
  } finally {
    if (activeLyricsUuid === trackUuid) {
      lyricsLoading.value = false
    }
  }
}

function loadCurrentTrack(autoplay = true) {
  const track = currentTrack.value
  if (!track) return
  const el = ensureAudio()
  audioError.value = ''
  loading.value = true
  currentTime.value = 0
  duration.value = track.duration || 0
  resetPlayTracking(track.track_uuid)
  el.src = track.stream_url
  el.load()
  updateMediaSessionMetadata(track)
  void fetchLyricsFor(track.track_uuid)
  if (autoplay) {
    el.play().catch((err) => {
      loading.value = false
      isPlaying.value = false
      if (err && typeof err === 'object' && 'name' in err && err.name === 'NotAllowedError') {
        audioError.value = 'Tap Play to start audio.'
      }
    })
  } else {
    isPlaying.value = false
    loading.value = false
    el.pause()
  }
}

function playTrack(track: PlayerTrack, list?: PlayerTrack[], startIndex?: number) {
  flushHistory(false)
  if (list && list.length > 0) {
    queue.value = [...list]
    if (typeof startIndex === 'number' && startIndex >= 0 && startIndex < list.length) {
      currentIndex.value = startIndex
    } else {
      const idx = list.findIndex((item) => item.track_uuid === track.track_uuid)
      currentIndex.value = idx >= 0 ? idx : 0
    }
  } else {
    const existing = queue.value.findIndex((item) => item.track_uuid === track.track_uuid)
    if (existing >= 0) {
      currentIndex.value = existing
    } else {
      queue.value = [...queue.value, track]
      currentIndex.value = queue.value.length - 1
    }
  }
  loadCurrentTrack(true)
}

function togglePlay() {
  if (!currentTrack.value) return
  const el = ensureAudio()
  if (el.paused) {
    if (!el.getAttribute('src')) {
      loadCurrentTrack(true)
      return
    }
    el.play().catch(() => undefined)
  } else {
    el.pause()
  }
}

function pause() {
  audioEl?.pause()
}

function next(fromEnded = false) {
  if (queue.value.length === 0) return
  const shouldPlay = fromEnded || isPlaying.value
  flushHistory(fromEnded)
  if (shuffle.value && queue.value.length > 1) {
    let pick = currentIndex.value
    while (pick === currentIndex.value) {
      pick = Math.floor(Math.random() * queue.value.length)
    }
    currentIndex.value = pick
    loadCurrentTrack(shouldPlay)
    return
  }
  if (currentIndex.value + 1 < queue.value.length) {
    currentIndex.value += 1
    loadCurrentTrack(shouldPlay)
    return
  }
  if (repeat.value === 'all' || !fromEnded) {
    currentIndex.value = 0
    loadCurrentTrack(fromEnded ? repeat.value === 'all' : shouldPlay)
    return
  }
  isPlaying.value = false
}

function prev() {
  if (queue.value.length === 0) return
  if (currentTime.value > 3) {
    seek(0)
    return
  }
  const shouldPlay = isPlaying.value
  flushHistory(false)
  if (currentIndex.value > 0) {
    currentIndex.value -= 1
  } else {
    currentIndex.value = queue.value.length - 1
  }
  loadCurrentTrack(shouldPlay)
}

function seek(seconds: number) {
  if (!audioEl || !currentTrack.value) return
  const max = duration.value > 0 ? duration.value : seconds
  const clamped = Math.max(0, Math.min(seconds, max))
  audioEl.currentTime = clamped
  currentTime.value = clamped
  lastTickTime = clamped
  updateMediaSessionPosition()
}

function setVolume(val: number) {
  const clamped = Math.max(0, Math.min(1, val))
  volume.value = clamped
  if (clamped > 0) muted.value = false
  if (audioEl) audioEl.volume = muted.value ? 0 : clamped
  if (typeof window !== 'undefined') {
    localStorage.setItem(VOLUME_STORAGE_KEY, String(clamped))
  }
}

function toggleMute() {
  muted.value = !muted.value
  if (!muted.value && volume.value === 0) {
    volume.value = DEFAULT_VOLUME
    if (typeof window !== 'undefined') {
      localStorage.setItem(VOLUME_STORAGE_KEY, String(DEFAULT_VOLUME))
    }
  }
  if (audioEl) audioEl.volume = muted.value ? 0 : volume.value
}

function toggleShuffle() {
  shuffle.value = !shuffle.value
}

function cycleRepeat() {
  repeat.value = repeat.value === 'off' ? 'all' : repeat.value === 'all' ? 'one' : 'off'
}

function enqueueNext(track: PlayerTrack) {
  if (queue.value.length === 0) {
    playTrack(track, [track], 0)
    return
  }
  const nextPos = currentIndex.value + 1
  const copy = [...queue.value]
  copy.splice(nextPos, 0, track)
  queue.value = copy
}

function addToQueue(track: PlayerTrack) {
  queue.value = [...queue.value, track]
  if (currentIndex.value < 0) {
    currentIndex.value = 0
    loadCurrentTrack(false)
  }
}

function removeFromQueue(idx: number) {
  if (idx < 0 || idx >= queue.value.length) return
  const copy = [...queue.value]
  copy.splice(idx, 1)
  queue.value = copy
  if (copy.length === 0) {
    resetAudio()
    return
  }
  if (idx < currentIndex.value) {
    currentIndex.value -= 1
  } else if (idx === currentIndex.value) {
    currentIndex.value = Math.min(currentIndex.value, copy.length - 1)
    loadCurrentTrack(isPlaying.value)
  }
}

function moveQueueItem(from: number, to: number) {
  if (from === to || from < 0 || to < 0 || from >= queue.value.length || to >= queue.value.length) {
    return
  }
  const copy = [...queue.value]
  const [moved] = copy.splice(from, 1)
  copy.splice(to, 0, moved)
  queue.value = copy
  if (currentIndex.value === from) {
    currentIndex.value = to
  } else if (from < currentIndex.value && to >= currentIndex.value) {
    currentIndex.value -= 1
  } else if (from > currentIndex.value && to <= currentIndex.value) {
    currentIndex.value += 1
  }
}

function clearQueue() {
  resetAudio()
}

function updateTrackStarred(trackUuid: string, starred: boolean) {
  queue.value = queue.value.map((t) =>
    t.track_uuid === trackUuid ? { ...t, starred } : t,
  )
}

function resetAudio() {
  flushHistory(false)
  if (audioEl) {
    audioEl.onplay = null
    audioEl.onpause = null
    audioEl.onloadstart = null
    audioEl.oncanplay = null
    audioEl.onloadedmetadata = null
    audioEl.ontimeupdate = null
    audioEl.onended = null
    audioEl.onerror = null
    audioEl.pause()
    audioEl.removeAttribute('src')
    audioEl.load()
    audioEl = null
  }
  queue.value = []
  currentIndex.value = -1
  isPlaying.value = false
  currentTime.value = 0
  duration.value = 0
  loading.value = false
  audioError.value = ''
  lyrics.value = null
  activeLyricsUuid = ''
  fullscreenOpen.value = false
  resetPlayTracking('')
  updateMediaSessionMetadata(null)
}

export function usePlayerAudio() {
  return {
    queue,
    currentIndex,
    currentTrack,
    isPlaying,
    currentTime,
    duration,
    volume,
    muted,
    shuffle,
    repeat,
    loading,
    audioError,
    lyrics,
    lyricsLoading,
    fullscreenOpen,
    lastHistoryAt,
    playTrack,
    togglePlay,
    pause,
    next,
    prev,
    seek,
    setVolume,
    toggleMute,
    toggleShuffle,
    cycleRepeat,
    enqueueNext,
    addToQueue,
    removeFromQueue,
    moveQueueItem,
    clearQueue,
    updateTrackStarred,
    resetAudio,
  }
}
