import { computed, ref } from 'vue'
import {
  PlayerAuthError,
  PlayerHttpError,
  playerGet,
  playerPost,
  type PlayerLyricsResponse,
  type PlayerTrack,
} from '../player/api'

export type RepeatMode = 'off' | 'all' | 'one'
export type SleepTimerMode = 'off' | 'end-of-track' | 'countdown'

const VOLUME_STORAGE_KEY = 'keo_player_volume'
const STATE_STORAGE_KEY = 'keo_player_state_v1'
const PLAYBACK_CHANNEL_NAME = 'keo_player_playback'
const DEFAULT_VOLUME = 0.8
const PERSIST_DEBOUNCE_MS = 2500
const MAX_SHUFFLE_HISTORY = 200

interface PersistedPlayerState {
  queue: PlayerTrack[]
  currentIndex: number
  currentTime: number
  shuffle: boolean
  repeat: RepeatMode
  muted: boolean
  volume: number
}

const queue = ref<PlayerTrack[]>([])
const currentIndex = ref(-1)
const activeSourceKey = ref('')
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
const playbackRate = ref(1)
const sleepTimerMode = ref<SleepTimerMode>('off')
const sleepTimerRemainingSec = ref(0)

const TAB_ID = newPlaySessionId()

let audioEl: HTMLAudioElement | null = null
let playbackChannel: BroadcastChannel | null = null
let sleepTimerInterval: ReturnType<typeof setInterval> | null = null
let sleepTimerEndsAt = 0
let shuffleHistory: number[] = []
let shuffleHistoryPos = -1
let shuffleBag: number[] = []
let persistTimer: ReturnType<typeof setTimeout> | null = null
let pendingRestoreTime = 0
let unloadBound = false
let activeLyricsUuid = ''
let playedTrackUuid = ''
let playSessionId = ''
let playedSeconds = 0
let lastTickTime = 0
let reportedCompleted = false
let reportedAtThreshold = false

function buildShuffledPool(length: number, excludeIdx: number): number[] {
  const pool: number[] = []
  for (let i = 0; i < length; i += 1) {
    if (i !== excludeIdx) pool.push(i)
  }
  for (let i = pool.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    const tmp = pool[i]
    pool[i] = pool[j]
    pool[j] = tmp
  }
  return pool
}

function initShuffleHistory(startIdx = currentIndex.value) {
  if (!shuffle.value || queue.value.length === 0) {
    shuffleHistory = []
    shuffleHistoryPos = -1
    shuffleBag = []
    return
  }
  const validStart = startIdx >= 0 && startIdx < queue.value.length ? startIdx : 0
  shuffleHistory = [validStart]
  shuffleHistoryPos = 0
  shuffleBag = buildShuffledPool(queue.value.length, validStart)
}

function ensureShuffleHistory() {
  if (!shuffle.value || queue.value.length === 0) return
  if (
    shuffleHistoryPos < 0 ||
    shuffleHistoryPos >= shuffleHistory.length ||
    shuffleHistory[shuffleHistoryPos] !== currentIndex.value
  ) {
    initShuffleHistory(currentIndex.value)
  }
}

function pushShuffleHistory(idx: number) {
  shuffleHistory.push(idx)
  if (shuffleHistory.length > MAX_SHUFFLE_HISTORY) {
    shuffleHistory.shift()
  }
  shuffleHistoryPos = shuffleHistory.length - 1
}

function clearPersistTimer() {
  if (persistTimer) {
    clearTimeout(persistTimer)
    persistTimer = null
  }
}

function savePlayerState() {
  if (typeof window === 'undefined') return
  clearPersistTimer()
  try {
    const payload: PersistedPlayerState = {
      queue: queue.value,
      currentIndex: currentIndex.value,
      currentTime: Number.isFinite(currentTime.value) && currentTime.value >= 0 ? currentTime.value : 0,
      shuffle: shuffle.value,
      repeat: repeat.value,
      muted: muted.value,
      volume: volume.value,
    }
    localStorage.setItem(STATE_STORAGE_KEY, JSON.stringify(payload))
  } catch {
    // ignore storage quota / privacy errors
  }
}

function schedulePersistState() {
  if (typeof window === 'undefined' || persistTimer) return
  persistTimer = setTimeout(() => {
    persistTimer = null
    savePlayerState()
  }, PERSIST_DEBOUNCE_MS)
}

function clearSavedPlayerState() {
  clearPersistTimer()
  if (typeof window === 'undefined') return
  try {
    localStorage.removeItem(STATE_STORAGE_KEY)
  } catch {
    // ignore storage errors
  }
}

function bindUnloadPersist() {
  if (unloadBound || typeof window === 'undefined') return
  unloadBound = true
  const onUnload = () => {
    if (queue.value.length > 0) savePlayerState()
  }
  window.addEventListener('beforeunload', onUnload)
  window.addEventListener('pagehide', onUnload)
}

function ensurePlaybackChannel() {
  if (playbackChannel || typeof BroadcastChannel === 'undefined') return
  try {
    playbackChannel = new BroadcastChannel(PLAYBACK_CHANNEL_NAME)
    playbackChannel.onmessage = (event: MessageEvent) => {
      const data = event.data as { type?: string; tabId?: string } | null
      if (data?.type === 'playing' && data.tabId && data.tabId !== TAB_ID) {
        audioEl?.pause()
      }
    }
  } catch {
    playbackChannel = null
  }
}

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
  bindUnloadPersist()
  ensurePlaybackChannel()
  const el = new Audio()
  el.preload = 'metadata'
  el.volume = muted.value ? 0 : volume.value
  el.playbackRate = playbackRate.value
  el.defaultPlaybackRate = playbackRate.value
  el.onplay = () => {
    isPlaying.value = true
    audioError.value = ''
    lastTickTime = el.currentTime
    playbackChannel?.postMessage({ type: 'playing', tabId: TAB_ID })
    if (typeof navigator !== 'undefined' && 'mediaSession' in navigator) {
      navigator.mediaSession.playbackState = 'playing'
    }
  }
  el.onpause = () => {
    isPlaying.value = false
    flushHistory(false)
    if (queue.value.length > 0) savePlayerState()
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
    if (pendingRestoreTime > 0) {
      const target =
        Number.isFinite(el.duration) && el.duration > 0
          ? Math.min(pendingRestoreTime, el.duration)
          : pendingRestoreTime
      el.currentTime = target
      currentTime.value = target
      lastTickTime = target
      pendingRestoreTime = 0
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
    if (queue.value.length > 0 && !el.paused) {
      schedulePersistState()
    }

    const threshold = duration.value > 0 ? Math.min(30, Math.max(5, duration.value * 0.5)) : 30
    if (!reportedAtThreshold && playedSeconds >= threshold && playedTrackUuid) {
      reportedAtThreshold = true
      sendHistoryReport(playedTrackUuid, playedSeconds, false)
    }
  }
  el.onended = () => {
    flushHistory(true)
    if (sleepTimerMode.value === 'end-of-track') {
      clearSleepTimer()
      isPlaying.value = false
      savePlayerState()
      return
    }
    if (repeat.value === 'one') {
      el.currentTime = 0
      resetPlayTracking(currentTrack.value?.track_uuid || '')
      savePlayerState()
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

function loadCurrentTrack(autoplay = true, restoreTime = 0) {
  const track = currentTrack.value
  if (!track) return
  const el = ensureAudio()
  audioError.value = ''
  loading.value = true
  const safeRestore = Number.isFinite(restoreTime) && restoreTime > 0 ? restoreTime : 0
  pendingRestoreTime = safeRestore
  currentTime.value = safeRestore
  duration.value = track.duration || 0
  resetPlayTracking(track.track_uuid)
  el.src = track.stream_url
  el.load()
  el.playbackRate = playbackRate.value
  el.defaultPlaybackRate = playbackRate.value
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

function playTrack(track: PlayerTrack, list?: PlayerTrack[], startIndex?: number, sourceKey?: string) {
  flushHistory(false)
  if (list && list.length > 0) {
    const isSameQueueRef = list === queue.value
    if (!isSameQueueRef) {
      queue.value = [...list]
      activeSourceKey.value = sourceKey ?? ''
    } else if (sourceKey !== undefined) {
      activeSourceKey.value = sourceKey
    }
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
      activeSourceKey.value = ''
    }
  }
  if (shuffle.value) initShuffleHistory(currentIndex.value)
  loadCurrentTrack(true)
  savePlayerState()
}

function playShuffled(tracks: PlayerTrack[], sourceKey?: string) {
  if (tracks.length === 0) return
  shuffle.value = true
  const startIdx = Math.floor(Math.random() * tracks.length)
  playTrack(tracks[startIdx], tracks, startIdx, sourceKey)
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
    ensureShuffleHistory()
    if (shuffleHistoryPos + 1 < shuffleHistory.length) {
      shuffleHistoryPos += 1
      currentIndex.value = shuffleHistory[shuffleHistoryPos]
      loadCurrentTrack(shouldPlay)
      savePlayerState()
      return
    }
    if (shuffleBag.length > 0) {
      const nextIdx = shuffleBag.shift()!
      pushShuffleHistory(nextIdx)
      currentIndex.value = nextIdx
      loadCurrentTrack(shouldPlay)
      savePlayerState()
      return
    }
    if (repeat.value === 'all' || !fromEnded) {
      const fresh = buildShuffledPool(queue.value.length, -1)
      // Avoid repeating the track that just finished as the first track of the next cycle
      if (fresh.length > 1 && fresh[0] === currentIndex.value) {
        const tmp = fresh[0]
        fresh[0] = fresh[1]
        fresh[1] = tmp
      }
      const nextIdx = fresh.shift()!
      shuffleBag = fresh
      pushShuffleHistory(nextIdx)
      currentIndex.value = nextIdx
      loadCurrentTrack(fromEnded ? repeat.value === 'all' : shouldPlay)
      savePlayerState()
      return
    }
    isPlaying.value = false
    savePlayerState()
    return
  }
  if (currentIndex.value + 1 < queue.value.length) {
    currentIndex.value += 1
    loadCurrentTrack(shouldPlay)
    savePlayerState()
    return
  }
  if (repeat.value === 'all' || !fromEnded) {
    currentIndex.value = 0
    loadCurrentTrack(fromEnded ? repeat.value === 'all' : shouldPlay)
    savePlayerState()
    return
  }
  isPlaying.value = false
  savePlayerState()
}

function prev() {
  if (queue.value.length === 0) return
  if (currentTime.value > 3) {
    seek(0)
    return
  }
  const shouldPlay = isPlaying.value
  flushHistory(false)
  if (shuffle.value && queue.value.length > 1) {
    ensureShuffleHistory()
    if (shuffleHistoryPos > 0) {
      shuffleHistoryPos -= 1
      currentIndex.value = shuffleHistory[shuffleHistoryPos]
      loadCurrentTrack(shouldPlay)
      savePlayerState()
      return
    }
    seek(0)
    return
  }
  if (currentIndex.value > 0) {
    currentIndex.value -= 1
  } else {
    currentIndex.value = queue.value.length - 1
  }
  loadCurrentTrack(shouldPlay)
  savePlayerState()
}

function seek(seconds: number) {
  if (!audioEl || !currentTrack.value) return
  const max = duration.value > 0 ? duration.value : seconds
  const clamped = Math.max(0, Math.min(seconds, max))
  audioEl.currentTime = clamped
  currentTime.value = clamped
  lastTickTime = clamped
  pendingRestoreTime = 0
  updateMediaSessionPosition()
  savePlayerState()
}

function setVolume(val: number) {
  const clamped = Math.max(0, Math.min(1, val))
  volume.value = clamped
  if (clamped > 0) muted.value = false
  if (audioEl) audioEl.volume = muted.value ? 0 : clamped
  if (typeof window !== 'undefined') {
    localStorage.setItem(VOLUME_STORAGE_KEY, String(clamped))
  }
  savePlayerState()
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
  savePlayerState()
}

function toggleShuffle() {
  shuffle.value = !shuffle.value
  initShuffleHistory(currentIndex.value)
  savePlayerState()
}

function cycleRepeat() {
  repeat.value = repeat.value === 'off' ? 'all' : repeat.value === 'all' ? 'one' : 'off'
  savePlayerState()
}

function enqueueNext(track: PlayerTrack) {
  if (queue.value.length === 0) {
    playTrack(track, [track], 0)
    return
  }
  // Clicking Play next on the currently playing track is a no-op
  if (currentTrack.value?.track_uuid === track.track_uuid) {
    return
  }
  const nextPos = currentIndex.value + 1
  const existingIdx = queue.value.findIndex(
    (item, idx) => idx > currentIndex.value && item.track_uuid === track.track_uuid,
  )
  const copy = [...queue.value]
  if (existingIdx > currentIndex.value) {
    if (existingIdx !== nextPos) {
      const [moved] = copy.splice(existingIdx, 1)
      copy.splice(nextPos, 0, moved)
      queue.value = copy
    }
    if (shuffle.value) {
      ensureShuffleHistory()
      const remapMove = (idx: number) => {
        if (idx === existingIdx) return nextPos
        if (idx >= nextPos && idx < existingIdx) return idx + 1
        return idx
      }
      shuffleHistory = shuffleHistory.map(remapMove)
      shuffleBag = shuffleBag.map(remapMove).filter((idx) => idx !== nextPos)
      if (shuffleHistoryPos + 1 < shuffleHistory.length) {
        shuffleHistory.splice(shuffleHistoryPos + 1, 0, nextPos)
      } else {
        shuffleBag.unshift(nextPos)
      }
    }
    savePlayerState()
    return
  }
  copy.splice(nextPos, 0, track)
  queue.value = copy
  if (shuffle.value) {
    ensureShuffleHistory()
    shuffleHistory = shuffleHistory.map((idx) => (idx >= nextPos ? idx + 1 : idx))
    shuffleBag = shuffleBag.map((idx) => (idx >= nextPos ? idx + 1 : idx))
    if (shuffleHistoryPos + 1 < shuffleHistory.length) {
      shuffleHistory.splice(shuffleHistoryPos + 1, 0, nextPos)
    } else {
      shuffleBag.unshift(nextPos)
    }
  }
  savePlayerState()
}

function addToQueue(track: PlayerTrack) {
  queue.value = [...queue.value, track]
  if (currentIndex.value < 0) {
    currentIndex.value = 0
    if (shuffle.value) initShuffleHistory(0)
    loadCurrentTrack(false)
  } else if (shuffle.value) {
    ensureShuffleHistory()
    shuffleBag.push(queue.value.length - 1)
  }
  savePlayerState()
}

function enqueueListNext(tracks: PlayerTrack[]) {
  if (tracks.length === 0) return
  if (queue.value.length === 0) {
    playTrack(tracks[0], tracks, 0)
    return
  }
  const nextPos = currentIndex.value + 1
  const copy = [...queue.value]
  copy.splice(nextPos, 0, ...tracks)
  queue.value = copy
  if (shuffle.value) {
    ensureShuffleHistory()
    const shift = tracks.length
    shuffleHistory = shuffleHistory.map((idx) => (idx >= nextPos ? idx + shift : idx))
    shuffleBag = shuffleBag.map((idx) => (idx >= nextPos ? idx + shift : idx))
    const newIndices = tracks.map((_, offset) => nextPos + offset)
    if (shuffleHistoryPos + 1 < shuffleHistory.length) {
      shuffleHistory.splice(shuffleHistoryPos + 1, 0, ...newIndices)
    } else {
      shuffleBag.unshift(...newIndices)
    }
  }
  savePlayerState()
}

function addListToQueue(tracks: PlayerTrack[]) {
  if (tracks.length === 0) return
  const startIdx = queue.value.length
  queue.value = [...queue.value, ...tracks]
  if (currentIndex.value < 0) {
    currentIndex.value = 0
    if (shuffle.value) initShuffleHistory(0)
    loadCurrentTrack(false)
  } else if (shuffle.value) {
    ensureShuffleHistory()
    for (let i = 0; i < tracks.length; i += 1) {
      shuffleBag.push(startIdx + i)
    }
  }
  savePlayerState()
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
    if (shuffle.value) initShuffleHistory(currentIndex.value)
  } else if (idx === currentIndex.value) {
    currentIndex.value = Math.min(currentIndex.value, copy.length - 1)
    if (shuffle.value) initShuffleHistory(currentIndex.value)
    loadCurrentTrack(isPlaying.value)
  } else if (shuffle.value) {
    initShuffleHistory(currentIndex.value)
  }
  savePlayerState()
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
  if (shuffle.value) initShuffleHistory(currentIndex.value)
  savePlayerState()
}

function clearQueue() {
  resetAudio()
}

function shuffleUpNext() {
  const cur = currentIndex.value
  const start = cur >= 0 ? cur + 1 : 0
  const upNext = queue.value.slice(start)
  if (upNext.length < 2) return
  const beforeUuids = upNext.map((t) => t.track_uuid)
  const shuffled = [...upNext]
  for (let i = shuffled.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    const tmp = shuffled[i]
    shuffled[i] = shuffled[j]
    shuffled[j] = tmp
  }
  const sameOrder = shuffled.every((t, i) => t.track_uuid === beforeUuids[i])
  if (sameOrder) {
    const tmp = shuffled[0]
    shuffled[0] = shuffled[1]
    shuffled[1] = tmp
  }
  const nextQueue = [...queue.value.slice(0, start), ...shuffled]
  queue.value = nextQueue
  if (shuffle.value) {
    const keptHistory = shuffleHistoryPos >= 0 ? shuffleHistory.slice(0, shuffleHistoryPos + 1) : []
    const visited = new Set(keptHistory)
    shuffleHistory = keptHistory
    shuffleBag = []
    for (let i = start; i < nextQueue.length; i += 1) {
      if (!visited.has(i)) shuffleBag.push(i)
    }
  }
  savePlayerState()
}

function setPlaybackRate(rate: number) {
  const clamped = Math.max(0.5, Math.min(2.5, Number.isFinite(rate) ? rate : 1))
  playbackRate.value = clamped
  if (audioEl) {
    audioEl.playbackRate = clamped
    audioEl.defaultPlaybackRate = clamped
  }
}

function clearSleepTimer() {
  if (sleepTimerInterval !== null) {
    clearInterval(sleepTimerInterval)
    sleepTimerInterval = null
  }
  sleepTimerMode.value = 'off'
  sleepTimerRemainingSec.value = 0
  sleepTimerEndsAt = 0
}

function setSleepTimerEndOfTrack() {
  clearSleepTimer()
  sleepTimerMode.value = 'end-of-track'
}

function setSleepTimerMinutes(minutes: number) {
  clearSleepTimer()
  if (!Number.isFinite(minutes) || minutes <= 0) return
  sleepTimerEndsAt = Date.now() + Math.round(minutes * 60 * 1000)
  sleepTimerMode.value = 'countdown'
  const updateRemaining = () => {
    const leftMs = sleepTimerEndsAt - Date.now()
    if (leftMs <= 0) {
      pause()
      clearSleepTimer()
      return
    }
    sleepTimerRemainingSec.value = Math.ceil(leftMs / 1000)
  }
  updateRemaining()
  sleepTimerInterval = setInterval(updateRemaining, 1000)
}

async function restorePlayerState() {
  if (typeof window === 'undefined' || queue.value.length > 0) return
  let parsed: Partial<PersistedPlayerState> | null = null
  try {
    const raw = localStorage.getItem(STATE_STORAGE_KEY)
    if (!raw) return
    parsed = JSON.parse(raw) as Partial<PersistedPlayerState>
  } catch {
    return
  }
  if (!parsed || typeof parsed !== 'object') return

  if (typeof parsed.shuffle === 'boolean') shuffle.value = parsed.shuffle
  if (parsed.repeat === 'off' || parsed.repeat === 'all' || parsed.repeat === 'one') {
    repeat.value = parsed.repeat
  }
  if (typeof parsed.muted === 'boolean') muted.value = parsed.muted
  if (typeof parsed.volume === 'number' && Number.isFinite(parsed.volume) && parsed.volume >= 0 && parsed.volume <= 1) {
    volume.value = parsed.volume
  }

  const savedQueue = Array.isArray(parsed.queue)
    ? parsed.queue.filter(
        (item): item is PlayerTrack =>
          Boolean(item && typeof item === 'object' && typeof item.track_uuid === 'string' && item.track_uuid),
      )
    : []
  if (savedQueue.length === 0) return

  const uniqueUuids = Array.from(new Set(savedQueue.map((item) => item.track_uuid)))
  const freshByUuid = new Map<string, PlayerTrack>()
  const missingUuids = new Set<string>()
  const checks = await Promise.allSettled(
    uniqueUuids.map(async (uuid) => {
      const res = await playerGet<{ track: PlayerTrack }>(`/api/player/tracks/${encodeURIComponent(uuid)}`)
      return { uuid, track: res.track }
    }),
  )
  for (let i = 0; i < checks.length; i += 1) {
    const result = checks[i]
    const uuid = uniqueUuids[i]
    if (result.status === 'fulfilled') {
      freshByUuid.set(uuid, result.value.track)
    } else if (result.reason instanceof PlayerAuthError) {
      throw result.reason
    } else if (result.reason instanceof PlayerHttpError && result.reason.status === 404) {
      missingUuids.add(uuid)
    }
  }

  // Bail if user started playing while we were validating tracks
  if (queue.value.length > 0) return

  const savedIdx =
    typeof parsed.currentIndex === 'number' && Number.isInteger(parsed.currentIndex)
      ? Math.max(0, Math.min(parsed.currentIndex, savedQueue.length - 1))
      : 0
  let restoredTime =
    typeof parsed.currentTime === 'number' && Number.isFinite(parsed.currentTime) && parsed.currentTime >= 0
      ? parsed.currentTime
      : 0

  const surviving: PlayerTrack[] = []
  let nextIdx = -1
  let activeRemoved = false
  for (let i = 0; i < savedQueue.length; i += 1) {
    const item = savedQueue[i]
    if (missingUuids.has(item.track_uuid)) {
      if (i === savedIdx) activeRemoved = true
      continue
    }
    const fresh = freshByUuid.get(item.track_uuid)
    if (i === savedIdx) nextIdx = surviving.length
    surviving.push(fresh || item)
  }

  if (surviving.length === 0) {
    clearSavedPlayerState()
    return
  }

  if (activeRemoved || nextIdx < 0) {
    nextIdx = Math.max(0, Math.min(savedIdx, surviving.length - 1))
    restoredTime = 0
  }

  queue.value = surviving
  currentIndex.value = nextIdx
  if (shuffle.value) initShuffleHistory(nextIdx)
  loadCurrentTrack(false, restoredTime)
  savePlayerState()
}

function updateTrackStarred(trackUuid: string, starred: boolean) {
  queue.value = queue.value.map((t) =>
    t.track_uuid === trackUuid ? { ...t, starred } : t,
  )
}

function resetAudio() {
  flushHistory(false)
  clearSavedPlayerState()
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
  activeSourceKey.value = ''
  shuffleHistory = []
  shuffleHistoryPos = -1
  shuffleBag = []
  pendingRestoreTime = 0
  isPlaying.value = false
  currentTime.value = 0
  duration.value = 0
  loading.value = false
  audioError.value = ''
  lyrics.value = null
  activeLyricsUuid = ''
  fullscreenOpen.value = false
  playbackRate.value = 1
  clearSleepTimer()
  resetPlayTracking('')
  updateMediaSessionMetadata(null)
}

export function usePlayerAudio() {
  return {
    queue,
    currentIndex,
    activeSourceKey,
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
    playbackRate,
    sleepTimerMode,
    sleepTimerRemainingSec,
    playTrack,
    playShuffled,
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
    enqueueListNext,
    addToQueue,
    addListToQueue,
    removeFromQueue,
    moveQueueItem,
    shuffleUpNext,
    clearQueue,
    setPlaybackRate,
    setSleepTimerMinutes,
    setSleepTimerEndOfTrack,
    clearSleepTimer,
    restorePlayerState,
    updateTrackStarred,
    resetAudio,
  }
}
