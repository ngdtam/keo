<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { ContextMenuItem, DropdownMenuItem } from '@nuxt/ui'
import KeoLogo from '../components/KeoLogo.vue'
import PlayerAlbumCard from '../components/player/PlayerAlbumCard.vue'
import PlayerNowPlaying from '../components/player/PlayerNowPlaying.vue'
import PlayerQueueList from '../components/player/PlayerQueueList.vue'
import PlayerSearchModal from '../components/player/PlayerSearchModal.vue'
import PlayerTrackRow from '../components/player/PlayerTrackRow.vue'
import { usePlayerAudio } from '../composables/usePlayerAudio'
import { formatTime } from '../player/lrc'
import {
  PlayerAuthError,
  playerDelete,
  playerGet,
  playerPatch,
  playerPost,
  playerPut,
  type PlayerAlbum,
  type PlayerArtist,
  type PlayerHistoryItem,
  type PlayerHomeResponse,
  type PlayerPlaylist,
  type PlayerSearchResponse,
  type PlayerTrack,
  type PlayerUser,
} from '../player/api'

type PlayerView =
  | 'home'
  | 'albums'
  | 'album-detail'
  | 'artists'
  | 'artist-detail'
  | 'tracks'
  | 'search'
  | 'playlists'
  | 'playlist-detail'
  | 'favorites'
  | 'history'
  | 'now-playing'

const isMac =
  typeof navigator !== 'undefined' &&
  /Mac|iPhone|iPad|iPod/i.test(navigator.platform || navigator.userAgent)
const searchShortcutLabel = isMac ? '⌘K' : 'Ctrl K'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const audio = usePlayerAudio()

const authChecking = ref(true)
const user = ref<PlayerUser | null>(null)
const loginUsername = ref('')
const loginPassword = ref('')
const loginBusy = ref(false)
const loginError = ref('')

const mainRef = ref<HTMLElement | null>(null)
const viewLoading = ref(false)
const viewError = ref('')
const searchLoading = ref(false)
const brokenArtistCovers = ref<Set<string>>(new Set())
const brokenCovers = ref<Set<string>>(new Set())

const homeData = ref<PlayerHomeResponse | null>(null)
const homeRandomAlbums = ref<PlayerAlbum[]>([])
const homeTopTracks = ref<PlayerTrack[]>([])
const refreshingAlbums = ref(false)
const albums = ref<PlayerAlbum[]>([])
const albumsTotal = ref(0)
const albumsLoadingMore = ref(false)
const activeAlbum = ref<PlayerAlbum | null>(null)
const activeAlbumTracks = ref<PlayerTrack[]>([])
const albumTrackFilter = ref('')
const artists = ref<PlayerArtist[]>([])
const artistsTotal = ref(0)
const artistsLoadingMore = ref(false)
const activeArtist = ref<PlayerArtist | null>(null)
const activeArtistAlbums = ref<PlayerAlbum[]>([])
const activeArtistTracks = ref<PlayerTrack[]>([])
const tracksList = ref<PlayerTrack[]>([])
const tracksTotal = ref(0)
const tracksSort = ref<'recent' | 'title' | 'artist'>('recent')
const tracksOrder = ref<'asc' | 'desc'>('desc')
const tracksFilter = ref('')
const tracksLoadingMore = ref(false)
const CATALOG_PAGE_SIZE = 200
const virtualListRef = ref<HTMLElement | null>(null)
const vViewportH = ref(800)
const vContainerWidth = ref(1000)
const vContainerTop = ref(0)
const speedOptions = [0.75, 1, 1.25, 1.5, 2]
const sleepMinuteOptions = [15, 30, 45, 60]
const searchQuery = ref('')
const searchResults = ref<PlayerSearchResponse | null>(null)
const searchTab = ref<'all' | 'artists' | 'albums' | 'tracks'>('all')
const SEARCH_ALL_TRACK_LIMIT = 5
const busyAlbumId = ref('')
const playlists = ref<PlayerPlaylist[]>([])
const activePlaylist = ref<PlayerPlaylist | null>(null)
const activePlaylistTracks = ref<PlayerTrack[]>([])
const playlistTrackFilter = ref('')
const favorites = ref<PlayerTrack[]>([])
const historyTab = ref<'recent' | 'log' | 'top'>('recent')
const recentTracks = ref<PlayerTrack[]>([])
const historyItems = ref<PlayerHistoryItem[]>([])
const topTracks = ref<PlayerTrack[]>([])

const COLOR_SCHEME_KEY = 'vueuse-color-scheme'
type AppearanceMode = 'system' | 'light' | 'dark'

const appearance = ref<AppearanceMode>('system')

function applyAppearance(mode: AppearanceMode) {
  appearance.value = mode
  if (typeof window === 'undefined') return
  localStorage.setItem(COLOR_SCHEME_KEY, mode === 'system' ? 'auto' : mode)
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
  const isDark = mode === 'dark' || (mode === 'system' && prefersDark)
  document.documentElement.classList.toggle('dark', isDark)
}

if (typeof window !== 'undefined') {
  const saved = localStorage.getItem(COLOR_SCHEME_KEY)
  if (saved === 'light' || saved === 'dark') {
    appearance.value = saved
  } else {
    appearance.value = 'system'
  }
}

const albumSort = ref<'album' | 'artist' | 'year'>('album')
const albumSortItems = [
  { label: 'A–Z', value: 'album' },
  { label: 'Artist', value: 'artist' },
  { label: 'Year', value: 'year' },
]

const tracksSortItems = [
  { label: 'Recent', value: 'recent' },
  { label: 'Title', value: 'title' },
  { label: 'Artist', value: 'artist' },
]

// Modals & drawers
const nowPlayingRef = ref<InstanceType<typeof PlayerNowPlaying> | null>(null)
const queueSlideoverOpen = ref(false)
const searchModalOpen = ref(false)
const shortcutsOpen = ref(false)
const createPlaylistOpen = ref(false)
const newPlaylistName = ref('')
const renamePlaylistOpen = ref(false)
const renamePlaylistName = ref('')
const deletePlaylistOpen = ref(false)
const addToPlaylistOpen = ref(false)
const trackForPlaylist = ref<PlayerTrack | null>(null)
const quickNewPlaylistName = ref('')

let searchTimer: ReturnType<typeof setTimeout> | null = null
let searchAbort: AbortController | null = null
let searchSeq = 0
let tracksFilterTimer: ReturnType<typeof setTimeout> | null = null
let tracksAbort: AbortController | null = null
let tracksSeq = 0
let albumsAbort: AbortController | null = null
let albumsSeq = 0
let artistsAbort: AbortController | null = null
let artistsSeq = 0
let virtualRafId = 0
let boundMainEl: HTMLElement | null = null

const currentView = computed<PlayerView>(() => {
  const v = route.meta.view
  if (typeof v === 'string') return v as PlayerView
  return 'home'
})

const navItems = [
  { to: '/player', label: 'Home', icon: 'i-material-symbols:home-outline-rounded', view: 'home' },
  { to: '/player/albums', label: 'Albums', icon: 'i-material-symbols:album-outline', view: 'albums' },
  { to: '/player/artists', label: 'Artists', icon: 'i-material-symbols:person-outline-rounded', view: 'artists' },
  { to: '/player/tracks', label: 'Tracks', icon: 'i-material-symbols:music-note-rounded', view: 'tracks' },
  { to: '/player/search', label: 'Search', icon: 'i-material-symbols:search-rounded', view: 'search' },
  { to: '/player/playlists', label: 'Playlists', icon: 'i-material-symbols:queue-music-rounded', view: 'playlists' },
  { to: '/player/favorites', label: 'Favorites', icon: 'i-material-symbols:star-outline-rounded', view: 'favorites' },
  { to: '/player/history', label: 'History', icon: 'i-material-symbols:history-rounded', view: 'history' },
]

const mobileNavItems = [
  { to: '/player', label: 'Home', icon: 'i-material-symbols:home-outline-rounded', view: 'home' },
  { to: '/player/albums', label: 'Albums', icon: 'i-material-symbols:album-outline', view: 'albums' },
  { to: '/player/search', label: 'Search', icon: 'i-material-symbols:search-rounded', view: 'search' },
  { to: '/player/playlists', label: 'Playlists', icon: 'i-material-symbols:queue-music-rounded', view: 'playlists' },
  { to: '/player/favorites', label: 'Favs', icon: 'i-material-symbols:star-outline-rounded', view: 'favorites' },
  { to: '/player/history', label: 'History', icon: 'i-material-symbols:history-rounded', view: 'history' },
]

const userMenuItems = computed<DropdownMenuItem[][]>(() => [
  [
    {
      label: user.value?.display_name || user.value?.username || 'Listener',
      type: 'label',
    },
  ],
  [
    {
      label: 'Artists',
      icon: 'i-material-symbols:person-outline-rounded',
      onSelect: () => {
        router.push('/player/artists')
      },
    },
    {
      label: 'Tracks',
      icon: 'i-material-symbols:music-note-rounded',
      onSelect: () => {
        router.push('/player/tracks')
      },
    },
    {
      label: 'Now Playing',
      icon: 'i-material-symbols:graphic-eq-rounded',
      onSelect: () => {
        router.push('/player/now-playing')
      },
    },
    {
      label: 'Keyboard shortcuts',
      icon: 'i-material-symbols:keyboard-outline-rounded',
      onSelect: () => {
        shortcutsOpen.value = true
      },
    },
    {
      label: 'Appearance',
      icon:
        appearance.value === 'dark'
          ? 'i-material-symbols:dark-mode-outline-rounded'
          : appearance.value === 'light'
            ? 'i-material-symbols:light-mode-outline-rounded'
            : 'i-material-symbols:computer-outline-rounded',
      children: [
        {
          label: 'System',
          icon: 'i-material-symbols:computer-outline-rounded',
          type: 'checkbox',
          checked: appearance.value === 'system',
          onSelect: () => applyAppearance('system'),
        },
        {
          label: 'Light',
          icon: 'i-material-symbols:light-mode-outline-rounded',
          type: 'checkbox',
          checked: appearance.value === 'light',
          onSelect: () => applyAppearance('light'),
        },
        {
          label: 'Dark',
          icon: 'i-material-symbols:dark-mode-outline-rounded',
          type: 'checkbox',
          checked: appearance.value === 'dark',
          onSelect: () => applyAppearance('dark'),
        },
      ],
    },
  ],
  [
    {
      label: 'Sign out',
      icon: 'i-material-symbols:logout-rounded',
      color: 'error',
      onSelect: () => {
        void handleLogout()
      },
    },
  ],
])

const effectiveDuration = computed(() => {
  const d = audio.duration.value || audio.currentTrack.value?.duration || 0
  return d > 0 ? d : 1
})

const barScrubber = computed({
  get: () => Math.min(audio.currentTime.value, effectiveDuration.value),
  set: (val: number) => audio.seek(val),
})

const barVolume = computed({
  get: () => (audio.muted.value ? 0 : Math.round(audio.volume.value * 100)),
  set: (val: number) => audio.setVolume(val / 100),
})

const miniBarProgressPct = computed(() => {
  const pct = (audio.currentTime.value / effectiveDuration.value) * 100
  return Math.max(0, Math.min(100, Number.isFinite(pct) ? pct : 0))
})

function foldText(s: string): string {
  return s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[đĐ]/g, 'd')
    .toLowerCase()
}

function matchesTrackFilter(track: PlayerTrack, rawQuery: string): boolean {
  const q = foldText(rawQuery.trim())
  if (!q) return true
  const haystack = foldText(`${track.title} ${track.artist} ${track.album || ''}`)
  if (haystack.includes(q)) return true
  const tokens = q.split(/\s+/).filter(Boolean)
  return tokens.length > 0 && tokens.every((tok) => haystack.includes(tok))
}

function formatTotalDuration(tracks: PlayerTrack[]): string {
  const totalSec = Math.round(
    tracks.reduce((sum, t) => sum + (t.duration && t.duration > 0 ? t.duration : 0), 0),
  )
  if (totalSec <= 0) return ''
  if (totalSec >= 3600) {
    const h = Math.floor(totalSec / 3600)
    const m = Math.floor((totalSec % 3600) / 60)
    return m > 0 ? `${h} hr ${m} min` : `${h} hr`
  }
  if (totalSec >= 60) return `${Math.floor(totalSec / 60)} min`
  return `${totalSec} sec`
}

function albumTrackSubtitle(track: PlayerTrack, album: PlayerAlbum | null): string {
  const trackArtist = (track.artist || '').trim()
  const refArtist = (album?.artist || track.album_artist || '').trim()
  if (!trackArtist || trackArtist.toLowerCase() === refArtist.toLowerCase()) return ''
  return trackArtist
}

const albumDiscGroups = computed(() => {
  const map = new Map<number, { track: PlayerTrack; flatIdx: number }[]>()
  activeAlbumTracks.value.forEach((track, flatIdx) => {
    const disc = track.disc_number && track.disc_number > 0 ? track.disc_number : 1
    const bucket = map.get(disc)
    if (bucket) bucket.push({ track, flatIdx })
    else map.set(disc, [{ track, flatIdx }])
  })
  return Array.from(map.entries())
    .sort((a, b) => a[0] - b[0])
    .map(([disc, items]) => ({ disc, items }))
})

const filteredAlbumDiscGroups = computed(() => {
  const q = albumTrackFilter.value.trim()
  if (!q) return albumDiscGroups.value
  return albumDiscGroups.value
    .map((group) => ({
      disc: group.disc,
      items: group.items.filter(({ track }) => matchesTrackFilter(track, q)),
    }))
    .filter((group) => group.items.length > 0)
})

const hasMultipleDiscs = computed(() => albumDiscGroups.value.length > 1)

const albumTotalDuration = computed(() => formatTotalDuration(activeAlbumTracks.value))

const albumGenre = computed(
  () =>
    activeAlbum.value?.genre?.trim() ||
    activeAlbumTracks.value.find((t) => t.genre?.trim())?.genre?.trim() ||
    '',
)

const playlistTotalDuration = computed(() => formatTotalDuration(activePlaylistTracks.value))

const playlistGenres = computed(() =>
  Array.from(
    new Set(
      activePlaylistTracks.value
        .map((t) => t.genre?.trim())
        .filter((g): g is string => Boolean(g)),
    ),
  ).slice(0, 3),
)

const playlistHeaderCover = computed(
  () => activePlaylistTracks.value.map((t) => coverSrc(t.cover_url)).find(Boolean) || '',
)

const filteredPlaylistTracks = computed(() => {
  const q = playlistTrackFilter.value.trim()
  return activePlaylistTracks.value
    .map((track, origIdx) => ({ track, origIdx }))
    .filter(({ track }) => !q || matchesTrackFilter(track, q))
})

function isCurrentPlaylistRow(track: PlayerTrack, idx: number): boolean {
  if (!isCurrentTrack(track.track_uuid)) return false
  if (activePlaylist.value && audio.activeSourceKey.value === `playlist:${activePlaylist.value.id}`) {
    return idx === audio.currentIndex.value
  }
  return idx === activePlaylistTracks.value.findIndex((t) => t.track_uuid === track.track_uuid)
}

function onVolumeWheel(e: WheelEvent) {
  const step = e.deltaY < 0 ? 0.05 : -0.05
  audio.setVolume(audio.volume.value + step)
}

function trackMenuItems(track: PlayerTrack): DropdownMenuItem[][] {
  const queueGroup: DropdownMenuItem[] = [
    {
      label: 'Play next',
      icon: 'i-material-symbols:playlist-play-rounded',
      onSelect: () => {
        audio.enqueueNext(track)
        toast.add({ title: `Playing "${track.title}" next`, color: 'success' })
      },
    },
    {
      label: 'Add to queue',
      icon: 'i-material-symbols:add-to-queue-rounded',
      onSelect: () => {
        audio.addToQueue(track)
        toast.add({ title: `Added "${track.title}" to queue`, color: 'success' })
      },
    },
  ]

  const navGroup: DropdownMenuItem[] = []
  if (track.album_id) {
    navGroup.push({
      label: 'Go to album',
      icon: 'i-material-symbols:album-outline',
      onSelect: () => {
        void router.push(`/player/albums/${track.album_id}`)
      },
    })
  }
  if (track.artist_id) {
    navGroup.push({
      label: 'Go to artist',
      icon: 'i-material-symbols:person-outline-rounded',
      onSelect: () => {
        void router.push(`/player/artists/${track.artist_id}`)
      },
    })
  }

  const actionGroup: DropdownMenuItem[] = [
    {
      label: 'Add to playlist',
      icon: 'i-material-symbols:playlist-add-rounded',
      onSelect: () => openAddToPlaylist(track),
    },
    {
      label: track.starred ? 'Remove from favorites' : 'Favorite',
      icon: track.starred ? 'i-material-symbols:star-rounded' : 'i-material-symbols:star-outline-rounded',
      onSelect: () => {
        void toggleStar(track)
      },
    },
  ]

  return navGroup.length > 0 ? [queueGroup, navGroup, actionGroup] : [queueGroup, actionGroup]
}

function pluralize(count: number, singular: string, plural = `${singular}s`): string {
  return `${count} ${count === 1 ? singular : plural}`
}

function isCurrentTrack(trackUuid: string | null | undefined): boolean {
  return Boolean(trackUuid && audio.currentTrack.value?.track_uuid === trackUuid)
}

function isArtistCoverLocal(url: string): boolean {
  return url.startsWith('/api/')
}

function markCoverBroken(url: string) {
  if (!url || brokenCovers.value.has(url)) return
  const next = new Set(brokenCovers.value)
  next.add(url)
  brokenCovers.value = next
}

function coverSrc(url: string): string {
  if (!url || brokenCovers.value.has(url)) return ''
  return url
}

function markArtistCoverBroken(url: string) {
  if (!url) return
  const next = new Set(brokenArtistCovers.value)
  next.add(url)
  brokenArtistCovers.value = next
}

function artistCoverSrc(url: string): string {
  if (!url || brokenArtistCovers.value.has(url)) return ''
  return url
}

function focusInputById(id: string) {
  void nextTick(() => {
    const run = () => {
      const el = document.getElementById(id)
      if (el instanceof HTMLInputElement) el.focus()
    }
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(run)
    } else {
      run()
    }
  })
}

const playableLogTracks = computed<PlayerTrack[]>(() =>
  historyItems.value
    .filter((entry): entry is PlayerHistoryItem & { track: PlayerTrack } => Boolean(entry.available && entry.track))
    .map((entry) => entry.track),
)

function playHistoryEntry(entry: PlayerHistoryItem) {
  if (!entry.available || !entry.track) return
  const list = playableLogTracks.value
  const idx = list.findIndex((t) => t.track_uuid === entry.track!.track_uuid)
  audio.playTrack(entry.track, list, idx >= 0 ? idx : 0)
}

function isNavActive(viewKey: string): boolean {
  if (viewKey === 'albums' && currentView.value === 'album-detail') return true
  if (viewKey === 'artists' && currentView.value === 'artist-detail') return true
  if (viewKey === 'playlists' && currentView.value === 'playlist-detail') return true
  return currentView.value === viewKey
}

function showError(err: unknown, fallback = 'Something went wrong') {
  if (err instanceof PlayerAuthError) {
    user.value = null
    audio.resetAudio()
    return
  }
  const message = err instanceof Error ? err.message : fallback
  toast.add({ title: message, color: 'error' })
}

async function checkAuth() {
  authChecking.value = true
  try {
    const res = await playerGet<{ user: PlayerUser }>('/api/player/auth/me')
    user.value = res.user
    await Promise.all([loadPlaylists(), loadCurrentView()])
    await audio.restorePlayerState().catch((err) => {
      if (err instanceof PlayerAuthError) {
        user.value = null
        audio.resetAudio()
      }
    })
  } catch (err) {
    if (!(err instanceof PlayerAuthError)) {
      loginError.value = err instanceof Error ? err.message : 'Unable to reach server'
    }
    user.value = null
  } finally {
    authChecking.value = false
  }
}

async function handleLogin() {
  loginError.value = ''
  if (!loginUsername.value.trim() || !loginPassword.value) {
    loginError.value = 'Enter both username and password.'
    return
  }
  loginBusy.value = true
  try {
    const res = await playerPost<{ ok: boolean; user: PlayerUser }>('/api/player/auth/login', {
      username: loginUsername.value.trim(),
      password: loginPassword.value,
      remember: true,
    })
    user.value = res.user
    loginPassword.value = ''
    await Promise.all([loadPlaylists(), loadCurrentView()])
    await audio.restorePlayerState().catch(() => undefined)
  } catch (err) {
    loginError.value = err instanceof Error ? err.message : 'Invalid username or password'
  } finally {
    loginBusy.value = false
  }
}

const virtualGridCols = computed(() => Math.max(1, Math.floor((vContainerWidth.value + 16) / (160 + 16))))

const virtualCardW = computed(() => {
  const cols = virtualGridCols.value
  return Math.max(160, (vContainerWidth.value - (cols - 1) * 16) / cols)
})

function playerVirtualWindow(total: number, cols: number, rowHeight: number) {
  if (total <= 80) {
    return { start: 0, end: total, padTop: 0, padBottom: 0 }
  }
  const safeCols = Math.max(1, cols)
  const totalRows = Math.ceil(total / safeCols)
  const scrolledInto = Math.max(0, -vContainerTop.value)
  const overscan = 4
  const startRow = Math.max(0, Math.floor(scrolledInto / rowHeight) - overscan)
  const visibleRows = Math.ceil(vViewportH.value / rowHeight) + overscan * 2
  const endRow = Math.min(totalRows, startRow + visibleRows)
  return {
    start: startRow * safeCols,
    end: Math.min(total, endRow * safeCols),
    padTop: startRow * rowHeight,
    padBottom: Math.max(0, (totalRows - endRow) * rowHeight),
  }
}

const albumsWindow = computed(() =>
  playerVirtualWindow(albums.value.length, virtualGridCols.value, Math.ceil(virtualCardW.value + 86)),
)
const visibleAlbums = computed(() => albums.value.slice(albumsWindow.value.start, albumsWindow.value.end))

const artistsWindow = computed(() =>
  playerVirtualWindow(artists.value.length, virtualGridCols.value, Math.ceil(virtualCardW.value + 68)),
)
const visibleArtists = computed(() => artists.value.slice(artistsWindow.value.start, artistsWindow.value.end))

const tracksWindow = computed(() => playerVirtualWindow(tracksList.value.length, 1, 61))
const visibleTracks = computed(() => tracksList.value.slice(tracksWindow.value.start, tracksWindow.value.end))

const sleepButtonLabel = computed(() => {
  if (audio.sleepTimerMode.value === 'end-of-track') return 'End'
  if (audio.sleepTimerMode.value === 'countdown') return formatTime(audio.sleepTimerRemainingSec.value)
  if (audio.playbackRate.value !== 1) return `${audio.playbackRate.value}×`
  return ''
})

function measurePlayerVirtual() {
  const scroller = mainRef.value
  if (!scroller) return
  vViewportH.value = scroller.clientHeight || 800
  const el = virtualListRef.value
  if (el) {
    const rect = el.getBoundingClientRect()
    const targetTop = scroller.getBoundingClientRect().top
    vContainerWidth.value = rect.width || scroller.clientWidth || 1000
    vContainerTop.value = rect.top - targetTop
  }
  const nearBottom = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 600
  if (nearBottom && !viewLoading.value && user.value) {
    if (currentView.value === 'albums' && albums.value.length < albumsTotal.value && !albumsLoadingMore.value) {
      void loadAlbums(false)
    } else if (currentView.value === 'artists' && artists.value.length < artistsTotal.value && !artistsLoadingMore.value) {
      void loadArtists(false)
    } else if (currentView.value === 'tracks' && tracksList.value.length < tracksTotal.value && !tracksLoadingMore.value) {
      void loadTracks(false)
    }
  }
}

function scheduleMeasureVirtual() {
  if (virtualRafId) return
  virtualRafId = window.requestAnimationFrame(() => {
    virtualRafId = 0
    measurePlayerVirtual()
  })
}

async function handleLogout() {
  try {
    await playerPost('/api/player/auth/logout')
  } catch {
    // ignore logout error
  }
  audio.resetAudio()
  user.value = null
  playlists.value = []
  homeData.value = null
  homeRandomAlbums.value = []
  homeTopTracks.value = []
  albums.value = []
  albumsTotal.value = 0
  artists.value = []
  artistsTotal.value = 0
  tracksList.value = []
  tracksTotal.value = 0
}

async function loadPlaylists() {
  if (!user.value) return
  try {
    const res = await playerGet<{ playlists: PlayerPlaylist[] }>('/api/player/playlists')
    playlists.value = res.playlists
  } catch (err) {
    showError(err, 'Failed to load playlists')
  }
}

async function loadHistory() {
  viewLoading.value = true
  viewError.value = ''
  try {
    const [recentRes, logRes, topRes] = await Promise.all([
      playerGet<{ tracks: PlayerTrack[] }>('/api/player/history/recent?limit=30'),
      playerGet<{ items: PlayerHistoryItem[] }>('/api/player/history?limit=50'),
      playerGet<{ tracks: PlayerTrack[] }>('/api/player/history/top?limit=30'),
    ])
    recentTracks.value = recentRes.tracks
    historyItems.value = logRes.items
    topTracks.value = topRes.tracks
  } catch (err) {
    if (err instanceof PlayerAuthError) {
      user.value = null
      return
    }
    viewError.value = err instanceof Error ? err.message : 'Failed to load history'
  } finally {
    viewLoading.value = false
  }
}

async function loadAlbums(reset = true) {
  if (!reset && albumsLoadingMore.value) return
  const seq = ++albumsSeq
  albumsAbort?.abort()
  const controller = new AbortController()
  albumsAbort = controller
  if (!reset) albumsLoadingMore.value = true
  const offset = reset ? 0 : albums.value.length
  try {
    const res = await playerGet<{ albums: PlayerAlbum[]; total: number }>(
      `/api/player/albums?sort=${encodeURIComponent(albumSort.value)}&limit=${CATALOG_PAGE_SIZE}&offset=${offset}`,
      controller.signal,
    )
    if (seq !== albumsSeq || controller.signal.aborted) return
    albums.value = reset ? res.albums : [...albums.value, ...res.albums]
    albumsTotal.value = res.total
    void nextTick(measurePlayerVirtual)
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    if (err instanceof PlayerAuthError) {
      user.value = null
      audio.resetAudio()
      return
    }
    if (seq === albumsSeq) {
      if (reset) viewError.value = err instanceof Error ? err.message : 'Failed to load albums'
      else showError(err, 'Failed to load more albums')
    }
  } finally {
    if (!reset && seq === albumsSeq) albumsLoadingMore.value = false
  }
}

async function loadArtists(reset = true) {
  if (!reset && artistsLoadingMore.value) return
  const seq = ++artistsSeq
  artistsAbort?.abort()
  const controller = new AbortController()
  artistsAbort = controller
  if (!reset) artistsLoadingMore.value = true
  const offset = reset ? 0 : artists.value.length
  try {
    const res = await playerGet<{ artists: PlayerArtist[]; total: number }>(
      `/api/player/artists?limit=${CATALOG_PAGE_SIZE}&offset=${offset}`,
      controller.signal,
    )
    if (seq !== artistsSeq || controller.signal.aborted) return
    artists.value = reset ? res.artists : [...artists.value, ...res.artists]
    artistsTotal.value = res.total
    void nextTick(measurePlayerVirtual)
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    if (err instanceof PlayerAuthError) {
      user.value = null
      audio.resetAudio()
      return
    }
    if (seq === artistsSeq) {
      if (reset) viewError.value = err instanceof Error ? err.message : 'Failed to load artists'
      else showError(err, 'Failed to load more artists')
    }
  } finally {
    if (!reset && seq === artistsSeq) artistsLoadingMore.value = false
  }
}

async function loadTracks(reset = true) {
  if (!reset && tracksLoadingMore.value) return
  const seq = ++tracksSeq
  tracksAbort?.abort()
  const controller = new AbortController()
  tracksAbort = controller
  if (!reset) tracksLoadingMore.value = true
  const offset = reset ? 0 : tracksList.value.length
  const params = new URLSearchParams({
    sort: tracksSort.value,
    order: tracksOrder.value,
    limit: String(CATALOG_PAGE_SIZE),
    offset: String(offset),
  })
  const q = tracksFilter.value.trim()
  if (q) params.set('q', q)
  try {
    const res = await playerGet<{ tracks: PlayerTrack[]; total: number }>(
      `/api/player/tracks?${params.toString()}`,
      controller.signal,
    )
    if (seq !== tracksSeq || controller.signal.aborted) return
    tracksList.value = reset ? res.tracks : [...tracksList.value, ...res.tracks]
    tracksTotal.value = res.total
    void nextTick(measurePlayerVirtual)
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    if (err instanceof PlayerAuthError) {
      user.value = null
      audio.resetAudio()
      return
    }
    if (seq === tracksSeq) {
      if (reset) viewError.value = err instanceof Error ? err.message : 'Failed to load tracks'
      else showError(err, 'Failed to load more tracks')
    }
  } finally {
    if (!reset && seq === tracksSeq) tracksLoadingMore.value = false
  }
}

function onTracksSortChange(next: string) {
  if (next !== 'recent' && next !== 'title' && next !== 'artist') return
  tracksSort.value = next
  tracksOrder.value = next === 'recent' ? 'desc' : 'asc'
  void loadTracks(true)
}

function toggleTracksOrder() {
  tracksOrder.value = tracksOrder.value === 'asc' ? 'desc' : 'asc'
  void loadTracks(true)
}

function onTracksFilterInput(val: string) {
  tracksFilter.value = val
  if (tracksFilterTimer) clearTimeout(tracksFilterTimer)
  if (!val.trim()) {
    void loadTracks(true)
    return
  }
  tracksFilterTimer = setTimeout(() => {
    void loadTracks(true)
  }, 220)
}

async function refreshHomeHistory() {
  if (!user.value) return
  try {
    const [recentRes, topRes] = await Promise.all([
      playerGet<{ tracks: PlayerTrack[] }>('/api/player/history/recent?limit=20'),
      playerGet<{ tracks: PlayerTrack[] }>('/api/player/history/top?limit=10'),
    ])
    if (homeData.value) {
      homeData.value = { ...homeData.value, recently_played: recentRes.tracks }
    }
    homeTopTracks.value = topRes.tracks
  } catch (err) {
    if (err instanceof PlayerAuthError) {
      user.value = null
      audio.resetAudio()
    }
  }
}

async function refreshRandomAlbums() {
  if (refreshingAlbums.value) return
  refreshingAlbums.value = true
  try {
    const res = await playerGet<PlayerHomeResponse>('/api/player/home')
    let next = res.random_albums
    const sameOrder =
      next.length > 1 &&
      next.length === homeRandomAlbums.value.length &&
      next.every((a, i) => a.album_id === homeRandomAlbums.value[i]?.album_id)
    if (sameOrder) {
      next = [...next.slice(1), next[0]]
    }
    homeRandomAlbums.value = next
  } catch (err) {
    showError(err, 'Could not refresh albums')
  } finally {
    refreshingAlbums.value = false
  }
}

function openTopTracksHistory() {
  historyTab.value = 'top'
  void router.push('/player/history')
}

async function loadCurrentView() {
  if (!user.value) return
  const view = currentView.value
  if (view === 'now-playing') return
  viewLoading.value = true
  viewError.value = ''
  try {
    if (view === 'home') {
      const [homeRes, topRes] = await Promise.all([
        playerGet<PlayerHomeResponse>('/api/player/home'),
        playerGet<{ tracks: PlayerTrack[] }>('/api/player/history/top?limit=10'),
      ])
      homeData.value = homeRes
      homeTopTracks.value = topRes.tracks
      if (homeRandomAlbums.value.length === 0) {
        homeRandomAlbums.value = homeRes.random_albums
      }
    } else if (view === 'albums') {
      await loadAlbums(true)
    } else if (view === 'album-detail') {
      const id = String(route.params.albumId || '')
      const res = await playerGet<{ album: PlayerAlbum; tracks: PlayerTrack[] }>(
        `/api/player/albums/${encodeURIComponent(id)}`,
      )
      activeAlbum.value = res.album
      activeAlbumTracks.value = res.tracks
      albumTrackFilter.value = ''
    } else if (view === 'artists') {
      await loadArtists(true)
    } else if (view === 'artist-detail') {
      const id = String(route.params.artistId || '')
      const res = await playerGet<{
        artist: PlayerArtist
        albums: PlayerAlbum[]
        tracks: PlayerTrack[]
      }>(`/api/player/artists/${encodeURIComponent(id)}`)
      activeArtist.value = res.artist
      activeArtistAlbums.value = res.albums
      activeArtistTracks.value = res.tracks
    } else if (view === 'tracks') {
      await loadTracks(true)
    } else if (view === 'search') {
      const q = String(route.query.q || '')
      if (q !== searchQuery.value) searchQuery.value = q
      if (searchQuery.value.trim()) {
        await executeSearch(searchQuery.value)
      } else {
        searchResults.value = null
      }
    } else if (view === 'playlists') {
      await loadPlaylists()
    } else if (view === 'playlist-detail') {
      const id = String(route.params.playlistId || '')
      const res = await playerGet<{ playlist: PlayerPlaylist; tracks: PlayerTrack[] }>(
        `/api/player/playlists/${encodeURIComponent(id)}`,
      )
      activePlaylist.value = res.playlist
      activePlaylistTracks.value = res.tracks
      playlistTrackFilter.value = ''
    } else if (view === 'favorites') {
      const res = await playerGet<{ tracks: PlayerTrack[] }>('/api/player/stars')
      favorites.value = res.tracks
    } else if (view === 'history') {
      await loadHistory()
    }
  } catch (err) {
    if (err instanceof PlayerAuthError) {
      user.value = null
      audio.resetAudio()
      return
    }
    viewError.value = err instanceof Error ? err.message : 'Failed to load view'
  } finally {
    viewLoading.value = false
  }
}

async function executeSearch(raw: string) {
  const q = raw.trim()
  if (!q) {
    searchSeq += 1
    if (searchAbort) searchAbort.abort()
    searchLoading.value = false
    searchResults.value = null
    return
  }
  const seq = ++searchSeq
  if (searchAbort) searchAbort.abort()
  searchAbort = new AbortController()
  searchLoading.value = true
  try {
    const res = await playerGet<PlayerSearchResponse>(
      `/api/player/search?q=${encodeURIComponent(q)}&limit=50`,
      searchAbort.signal,
    )
    if (seq === searchSeq) {
      searchResults.value = res
    }
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    if (seq === searchSeq) showError(err, 'Search failed')
  } finally {
    if (seq === searchSeq) searchLoading.value = false
  }
}

function albumMetaText(alb: PlayerAlbum): string {
  const parts: string[] = []
  if (alb.year) parts.push(String(alb.year))
  if (alb.track_count) parts.push(pluralize(alb.track_count, 'track'))
  return parts.join(' · ')
}

async function fetchAlbumTracks(album: PlayerAlbum): Promise<PlayerTrack[]> {
  busyAlbumId.value = album.album_id
  try {
    const res = await playerGet<{ album: PlayerAlbum; tracks: PlayerTrack[] }>(
      `/api/player/albums/${encodeURIComponent(album.album_id)}`,
    )
    return res.tracks
  } catch (err) {
    showError(err, 'Could not load album tracks')
    return []
  } finally {
    if (busyAlbumId.value === album.album_id) busyAlbumId.value = ''
  }
}

async function quickPlayAlbum(album: PlayerAlbum) {
  const tracks = await fetchAlbumTracks(album)
  if (tracks.length) audio.playTrack(tracks[0], tracks, 0, `album:${album.album_id}`)
}

async function quickPlayAlbumNext(album: PlayerAlbum) {
  const tracks = await fetchAlbumTracks(album)
  if (!tracks.length) return
  audio.enqueueListNext(tracks)
  toast.add({ title: `Playing "${album.album}" next`, color: 'success' })
}

async function quickAddAlbumToQueue(album: PlayerAlbum) {
  const tracks = await fetchAlbumTracks(album)
  if (!tracks.length) return
  audio.addListToQueue(tracks)
  toast.add({ title: `Added "${album.album}" to queue`, color: 'success' })
}

async function quickShuffleAlbum(album: PlayerAlbum) {
  const tracks = await fetchAlbumTracks(album)
  if (tracks.length) audio.playShuffled(tracks, `album:${album.album_id}`)
}

const searchAllTracks = computed(() =>
  (searchResults.value?.tracks ?? []).slice(0, SEARCH_ALL_TRACK_LIMIT),
)

const hasAnySearchMatches = computed(() =>
  Boolean(
    searchResults.value &&
      (searchResults.value.artists.length ||
        searchResults.value.albums.length ||
        searchResults.value.tracks.length),
  ),
)

function onSearchInput(val: string) {
  searchQuery.value = val
  if (searchTimer) clearTimeout(searchTimer)
  if (!val.trim()) {
    searchSeq += 1
    if (searchAbort) searchAbort.abort()
    searchLoading.value = false
    searchResults.value = null
    searchTab.value = 'all'
    return
  }
  searchLoading.value = true
  searchTimer = setTimeout(() => {
    void executeSearch(searchQuery.value)
  }, 220)
}

function applyStarState(trackUuid: string, starred: boolean) {
  audio.updateTrackStarred(trackUuid, starred)
  const patchList = (list: PlayerTrack[]) =>
    list.map((t) => (t.track_uuid === trackUuid ? { ...t, starred } : t))
  if (homeData.value) {
    homeData.value = {
      ...homeData.value,
      recently_added: patchList(homeData.value.recently_added),
      recently_played: patchList(homeData.value.recently_played),
    }
  }
  homeTopTracks.value = patchList(homeTopTracks.value)
  tracksList.value = patchList(tracksList.value)
  activeAlbumTracks.value = patchList(activeAlbumTracks.value)
  activeArtistTracks.value = patchList(activeArtistTracks.value)
  activePlaylistTracks.value = patchList(activePlaylistTracks.value)
  recentTracks.value = patchList(recentTracks.value)
  topTracks.value = patchList(topTracks.value)
  if (searchResults.value) {
    searchResults.value = {
      ...searchResults.value,
      tracks: patchList(searchResults.value.tracks),
    }
  }
  if (currentView.value === 'favorites') {
    if (!starred) {
      favorites.value = favorites.value.filter((t) => t.track_uuid !== trackUuid)
    } else {
      void loadCurrentView()
    }
  }
}

async function toggleStar(track: PlayerTrack) {
  try {
    const res = await playerPost<{ track_uuid: string; starred: boolean }>(
      `/api/player/stars/${encodeURIComponent(track.track_uuid)}/toggle`,
    )
    applyStarState(track.track_uuid, res.starred)
    toast.add({
      title: res.starred ? 'Added to Favorites' : 'Removed from Favorites',
      color: 'success',
    })
  } catch (err) {
    showError(err, 'Could not update favorite')
  }
}

function openAddToPlaylist(track: PlayerTrack) {
  trackForPlaylist.value = track
  quickNewPlaylistName.value = ''
  addToPlaylistOpen.value = true
}

async function createPlaylist() {
  const name = newPlaylistName.value.trim()
  if (!name) return
  try {
    const res = await playerPost<{ playlist: PlayerPlaylist }>('/api/player/playlists', { name })
    newPlaylistName.value = ''
    createPlaylistOpen.value = false
    await loadPlaylists()
    toast.add({ title: `Created "${res.playlist.name}"`, color: 'success' })
    if (currentView.value === 'playlists') {
      void router.push(`/player/playlists/${res.playlist.id}`)
    }
  } catch (err) {
    showError(err, 'Could not create playlist')
  }
}

async function addTrackToPlaylist(playlistId: number) {
  const track = trackForPlaylist.value
  if (!track) return
  try {
    await playerPost(`/api/player/playlists/${playlistId}/items`, {
      track_uuid: track.track_uuid,
    })
    addToPlaylistOpen.value = false
    await loadPlaylists()
    if (currentView.value === 'playlist-detail' && activePlaylist.value?.id === playlistId) {
      await loadCurrentView()
    }
    toast.add({ title: 'Added to playlist', color: 'success' })
  } catch (err) {
    showError(err, 'Could not add track to playlist')
  }
}

async function createAndAddToPlaylist() {
  const name = quickNewPlaylistName.value.trim()
  const track = trackForPlaylist.value
  if (!name || !track) return
  try {
    const res = await playerPost<{ playlist: PlayerPlaylist }>('/api/player/playlists', { name })
    await playerPost(`/api/player/playlists/${res.playlist.id}/items`, {
      track_uuid: track.track_uuid,
    })
    quickNewPlaylistName.value = ''
    addToPlaylistOpen.value = false
    await loadPlaylists()
    toast.add({ title: `Added to "${res.playlist.name}"`, color: 'success' })
  } catch (err) {
    showError(err, 'Could not create playlist')
  }
}

function openRenamePlaylist() {
  if (!activePlaylist.value) return
  renamePlaylistName.value = activePlaylist.value.name
  renamePlaylistOpen.value = true
}

async function submitRenamePlaylist() {
  if (!activePlaylist.value) return
  const name = renamePlaylistName.value.trim()
  if (!name) return
  try {
    const res = await playerPatch<{ playlist: PlayerPlaylist }>(
      `/api/player/playlists/${activePlaylist.value.id}`,
      { name },
    )
    activePlaylist.value = res.playlist
    renamePlaylistOpen.value = false
    await loadPlaylists()
    toast.add({ title: 'Playlist renamed', color: 'success' })
  } catch (err) {
    showError(err, 'Could not rename playlist')
  }
}

async function confirmDeletePlaylist() {
  if (!activePlaylist.value) return
  const id = activePlaylist.value.id
  try {
    await playerDelete(`/api/player/playlists/${id}`)
    deletePlaylistOpen.value = false
    await loadPlaylists()
    toast.add({ title: 'Playlist deleted', color: 'success' })
    void router.push('/player/playlists')
  } catch (err) {
    showError(err, 'Could not delete playlist')
  }
}

async function removePlaylistItem(position: number) {
  if (!activePlaylist.value) return
  try {
    await playerDelete(`/api/player/playlists/${activePlaylist.value.id}/items/${position}`)
    await Promise.all([loadCurrentView(), loadPlaylists()])
  } catch (err) {
    showError(err, 'Could not remove item')
  }
}

async function movePlaylistItem(index: number, delta: number) {
  if (!activePlaylist.value) return
  const tracks = activePlaylistTracks.value
  const target = index + delta
  if (target < 0 || target >= tracks.length) return
  const order = tracks.map((_, i) => i)
  const tmp = order[index]
  order[index] = order[target]
  order[target] = tmp
  try {
    await playerPut(`/api/player/playlists/${activePlaylist.value.id}/items/reorder`, { order })
    await loadCurrentView()
  } catch (err) {
    showError(err, 'Could not reorder playlist')
  }
}

function handleKeydown(e: KeyboardEvent) {
  if (!user.value) return
  if ((e.metaKey || e.ctrlKey) && !e.altKey && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    if (
      !queueSlideoverOpen.value &&
      !shortcutsOpen.value &&
      !createPlaylistOpen.value &&
      !renamePlaylistOpen.value &&
      !deletePlaylistOpen.value &&
      !addToPlaylistOpen.value
    ) {
      searchModalOpen.value = !searchModalOpen.value
    }
    return
  }
  if (
    queueSlideoverOpen.value ||
    searchModalOpen.value ||
    shortcutsOpen.value ||
    createPlaylistOpen.value ||
    renamePlaylistOpen.value ||
    deletePlaylistOpen.value ||
    addToPlaylistOpen.value ||
    Boolean(document.querySelector('[role="dialog"]'))
  ) {
    return
  }
  const target = e.target as HTMLElement | null
  if (
    target &&
    (target.tagName === 'INPUT' ||
      target.tagName === 'TEXTAREA' ||
      target.tagName === 'SELECT' ||
      target.isContentEditable)
  ) {
    return
  }
  if (e.metaKey || e.ctrlKey || e.altKey) return

  if (e.key === '?') {
    e.preventDefault()
    shortcutsOpen.value = true
  } else if (e.code === 'Space') {
    e.preventDefault()
    audio.togglePlay()
  } else if (e.key === 'ArrowLeft') {
    e.preventDefault()
    audio.seek(audio.currentTime.value - 5)
  } else if (e.key === 'ArrowRight') {
    e.preventDefault()
    audio.seek(audio.currentTime.value + 5)
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    audio.setVolume(audio.volume.value + 0.05)
  } else if (e.key === 'ArrowDown') {
    e.preventDefault()
    audio.setVolume(audio.volume.value - 0.05)
  } else if (e.key.toLowerCase() === 's') {
    audio.toggleShuffle()
  } else if (e.key.toLowerCase() === 'r') {
    audio.cycleRepeat()
  } else if (e.key.toLowerCase() === 'n') {
    audio.next()
  } else if (e.key.toLowerCase() === 'p') {
    audio.prev()
  } else if (e.key.toLowerCase() === 'm') {
    audio.toggleMute()
  } else if (e.key.toLowerCase() === 'l') {
    void router.push('/player/now-playing')
  } else if (e.key.toLowerCase() === 'f') {
    if (audio.currentTrack.value) {
      audio.fullscreenOpen.value = !audio.fullscreenOpen.value
    }
  } else if (e.key === 'Escape' && audio.fullscreenOpen.value) {
    audio.fullscreenOpen.value = false
  }
}

watch(
  () => route.fullPath,
  () => {
    if (mainRef.value) mainRef.value.scrollTop = 0
    if (currentView.value === 'now-playing') queueSlideoverOpen.value = false
    if (user.value) void loadCurrentView()
    if (user.value && currentView.value === 'search' && !viewLoading.value) {
      focusInputById('player-search-input')
    }
  },
)

watch(
  [() => audio.currentTrack.value, () => audio.isPlaying.value],
  ([track, playing]) => {
    if (typeof document === 'undefined') return
    if (track) {
      document.title = `${playing ? '▶' : '⏸'} ${track.title} — ${track.artist} · Kéo`
    } else {
      document.title = 'Kéo Player'
    }
  },
  { immediate: true },
)

const keyboardShortcuts: Array<{ keys: string[]; label: string }> = [
  { keys: [searchShortcutLabel], label: 'Quick search' },
  { keys: ['Space'], label: 'Play / Pause' },
  { keys: ['←', '→'], label: 'Seek backward / forward 5s' },
  { keys: ['↑', '↓'], label: 'Volume up / down 5%' },
  { keys: ['N', 'P'], label: 'Next / Previous track' },
  { keys: ['S'], label: 'Toggle shuffle' },
  { keys: ['R'], label: 'Cycle repeat mode' },
  { keys: ['M'], label: 'Mute / Unmute' },
  { keys: ['L'], label: 'Open Now Playing' },
  { keys: ['F'], label: 'Toggle fullscreen' },
  { keys: ['Esc'], label: 'Exit fullscreen / close dialog' },
  { keys: ['?'], label: 'Show keyboard shortcuts' },
]

watch(viewLoading, (loading) => {
  if (!loading && user.value && currentView.value === 'search') {
    focusInputById('player-search-input')
  }
})

watch(createPlaylistOpen, (open) => {
  if (open) focusInputById('new-playlist-name')
})

watch(renamePlaylistOpen, (open) => {
  if (open) focusInputById('rename-playlist-name')
})

watch(addToPlaylistOpen, (open) => {
  if (open && !playlists.value.length) focusInputById('quick-playlist-name')
})

watch(
  () => audio.audioError.value,
  (msg) => {
    if (msg) toast.add({ title: msg, color: 'error' })
  },
)

watch(
  () => audio.lastHistoryAt.value,
  () => {
    if (!user.value) return
    if (currentView.value === 'home') {
      void refreshHomeHistory()
    } else if (currentView.value === 'history') {
      void loadCurrentView()
    }
  },
)

watch(mainRef, (el) => {
  if (boundMainEl) {
    boundMainEl.removeEventListener('scroll', scheduleMeasureVirtual)
    boundMainEl = null
  }
  if (el) {
    el.addEventListener('scroll', scheduleMeasureVirtual, { passive: true })
    boundMainEl = el
    void nextTick(measurePlayerVirtual)
  }
})

watch(
  [currentView, () => viewLoading.value],
  () => {
    void nextTick(measurePlayerVirtual)
  },
)

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
  window.addEventListener('resize', scheduleMeasureVirtual, { passive: true })
  void checkAuth()
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown)
  window.removeEventListener('resize', scheduleMeasureVirtual)
  if (boundMainEl) {
    boundMainEl.removeEventListener('scroll', scheduleMeasureVirtual)
    boundMainEl = null
  }
  if (virtualRafId) {
    window.cancelAnimationFrame(virtualRafId)
    virtualRafId = 0
  }
  if (typeof document !== 'undefined') document.title = 'Kéo'
  if (searchTimer) clearTimeout(searchTimer)
  if (searchAbort) searchAbort.abort()
  if (tracksFilterTimer) clearTimeout(tracksFilterTimer)
  if (tracksAbort) tracksAbort.abort()
  if (albumsAbort) albumsAbort.abort()
  if (artistsAbort) artistsAbort.abort()
})
</script>

<template>
  <!-- Loading auth -->
  <div v-if="authChecking" class="min-h-dvh flex items-center justify-center bg-default text-muted">
    <div class="flex items-center gap-2 text-sm">
      <UIcon name="i-material-symbols:progress-activity" class="size-5 animate-spin" aria-hidden="true" />
      <span>Loading Kéo Player…</span>
    </div>
  </div>

  <!-- Listener sign-in -->
  <div v-else-if="!user" class="min-h-dvh flex flex-col items-center justify-center bg-default px-4 py-10">
    <div class="w-full max-w-sm space-y-6">
      <div class="flex flex-col items-center text-center gap-2">
        <KeoLogo variant="lockup" :size="36" class="text-highlighted" />
        <p class="text-sm text-muted">Sign in with your listener account to play music.</p>
      </div>

      <UAlert v-if="loginError" color="error" variant="soft" :title="loginError" />

      <form class="space-y-4" @submit.prevent="handleLogin">
        <UFormField label="Username" name="player-username">
          <UInput
            id="player-username"
            v-model="loginUsername"
            name="player-username"
            autocomplete="username"
            placeholder="Your listener username"
            class="w-full"
          />
        </UFormField>
        <UFormField label="Password" name="player-password">
          <UInput
            id="player-password"
            v-model="loginPassword"
            name="player-password"
            type="password"
            autocomplete="current-password"
            placeholder="Password"
            class="w-full"
          />
        </UFormField>
        <UButton
          type="submit"
          color="primary"
          variant="solid"
          block
          :loading="loginBusy"
        >
          Sign in
        </UButton>
      </form>
    </div>
  </div>

  <!-- Authenticated Player Shell -->
  <div v-else class="h-dvh flex flex-col bg-default text-default overflow-hidden">
    <div class="flex-1 min-h-0 flex overflow-hidden">
      <!-- Desktop Left Rail -->
      <aside class="hidden md:flex w-60 shrink-0 flex-col border-r border-default bg-default">
        <div class="h-16 px-4 flex items-center justify-between border-b border-default shrink-0">
          <RouterLink to="/player" class="flex items-center">
            <KeoLogo variant="lockup" :size="32" class="text-highlighted" />
          </RouterLink>
          <span class="text-xs uppercase tracking-wider text-muted font-medium">Player</span>
        </div>

        <nav class="flex-1 overflow-y-auto px-3 py-3 space-y-5" aria-label="Player navigation">
          <button
            type="button"
            data-testid="player-search-trigger"
            class="w-full h-10 px-3 rounded-lg border border-default bg-elevated/60 hover:bg-elevated text-sm text-muted flex items-center justify-between gap-2 transition-colors cursor-pointer"
            aria-label="Quick search"
            @click="searchModalOpen = true"
          >
            <span class="flex items-center gap-2 min-w-0">
              <UIcon name="i-material-symbols:search-rounded" class="size-4 shrink-0" aria-hidden="true" />
              <span class="truncate">Search…</span>
            </span>
            <UKbd size="sm" data-testid="player-search-shortcut">{{ searchShortcutLabel }}</UKbd>
          </button>

          <div class="space-y-1">
            <RouterLink
              v-for="item in navItems"
              :key="item.to"
              :to="item.to"
              class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-[15px] leading-6 font-medium transition-colors"
              :class="
                isNavActive(item.view)
                  ? 'bg-primary/10 text-primary'
                  : 'text-default hover:bg-elevated/60'
              "
            >
              <UIcon :name="item.icon" class="size-5 shrink-0" aria-hidden="true" />
              <span class="truncate">{{ item.label }}</span>
            </RouterLink>
            <RouterLink
              to="/player/now-playing"
              class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-[15px] leading-6 font-medium transition-colors"
              :class="
                isNavActive('now-playing')
                  ? 'bg-primary/10 text-primary'
                  : 'text-default hover:bg-elevated/60'
              "
            >
              <UIcon name="i-material-symbols:graphic-eq-rounded" class="size-5 shrink-0" aria-hidden="true" />
              <span class="truncate">Now Playing</span>
            </RouterLink>
          </div>

          <div class="space-y-1">
            <div class="flex items-center justify-between px-3 pb-1">
              <span class="text-xs uppercase tracking-wider text-muted font-medium">Your Playlists</span>
              <UButton
                size="sm"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:add-rounded"
                class="min-h-9 min-w-9 justify-center"
                aria-label="New playlist"
                @click="createPlaylistOpen = true"
              />
            </div>
            <RouterLink
              v-for="pl in playlists"
              :key="pl.id"
              :to="`/player/playlists/${pl.id}`"
              class="flex items-center justify-between gap-2 px-3 py-1.5 rounded-lg text-sm transition-colors"
              :class="
                currentView === 'playlist-detail' && String(route.params.playlistId) === String(pl.id)
                  ? 'bg-primary/10 text-primary font-medium'
                  : 'text-muted hover:text-default hover:bg-elevated/60'
              "
            >
              <span class="truncate">{{ pl.name }}</span>
              <span class="text-xs tabular-nums opacity-70">{{ pl.track_count }}</span>
            </RouterLink>
          </div>
        </nav>

        <div class="p-3 border-t border-default shrink-0">
          <UDropdownMenu :items="userMenuItems" :content="{ align: 'start', side: 'top' }">
            <UButton color="neutral" variant="ghost" block class="justify-between">
              <span class="flex items-center gap-2 min-w-0">
                <span class="size-7 rounded-full bg-primary/15 text-primary text-xs font-semibold flex items-center justify-center shrink-0">
                  {{ (user.display_name || user.username).slice(0, 1).toUpperCase() }}
                </span>
                <span class="truncate text-sm">{{ user.display_name || user.username }}</span>
              </span>
              <UIcon name="i-material-symbols:unfold-more-rounded" class="size-4 text-muted shrink-0" aria-hidden="true" />
            </UButton>
          </UDropdownMenu>
        </div>
      </aside>

      <!-- Main Column -->
      <div class="flex-1 min-w-0 flex flex-col overflow-hidden">
        <!-- Mobile Top Bar -->
        <header class="md:hidden h-14 px-4 flex items-center justify-between border-b border-default bg-default shrink-0">
          <RouterLink to="/player" class="flex items-center">
            <KeoLogo variant="lockup" :size="24" class="text-highlighted" />
          </RouterLink>
          <div class="flex items-center gap-1">
            <UButton
              color="neutral"
              variant="ghost"
              icon="i-material-symbols:search-rounded"
              aria-label="Search"
              to="/player/search"
            />
            <UDropdownMenu :items="userMenuItems" :content="{ align: 'end' }">
              <UButton
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:account-circle-outline"
                aria-label="Listener menu"
              />
            </UDropdownMenu>
          </div>
        </header>

        <!-- Scrollable Content -->
        <main
          ref="mainRef"
          class="flex-1 min-h-0"
          :class="
            currentView === 'now-playing'
              ? 'overflow-hidden p-2 sm:p-3 pb-16 md:pb-3 flex flex-col'
              : 'overflow-y-auto px-4 sm:px-6 py-5 pb-36 md:pb-6'
          "
        >
          <UAlert v-if="viewError" color="error" variant="soft" :title="viewError" class="mb-4" />

          <!-- Now Playing embedded view -->
          <PlayerNowPlaying
            v-if="currentView === 'now-playing'"
            ref="nowPlayingRef"
            @toggle-fullscreen="audio.fullscreenOpen.value = true"
            @toggle-star="toggleStar"
            @add-to-playlist="openAddToPlaylist"
          />

          <!-- Skeleton while loading (single accessible status container matched to view) -->
          <div
            v-else-if="viewLoading"
            role="status"
            aria-busy="true"
            aria-label="Loading view"
            class="space-y-5"
          >
            <div class="h-8 w-48 rounded-lg bg-elevated animate-pulse" aria-hidden="true" />
            <div
              v-if="currentView === 'playlists'"
              class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4"
              aria-hidden="true"
            >
              <div v-for="n in 6" :key="n" class="h-18 rounded-xl border border-default bg-elevated animate-pulse" />
            </div>
            <div
              v-else-if="
                currentView === 'tracks' ||
                currentView === 'playlist-detail' ||
                currentView === 'favorites' ||
                currentView === 'history'
              "
              class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default"
              aria-hidden="true"
            >
              <div v-for="n in 6" :key="n" class="flex items-center gap-3 px-3.5 py-2.5">
                <div class="size-10 rounded-md bg-elevated animate-pulse shrink-0" />
                <div class="flex-1 space-y-2">
                  <div class="h-3.5 w-48 max-w-full rounded bg-elevated animate-pulse" />
                  <div class="h-3 w-32 max-w-full rounded bg-elevated animate-pulse" />
                </div>
              </div>
            </div>
            <div
              v-else
              class="grid gap-x-4 gap-y-6"
              :style="{ gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))' }"
              aria-hidden="true"
            >
              <div v-for="n in 10" :key="n" class="flex flex-col gap-2">
                <div class="aspect-square w-full rounded-lg bg-elevated animate-pulse" />
                <div class="h-4 w-3/4 rounded bg-elevated animate-pulse" />
                <div class="h-3 w-1/2 rounded bg-elevated animate-pulse" />
              </div>
            </div>
          </div>

          <!-- Home -->
          <div v-else-if="currentView === 'home'" class="space-y-8">
            <div class="flex items-center justify-between gap-3">
              <div>
                <h1 class="text-2xl font-semibold text-highlighted">
                  Welcome back, {{ user.display_name || user.username }}
                </h1>
                <p class="text-sm text-muted">Listen to your Kéo library.</p>
              </div>
              <UButton
                v-if="homeData?.recently_added.length"
                color="primary"
                variant="solid"
                icon="i-material-symbols:play-arrow-rounded"
                @click="audio.playTrack(homeData.recently_added[0], homeData.recently_added, 0)"
              >
                Play
              </UButton>
            </div>

            <section v-if="homeData?.recently_played.length" class="space-y-3">
              <h2 class="text-lg font-semibold text-highlighted">Recently played</h2>
              <div class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, idx) in homeData.recently_played"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.artist"
                  :trailing-text="formatTime(track.duration)"
                  hide-trailing-on-mobile
                  @play="audio.playTrack(track, homeData.recently_played, idx)"
                  @toggle-star="toggleStar(track)"
                  @add-to-playlist="openAddToPlaylist(track)"
                  @cover-error="markCoverBroken"
                />
              </div>
            </section>

            <section v-if="homeRandomAlbums.length" class="space-y-3" data-testid="home-albums-to-spin">
              <div class="flex items-center justify-between gap-2">
                <h2 class="text-lg font-semibold text-highlighted">Albums to spin</h2>
                <div class="flex items-center gap-1">
                  <UButton
                    color="neutral"
                    variant="ghost"
                    size="sm"
                    icon="i-material-symbols:refresh-rounded"
                    aria-label="Refresh albums"
                    data-testid="refresh-random-albums"
                    class="min-h-8 min-w-8 justify-center"
                    :loading="refreshingAlbums"
                    @click="refreshRandomAlbums"
                  />
                  <UButton to="/player/albums" variant="ghost" color="neutral" size="sm">View all</UButton>
                </div>
              </div>
              <div
                class="grid gap-x-4 gap-y-6"
                :style="{ gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))' }"
              >
                <PlayerAlbumCard
                  v-for="alb in homeRandomAlbums"
                  :key="alb.album_id"
                  :album="alb"
                  :cover-url="coverSrc(alb.cover_url)"
                  :subtitle="alb.artist"
                  :loading="busyAlbumId === alb.album_id"
                  @cover-error="markCoverBroken"
                  @play="quickPlayAlbum"
                  @play-next="quickPlayAlbumNext"
                  @add-to-queue="quickAddAlbumToQueue"
                  @shuffle="quickShuffleAlbum"
                />
              </div>
            </section>

            <section v-if="homeTopTracks.length" class="space-y-3" data-testid="home-most-played">
              <div class="flex items-center justify-between gap-2">
                <h2 class="text-lg font-semibold text-highlighted">Most played</h2>
                <UButton variant="ghost" color="neutral" size="sm" @click="openTopTracksHistory">View all</UButton>
              </div>
              <div class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, idx) in homeTopTracks"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  leading-mode="rank"
                  :leading-number="idx + 1"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.artist"
                  :trailing-text="pluralize(track.play_count ?? 0, 'play')"
                  hide-trailing-on-mobile
                  @play="audio.playTrack(track, homeTopTracks, idx)"
                  @toggle-star="toggleStar(track)"
                  @add-to-playlist="openAddToPlaylist(track)"
                  @cover-error="markCoverBroken"
                />
              </div>
            </section>

            <section v-if="homeData?.recently_added.length" class="space-y-3" data-testid="home-recently-added">
              <div class="flex items-center justify-between gap-2">
                <h2 class="text-lg font-semibold text-highlighted">Recently added</h2>
                <UButton
                  to="/player/tracks"
                  variant="ghost"
                  color="neutral"
                  size="sm"
                  data-testid="home-recently-added-view-all"
                >
                  View all
                </UButton>
              </div>
              <div class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, idx) in homeData.recently_added"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.album ? `${track.artist} · ${track.album}` : track.artist"
                  :trailing-text="formatTime(track.duration)"
                  hide-trailing-on-mobile
                  @play="audio.playTrack(track, homeData.recently_added, idx)"
                  @toggle-star="toggleStar(track)"
                  @add-to-playlist="openAddToPlaylist(track)"
                  @cover-error="markCoverBroken"
                />
              </div>
            </section>

            <UEmpty
              v-if="homeData && !homeData.recently_added.length && !homeData.random_albums.length"
              icon="i-material-symbols:library-music-outline-rounded"
              title="No playable tracks yet"
              description="Add music in Kéo Manager to start listening."
            />
          </div>

          <!-- Albums grid -->
          <div v-else-if="currentView === 'albums'" class="space-y-5">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 class="text-2xl font-semibold text-highlighted">Albums</h1>
                <p v-if="albumsTotal" class="text-sm text-muted tabular-nums">{{ pluralize(albumsTotal, 'album') }}</p>
              </div>
              <USelect
                id="player-albums-sort"
                v-model="albumSort"
                name="player_albums_sort"
                aria-label="Sort albums"
                :items="albumSortItems"
                class="w-36"
                @update:model-value="loadAlbums(true)"
              />
            </div>
            <div
              v-if="albums.length"
              ref="virtualListRef"
              :style="{ paddingTop: `${albumsWindow.padTop}px`, paddingBottom: `${albumsWindow.padBottom}px` }"
            >
              <div
                class="grid gap-x-4 gap-y-6"
                :style="{ gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))' }"
              >
                <PlayerAlbumCard
                  v-for="alb in visibleAlbums"
                  :key="alb.album_id"
                  :album="alb"
                  :cover-url="coverSrc(alb.cover_url)"
                  :subtitle="alb.artist"
                  :meta="albumMetaText(alb)"
                  :loading="busyAlbumId === alb.album_id"
                  @cover-error="markCoverBroken"
                  @play="quickPlayAlbum"
                  @play-next="quickPlayAlbumNext"
                  @add-to-queue="quickAddAlbumToQueue"
                  @shuffle="quickShuffleAlbum"
                />
              </div>
            </div>
            <div v-if="albums.length < albumsTotal" class="flex justify-center pt-1">
              <UButton
                color="neutral"
                variant="outline"
                :loading="albumsLoadingMore"
                @click="loadAlbums(false)"
              >
                Load more ({{ albumsTotal - albums.length }} remaining)
              </UButton>
            </div>
            <UEmpty v-if="!albums.length" icon="i-material-symbols:album-outline" title="No albums found" />
          </div>

          <!-- Album detail -->
          <div v-else-if="currentView === 'album-detail' && activeAlbum" class="space-y-5">
            <div
              data-testid="album-detail-header"
              :data-has-ambient="coverSrc(activeAlbum.cover_url) ? 'true' : 'false'"
              class="relative overflow-hidden rounded-2xl border border-default/60 p-5 sm:p-6"
            >
              <div class="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
                <template v-if="coverSrc(activeAlbum.cover_url)">
                  <img
                    :src="coverSrc(activeAlbum.cover_url)"
                    alt=""
                    class="size-full object-cover scale-125 blur-3xl opacity-25 dark:opacity-30 saturate-150"
                  />
                  <div class="absolute inset-0 bg-gradient-to-b from-default/35 via-default/75 to-default" />
                </template>
                <div v-else class="absolute inset-0 bg-gradient-to-br from-primary/10 via-elevated/40 to-default" />
              </div>

              <div class="relative z-10 flex flex-col sm:flex-row gap-5 sm:items-end">
                <div class="size-40 sm:size-44 rounded-2xl overflow-hidden bg-muted shrink-0 flex items-center justify-center ring-1 ring-inset ring-black/10 dark:ring-white/10 shadow-lg">
                  <img v-if="coverSrc(activeAlbum.cover_url)" :src="coverSrc(activeAlbum.cover_url)" :alt="activeAlbum.album" class="size-full object-cover" @error="markCoverBroken(activeAlbum.cover_url)" />
                  <UIcon v-else name="i-material-symbols:album-outline" class="size-14 text-muted" aria-hidden="true" />
                </div>
                <div class="space-y-2 min-w-0">
                  <p class="text-xs uppercase tracking-wider text-muted font-medium">{{ activeAlbum.album_type || 'Album' }}</p>
                  <h1 class="text-2xl sm:text-3xl font-semibold text-highlighted">{{ activeAlbum.album }}</h1>
                  <div class="flex flex-wrap items-center gap-x-1.5 gap-y-1 text-sm text-muted">
                    <RouterLink
                      v-if="activeAlbum.artist_id"
                      :to="`/player/artists/${activeAlbum.artist_id}`"
                      class="hover:text-highlighted hover:underline"
                    >
                      {{ activeAlbum.artist }}
                    </RouterLink>
                    <span v-else>{{ activeAlbum.artist }}</span>
                    <span v-if="activeAlbum.year">· {{ activeAlbum.year }}</span>
                    <span>· {{ pluralize(activeAlbumTracks.length, 'track') }}</span>
                    <span v-if="albumTotalDuration" data-testid="album-total-duration" class="tabular-nums">
                      · {{ albumTotalDuration }}
                    </span>
                    <UBadge
                      v-if="albumGenre"
                      color="neutral"
                      variant="soft"
                      size="sm"
                      class="ml-1"
                      data-testid="album-genre-chip"
                    >
                      {{ albumGenre }}
                    </UBadge>
                  </div>
                  <div class="flex flex-wrap items-center gap-2 pt-1">
                    <UButton
                      v-if="activeAlbumTracks.length"
                      color="primary"
                      variant="solid"
                      icon="i-material-symbols:play-arrow-rounded"
                      @click="audio.playTrack(activeAlbumTracks[0], activeAlbumTracks, 0, `album:${activeAlbum.album_id}`)"
                    >
                      Play album
                    </UButton>
                    <UButton
                      v-if="activeAlbumTracks.length > 1"
                      color="neutral"
                      variant="outline"
                      icon="i-material-symbols:shuffle-rounded"
                      @click="audio.playShuffled(activeAlbumTracks, `album:${activeAlbum.album_id}`)"
                    >
                      Shuffle
                    </UButton>
                    <UButton
                      v-if="activeAlbumTracks.length"
                      color="neutral"
                      variant="outline"
                      icon="i-material-symbols:playlist-play-rounded"
                      data-testid="album-play-next-btn"
                      @click="audio.enqueueListNext(activeAlbumTracks); toast.add({ title: `Playing '${activeAlbum.album}' next`, color: 'success' })"
                    >
                      Play next
                    </UButton>
                    <UButton
                      v-if="activeAlbumTracks.length"
                      color="neutral"
                      variant="outline"
                      icon="i-material-symbols:add-to-queue-rounded"
                      data-testid="album-add-queue-btn"
                      @click="audio.addListToQueue(activeAlbumTracks); toast.add({ title: `Added '${activeAlbum.album}' to queue`, color: 'success' })"
                    >
                      Add to queue
                    </UButton>
                    <UButton to="/player/albums" color="neutral" variant="ghost">Back</UButton>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="activeAlbumTracks.length" class="flex items-center gap-2">
              <UInput
                id="album-track-filter"
                v-model="albumTrackFilter"
                name="album_track_filter"
                icon="i-material-symbols:search-rounded"
                placeholder="Filter tracks in album…"
                class="w-full sm:max-w-xs"
              >
                <template v-if="albumTrackFilter" #trailing>
                  <UButton
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    icon="i-material-symbols:close-rounded"
                    aria-label="Clear filter"
                    @click="albumTrackFilter = ''"
                  />
                </template>
              </UInput>
            </div>

            <div
              v-if="filteredAlbumDiscGroups.length"
              class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default"
            >
              <template v-for="group in filteredAlbumDiscGroups" :key="`disc-${group.disc}`">
                <div
                  v-if="hasMultipleDiscs"
                  data-testid="disc-header"
                  class="px-3.5 py-2 text-xs font-semibold uppercase tracking-wider text-muted bg-muted/40"
                >
                  Disc {{ group.disc }}
                </div>
                <PlayerTrackRow
                  v-for="{ track, flatIdx } in group.items"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  leading-mode="number"
                  :leading-number="track.track_number ?? flatIdx + 1"
                  :subtitle="albumTrackSubtitle(track, activeAlbum)"
                  :trailing-text="formatTime(track.duration)"
                  row-test-id="album-track-row"
                  @play="audio.playTrack(track, activeAlbumTracks, flatIdx, `album:${activeAlbum.album_id}`)"
                  @toggle-star="toggleStar(track)"
                  @add-to-playlist="openAddToPlaylist(track)"
                />
              </template>
            </div>
            <UEmpty
              v-else-if="albumTrackFilter.trim()"
              icon="i-material-symbols:search-off-rounded"
              title="No matching tracks"
            >
              <template #actions>
                <UButton color="neutral" variant="outline" @click="albumTrackFilter = ''">Clear filter</UButton>
              </template>
            </UEmpty>
          </div>

          <!-- Artists grid -->
          <div v-else-if="currentView === 'artists'" class="space-y-5">
            <div>
              <h1 class="text-2xl font-semibold text-highlighted">Artists</h1>
              <p v-if="artistsTotal" class="text-sm text-muted tabular-nums">{{ pluralize(artistsTotal, 'artist') }}</p>
            </div>
            <div
              v-if="artists.length"
              ref="virtualListRef"
              :style="{ paddingTop: `${artistsWindow.padTop}px`, paddingBottom: `${artistsWindow.padBottom}px` }"
            >
              <div
                class="grid gap-x-4 gap-y-6"
                :style="{ gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))' }"
              >
                <RouterLink
                  v-for="art in visibleArtists"
                  :key="art.artist_id"
                  :to="`/player/artists/${art.artist_id}`"
                  class="group flex flex-col text-center min-w-0"
                >
                  <div
                    data-testid="player-artist-avatar"
                    class="aspect-square w-full overflow-hidden rounded-full bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:shadow-md group-hover:ring-primary/40 flex items-center justify-center"
                  >
                    <img
                      v-if="artistCoverSrc(art.cover_url)"
                      :src="artistCoverSrc(art.cover_url)"
                      :alt="art.artist"
                      loading="lazy"
                      decoding="async"
                      class="size-full object-cover group-hover:scale-[1.03] transition-transform duration-200"
                      :class="isArtistCoverLocal(art.cover_url) ? '' : 'object-top'"
                      @error="markArtistCoverBroken(art.cover_url)"
                    />
                    <span v-else class="text-3xl font-semibold text-muted select-none">
                      {{ art.artist.trim().slice(0, 1).toUpperCase() || '?' }}
                    </span>
                  </div>
                  <div class="pt-2 flex flex-col gap-0.5 min-w-0">
                    <p class="font-track leading-snug text-highlighted group-hover:text-primary transition-colors truncate">{{ art.artist }}</p>
                    <p class="text-xs text-muted tabular-nums">{{ pluralize(art.track_count, 'track') }}</p>
                  </div>
                </RouterLink>
              </div>
            </div>
            <div v-if="artists.length < artistsTotal" class="flex justify-center pt-1">
              <UButton
                color="neutral"
                variant="outline"
                :loading="artistsLoadingMore"
                @click="loadArtists(false)"
              >
                Load more ({{ artistsTotal - artists.length }} remaining)
              </UButton>
            </div>
            <UEmpty v-if="!artists.length" icon="i-material-symbols:person-outline-rounded" title="No artists found" />
          </div>

          <!-- Artist detail -->
          <div v-else-if="currentView === 'artist-detail' && activeArtist" class="space-y-6">
            <div class="flex flex-col sm:flex-row gap-4 sm:items-center">
              <div
                class="size-28 overflow-hidden rounded-full bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 shrink-0 flex items-center justify-center"
              >
                <img
                  v-if="artistCoverSrc(activeArtist.cover_url)"
                  :src="artistCoverSrc(activeArtist.cover_url)"
                  :alt="activeArtist.artist"
                  class="size-full object-cover"
                  :class="isArtistCoverLocal(activeArtist.cover_url) ? '' : 'object-top'"
                  @error="markArtistCoverBroken(activeArtist.cover_url)"
                />
                <span v-else class="text-4xl font-semibold text-muted select-none">
                  {{ activeArtist.artist.trim().slice(0, 1).toUpperCase() || '?' }}
                </span>
              </div>
              <div class="space-y-2">
                <h1 class="text-2xl sm:text-3xl font-semibold text-highlighted">{{ activeArtist.artist }}</h1>
                <p class="text-sm text-muted tabular-nums">
                  {{ pluralize(activeArtistAlbums.length, 'album') }} · {{ pluralize(activeArtistTracks.length, 'track') }}
                </p>
                <div class="flex flex-wrap items-center gap-2">
                  <UButton
                    v-if="activeArtistTracks.length"
                    color="primary"
                    variant="solid"
                    icon="i-material-symbols:play-arrow-rounded"
                    @click="audio.playTrack(activeArtistTracks[0], activeArtistTracks, 0, `artist:${activeArtist.artist_id}`)"
                  >
                    Play all
                  </UButton>
                  <UButton
                    v-if="activeArtistTracks.length > 1"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:shuffle-rounded"
                    @click="audio.playShuffled(activeArtistTracks, `artist:${activeArtist.artist_id}`)"
                  >
                    Shuffle
                  </UButton>
                  <UButton to="/player/artists" color="neutral" variant="outline">Back</UButton>
                </div>
              </div>
            </div>

            <section v-if="activeArtistAlbums.length" class="space-y-3">
              <h2 class="text-lg font-semibold text-highlighted">Albums</h2>
              <div
                class="grid gap-x-4 gap-y-6"
                :style="{ gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))' }"
              >
                <PlayerAlbumCard
                  v-for="alb in activeArtistAlbums"
                  :key="alb.album_id"
                  :album="alb"
                  :cover-url="coverSrc(alb.cover_url)"
                  :subtitle="String(alb.year || alb.album_type || '')"
                  :loading="busyAlbumId === alb.album_id"
                  @cover-error="markCoverBroken"
                  @play="quickPlayAlbum"
                  @play-next="quickPlayAlbumNext"
                  @add-to-queue="quickAddAlbumToQueue"
                  @shuffle="quickShuffleAlbum"
                />
              </div>
            </section>

            <section class="space-y-3">
              <h2 class="text-lg font-semibold text-highlighted">Tracks</h2>
              <div class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, idx) in activeArtistTracks"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.album"
                  :trailing-text="formatTime(track.duration)"
                  @play="audio.playTrack(track, activeArtistTracks, idx, `artist:${activeArtist.artist_id}`)"
                  @toggle-star="toggleStar(track)"
                  @add-to-playlist="openAddToPlaylist(track)"
                  @cover-error="markCoverBroken"
                />
              </div>
            </section>
          </div>

          <!-- Tracks (all) -->
          <div v-else-if="currentView === 'tracks'" class="space-y-5">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 class="text-2xl font-semibold text-highlighted">Tracks</h1>
                <p class="text-sm text-muted tabular-nums">{{ pluralize(tracksTotal, 'track') }}</p>
              </div>
              <div v-if="tracksList.length" class="flex flex-wrap items-center gap-2">
                <UButton
                  color="primary"
                  variant="solid"
                  icon="i-material-symbols:play-arrow-rounded"
                  @click="audio.playTrack(tracksList[0], tracksList, 0, 'tracks')"
                >
                  Play all
                </UButton>
                <UButton
                  v-if="tracksList.length > 1"
                  color="neutral"
                  variant="outline"
                  icon="i-material-symbols:shuffle-rounded"
                  @click="audio.playShuffled(tracksList, 'tracks')"
                >
                  Shuffle
                </UButton>
              </div>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <UInput
                id="player-tracks-filter"
                name="player_tracks_filter"
                :model-value="tracksFilter"
                icon="i-material-symbols:search-rounded"
                placeholder="Filter by title, artist, or album…"
                class="flex-1 min-w-[200px] sm:max-w-sm"
                @update:model-value="(val) => onTracksFilterInput(String(val ?? ''))"
              >
                <template v-if="tracksFilter" #trailing>
                  <UButton
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    icon="i-material-symbols:close-rounded"
                    aria-label="Clear filter"
                    @click="onTracksFilterInput('')"
                  />
                </template>
              </UInput>

              <div class="flex items-center gap-1.5">
                <USelect
                  id="player-tracks-sort"
                  :model-value="tracksSort"
                  name="player_tracks_sort"
                  aria-label="Sort tracks"
                  :items="tracksSortItems"
                  class="w-32"
                  @update:model-value="(val) => onTracksSortChange(String(val ?? 'recent'))"
                />
                <UButton
                  color="neutral"
                  variant="outline"
                  data-testid="tracks-order-toggle"
                  :icon="tracksOrder === 'asc' ? 'i-material-symbols:arrow-upward-rounded' : 'i-material-symbols:arrow-downward-rounded'"
                  :aria-label="tracksOrder === 'asc' ? 'Sort ascending' : 'Sort descending'"
                  class="min-h-9 min-w-9 justify-center"
                  @click="toggleTracksOrder"
                />
              </div>
            </div>

            <div
              v-if="tracksList.length"
              ref="virtualListRef"
              :style="{ paddingTop: `${tracksWindow.padTop}px`, paddingBottom: `${tracksWindow.padBottom}px` }"
            >
              <div class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, localIdx) in visibleTracks"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.album ? `${track.artist} · ${track.album}` : track.artist"
                  :trailing-text="formatTime(track.duration)"
                  hide-trailing-on-mobile
                  row-test-id="tracks-page-row"
                  @play="audio.playTrack(track, tracksList, tracksWindow.start + localIdx, 'tracks')"
                  @toggle-star="toggleStar(track)"
                  @add-to-playlist="openAddToPlaylist(track)"
                  @cover-error="markCoverBroken"
                />
              </div>
            </div>

            <div v-if="tracksList.length < tracksTotal" class="flex justify-center pt-1">
              <UButton
                color="neutral"
                variant="outline"
                :loading="tracksLoadingMore"
                @click="loadTracks(false)"
              >
                Load more ({{ tracksTotal - tracksList.length }} remaining)
              </UButton>
            </div>

            <UEmpty
              v-if="!tracksList.length"
              :icon="tracksFilter.trim() ? 'i-material-symbols:search-off-rounded' : 'i-material-symbols:music-note-rounded'"
              :title="tracksFilter.trim() ? 'No matching tracks' : 'No tracks found'"
            >
              <template v-if="tracksFilter.trim()" #actions>
                <UButton color="neutral" variant="outline" @click="onTracksFilterInput('')">Clear filter</UButton>
              </template>
            </UEmpty>
          </div>

          <!-- Search -->
          <div v-else-if="currentView === 'search'" class="space-y-6">
            <div class="space-y-2">
              <h1 class="text-2xl font-semibold text-highlighted">Search</h1>
              <UInput
                id="player-search-input"
                name="player-search-input"
                :model-value="searchQuery"
                icon="i-material-symbols:search-rounded"
                placeholder="Search tracks, albums, or artists…"
                autofocus
                class="w-full max-w-lg"
                @update:model-value="(val) => onSearchInput(String(val ?? ''))"
              />
            </div>

            <div
              v-if="searchLoading"
              role="status"
              aria-busy="true"
              class="flex items-center gap-2 text-sm text-muted py-4"
            >
              <UIcon name="i-material-symbols:progress-activity" class="size-4 animate-spin" aria-hidden="true" />
              <span>Searching…</span>
            </div>

            <template v-else-if="searchResults && searchQuery.trim()">
              <template v-if="hasAnySearchMatches">
                <div class="flex flex-wrap items-center gap-1.5" data-testid="search-tabs">
                  <UButton
                    size="sm"
                    :color="searchTab === 'all' ? 'primary' : 'neutral'"
                    :variant="searchTab === 'all' ? 'soft' : 'ghost'"
                    @click="searchTab = 'all'"
                  >
                    All
                  </UButton>
                  <UButton
                    size="sm"
                    :color="searchTab === 'artists' ? 'primary' : 'neutral'"
                    :variant="searchTab === 'artists' ? 'soft' : 'ghost'"
                    @click="searchTab = 'artists'"
                  >
                    Artists ({{ searchResults.artists.length }})
                  </UButton>
                  <UButton
                    size="sm"
                    :color="searchTab === 'albums' ? 'primary' : 'neutral'"
                    :variant="searchTab === 'albums' ? 'soft' : 'ghost'"
                    @click="searchTab = 'albums'"
                  >
                    Albums ({{ searchResults.albums.length }})
                  </UButton>
                  <UButton
                    size="sm"
                    :color="searchTab === 'tracks' ? 'primary' : 'neutral'"
                    :variant="searchTab === 'tracks' ? 'soft' : 'ghost'"
                    @click="searchTab = 'tracks'"
                  >
                    Tracks ({{ searchResults.tracks.length }})
                  </UButton>
                </div>

                <!-- 1. Artists -->
                <section
                  v-if="(searchTab === 'all' || searchTab === 'artists') && searchResults.artists.length"
                  class="space-y-2.5"
                  data-testid="search-section-artists"
                >
                  <h2 class="text-lg font-semibold text-highlighted">Artists</h2>
                  <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3">
                    <RouterLink
                      v-for="art in searchResults.artists"
                      :key="art.artist_id"
                      :to="`/player/artists/${art.artist_id}`"
                      class="flex items-center gap-3 p-2.5 rounded-xl border border-default bg-default hover:bg-elevated/60 transition-colors min-w-0"
                    >
                      <div class="size-12 rounded-full overflow-hidden bg-muted shrink-0 flex items-center justify-center ring-1 ring-inset ring-black/10 dark:ring-white/10">
                        <img
                          v-if="artistCoverSrc(art.cover_url)"
                          :src="artistCoverSrc(art.cover_url)"
                          :alt="art.artist"
                          class="size-full object-cover"
                          :class="isArtistCoverLocal(art.cover_url) ? '' : 'object-top'"
                          @error="markArtistCoverBroken(art.cover_url)"
                        />
                        <span v-else class="text-lg font-semibold text-muted select-none">
                          {{ art.artist.trim().slice(0, 1).toUpperCase() || '?' }}
                        </span>
                      </div>
                      <div class="min-w-0">
                        <p class="font-track text-highlighted truncate">{{ art.artist }}</p>
                        <p class="text-xs text-muted tabular-nums">{{ pluralize(art.track_count, 'track') }}</p>
                      </div>
                    </RouterLink>
                  </div>
                </section>
                <UEmpty
                  v-else-if="searchTab === 'artists'"
                  icon="i-material-symbols:person-outline-rounded"
                  title="No matching artists"
                />

                <!-- 2. Albums -->
                <section
                  v-if="(searchTab === 'all' || searchTab === 'albums') && searchResults.albums.length"
                  class="space-y-2.5"
                  data-testid="search-section-albums"
                >
                  <h2 class="text-lg font-semibold text-highlighted">Albums</h2>
                  <div
                    class="grid gap-x-4 gap-y-6"
                    :style="{ gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))' }"
                  >
                    <PlayerAlbumCard
                      v-for="alb in searchResults.albums"
                      :key="alb.album_id"
                      :album="alb"
                      :cover-url="coverSrc(alb.cover_url)"
                      :subtitle="alb.artist"
                      :loading="busyAlbumId === alb.album_id"
                      @cover-error="markCoverBroken"
                      @play="quickPlayAlbum"
                      @play-next="quickPlayAlbumNext"
                      @add-to-queue="quickAddAlbumToQueue"
                      @shuffle="quickShuffleAlbum"
                    />
                  </div>
                </section>
                <UEmpty
                  v-else-if="searchTab === 'albums'"
                  icon="i-material-symbols:album-outline"
                  title="No matching albums"
                />

                <!-- 3. Tracks -->
                <section
                  v-if="(searchTab === 'all' || searchTab === 'tracks') && searchResults.tracks.length"
                  class="space-y-2.5"
                  data-testid="search-section-tracks"
                >
                  <div class="flex items-center justify-between gap-2">
                    <h2 class="text-lg font-semibold text-highlighted">Tracks</h2>
                    <UButton
                      v-if="searchTab === 'all' && searchResults.tracks.length > SEARCH_ALL_TRACK_LIMIT"
                      size="sm"
                      color="primary"
                      variant="ghost"
                      trailing-icon="i-material-symbols:arrow-forward-rounded"
                      @click="searchTab = 'tracks'"
                    >
                      View all {{ searchResults.tracks.length }} tracks
                    </UButton>
                  </div>
                  <div class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                    <PlayerTrackRow
                      v-for="(track, idx) in (searchTab === 'all' ? searchAllTracks : searchResults.tracks)"
                      :key="track.track_uuid"
                      :track="track"
                      :active="isCurrentTrack(track.track_uuid)"
                      :is-playing="audio.isPlaying.value"
                      :menu-items="trackMenuItems(track)"
                      :cover-url="coverSrc(track.cover_url)"
                      :subtitle="track.album ? `${track.artist} · ${track.album}` : track.artist"
                      :trailing-text="formatTime(track.duration)"
                      @play="audio.playTrack(track, searchResults.tracks, idx)"
                      @toggle-star="toggleStar(track)"
                      @add-to-playlist="openAddToPlaylist(track)"
                      @cover-error="markCoverBroken"
                    />
                  </div>
                </section>
                <UEmpty
                  v-else-if="searchTab === 'tracks'"
                  icon="i-material-symbols:music-note-rounded"
                  title="No matching tracks"
                />
              </template>

              <UEmpty
                v-else
                icon="i-material-symbols:search-off-rounded"
                title="No matches found"
              />
            </template>
          </div>

          <!-- Playlists list -->
          <div v-else-if="currentView === 'playlists'" class="space-y-5">
            <div class="flex items-center justify-between gap-3">
              <h1 class="text-2xl font-semibold text-highlighted">Playlists</h1>
              <UButton
                color="primary"
                variant="solid"
                icon="i-material-symbols:add-rounded"
                @click="createPlaylistOpen = true"
              >
                New playlist
              </UButton>
            </div>
            <div v-if="playlists.length" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              <RouterLink
                v-for="pl in playlists"
                :key="pl.id"
                :to="`/player/playlists/${pl.id}`"
                class="rounded-xl border border-default bg-default p-4 hover:bg-elevated/60 transition-colors flex items-center justify-between gap-3"
              >
                <div class="min-w-0">
                  <p class="font-track text-highlighted truncate">{{ pl.name }}</p>
                  <p class="text-xs text-muted tabular-nums">{{ pluralize(pl.track_count, 'playable track') }}</p>
                </div>
                <UIcon name="i-material-symbols:chevron-right-rounded" class="size-5 text-muted shrink-0" aria-hidden="true" />
              </RouterLink>
            </div>
            <UEmpty
              v-else
              icon="i-material-symbols:queue-music-rounded"
              title="No playlists yet"
              description="Create a playlist to organize tracks from your library."
            />
          </div>

          <!-- Playlist detail -->
          <div v-else-if="currentView === 'playlist-detail' && activePlaylist" class="space-y-5">
            <div
              data-testid="playlist-detail-header"
              :data-has-ambient="playlistHeaderCover ? 'true' : 'false'"
              class="relative overflow-hidden rounded-2xl border border-default/60 p-5 sm:p-6"
            >
              <div class="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
                <template v-if="playlistHeaderCover">
                  <img
                    :src="playlistHeaderCover"
                    alt=""
                    class="size-full object-cover scale-125 blur-3xl opacity-25 dark:opacity-30 saturate-150"
                  />
                  <div class="absolute inset-0 bg-gradient-to-b from-default/35 via-default/75 to-default" />
                </template>
                <div v-else class="absolute inset-0 bg-gradient-to-br from-primary/10 via-elevated/40 to-default" />
              </div>

              <div class="relative z-10 flex flex-col sm:flex-row sm:items-end justify-between gap-4">
                <div class="space-y-1.5 min-w-0">
                  <p class="text-xs uppercase tracking-wider text-muted font-medium">Playlist</p>
                  <h1 class="text-2xl sm:text-3xl font-semibold text-highlighted truncate">{{ activePlaylist.name }}</h1>
                  <div class="flex flex-wrap items-center gap-x-1.5 gap-y-1 text-sm text-muted">
                    <span class="tabular-nums">{{ pluralize(activePlaylistTracks.length, 'track') }}</span>
                    <span v-if="playlistTotalDuration" data-testid="playlist-total-duration" class="tabular-nums">
                      · {{ playlistTotalDuration }}
                    </span>
                    <UBadge
                      v-for="genre in playlistGenres"
                      :key="genre"
                      color="neutral"
                      variant="soft"
                      size="sm"
                      class="ml-1"
                      data-testid="playlist-genre-chip"
                    >
                      {{ genre }}
                    </UBadge>
                  </div>
                </div>
                <div class="flex flex-wrap items-center gap-2">
                  <UButton
                    v-if="activePlaylistTracks.length"
                    color="primary"
                    variant="solid"
                    icon="i-material-symbols:play-arrow-rounded"
                    @click="audio.playTrack(activePlaylistTracks[0], activePlaylistTracks, 0, `playlist:${activePlaylist.id}`)"
                  >
                    Play
                  </UButton>
                  <UButton
                    v-if="activePlaylistTracks.length > 1"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:shuffle-rounded"
                    @click="audio.playShuffled(activePlaylistTracks, `playlist:${activePlaylist.id}`)"
                  >
                    Shuffle
                  </UButton>
                  <UButton
                    v-if="activePlaylistTracks.length"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:playlist-play-rounded"
                    data-testid="playlist-play-next-btn"
                    @click="audio.enqueueListNext(activePlaylistTracks); toast.add({ title: `Playing '${activePlaylist.name}' next`, color: 'success' })"
                  >
                    Play next
                  </UButton>
                  <UButton
                    v-if="activePlaylistTracks.length"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:add-to-queue-rounded"
                    data-testid="playlist-add-queue-btn"
                    @click="audio.addListToQueue(activePlaylistTracks); toast.add({ title: `Added '${activePlaylist.name}' to queue`, color: 'success' })"
                  >
                    Add to queue
                  </UButton>
                  <UButton color="neutral" variant="outline" @click="openRenamePlaylist">Rename</UButton>
                  <UButton color="error" variant="outline" @click="deletePlaylistOpen = true">Delete</UButton>
                </div>
              </div>
            </div>

            <div v-if="activePlaylistTracks.length" class="flex items-center gap-2">
              <UInput
                id="playlist-track-filter"
                v-model="playlistTrackFilter"
                name="playlist_track_filter"
                icon="i-material-symbols:search-rounded"
                placeholder="Filter tracks in playlist…"
                class="w-full sm:max-w-xs"
              >
                <template v-if="playlistTrackFilter" #trailing>
                  <UButton
                    color="neutral"
                    variant="ghost"
                    size="xs"
                    icon="i-material-symbols:close-rounded"
                    aria-label="Clear filter"
                    @click="playlistTrackFilter = ''"
                  />
                </template>
              </UInput>
            </div>

            <div
              v-if="filteredPlaylistTracks.length"
              class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default"
            >
              <PlayerTrackRow
                v-for="{ track, origIdx } in filteredPlaylistTracks"
                :key="`${track.track_uuid}-${origIdx}`"
                :track="track"
                :active="isCurrentPlaylistRow(track, origIdx)"
                :is-playing="audio.isPlaying.value"
                :menu-items="trackMenuItems(track)"
                :cover-url="coverSrc(track.cover_url)"
                :subtitle="track.artist"
                :trailing-text="formatTime(track.duration)"
                hide-trailing-on-mobile
                show-reorder
                :can-move-up="!playlistTrackFilter.trim() && origIdx > 0"
                :can-move-down="!playlistTrackFilter.trim() && origIdx < activePlaylistTracks.length - 1"
                row-test-id="playlist-track-row"
                @play="audio.playTrack(track, activePlaylistTracks, origIdx, `playlist:${activePlaylist.id}`)"
                @move-up="movePlaylistItem(origIdx, -1)"
                @move-down="movePlaylistItem(origIdx, 1)"
                @remove="removePlaylistItem(track.position ?? origIdx)"
                @cover-error="markCoverBroken"
              />
            </div>
            <UEmpty
              v-else-if="playlistTrackFilter.trim()"
              icon="i-material-symbols:search-off-rounded"
              title="No matching tracks"
            >
              <template #actions>
                <UButton color="neutral" variant="outline" @click="playlistTrackFilter = ''">Clear filter</UButton>
              </template>
            </UEmpty>
            <UEmpty
              v-else
              icon="i-material-symbols:queue-music-rounded"
              title="This playlist is empty"
              description="Browse your library or search for tracks to add here."
            >
              <template #actions>
                <UButton to="/player/search" color="primary" variant="solid">Search tracks</UButton>
                <UButton to="/player/albums" color="neutral" variant="outline">Browse albums</UButton>
              </template>
            </UEmpty>
          </div>

          <!-- Favorites -->
          <div v-else-if="currentView === 'favorites'" class="space-y-5">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h1 class="text-2xl font-semibold text-highlighted">Favorites</h1>
                <p class="text-sm text-muted tabular-nums">{{ pluralize(favorites.length, 'starred track') }}</p>
              </div>
              <div v-if="favorites.length" class="flex items-center gap-2">
                <UButton
                  color="primary"
                  variant="solid"
                  icon="i-material-symbols:play-arrow-rounded"
                  @click="audio.playTrack(favorites[0], favorites, 0, 'favorites')"
                >
                  Play all
                </UButton>
                <UButton
                  v-if="favorites.length > 1"
                  color="neutral"
                  variant="outline"
                  icon="i-material-symbols:shuffle-rounded"
                  @click="audio.playShuffled(favorites, 'favorites')"
                >
                  Shuffle
                </UButton>
              </div>
            </div>
            <div v-if="favorites.length" class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
              <PlayerTrackRow
                v-for="(track, idx) in favorites"
                :key="track.track_uuid"
                :track="track"
                :active="isCurrentTrack(track.track_uuid)"
                :is-playing="audio.isPlaying.value"
                :menu-items="trackMenuItems(track)"
                :cover-url="coverSrc(track.cover_url)"
                :subtitle="track.album ? `${track.artist} · ${track.album}` : track.artist"
                :trailing-text="formatTime(track.duration)"
                star-aria-label="Remove from favorites"
                @play="audio.playTrack(track, favorites, idx, 'favorites')"
                @toggle-star="toggleStar(track)"
                @add-to-playlist="openAddToPlaylist(track)"
                @cover-error="markCoverBroken"
              />
            </div>
            <UEmpty
              v-else
              icon="i-material-symbols:star-outline-rounded"
              title="No favorite tracks yet"
              description="Tap the star on any track to save it here."
            >
              <template #actions>
                <UButton to="/player/albums" color="primary" variant="solid">Browse albums</UButton>
                <UButton to="/player/search" color="neutral" variant="outline">Search tracks</UButton>
              </template>
            </UEmpty>
          </div>

          <!-- History -->
          <div v-else-if="currentView === 'history'" class="space-y-5">
            <div class="flex flex-wrap items-center gap-4">
              <h1 class="text-2xl font-semibold text-highlighted">History</h1>
              <div class="flex items-center gap-1.5">
                <UButton
                  size="sm"
                  :color="historyTab === 'recent' ? 'primary' : 'neutral'"
                  :variant="historyTab === 'recent' ? 'soft' : 'ghost'"
                  @click="historyTab = 'recent'"
                >
                  Recent
                </UButton>
                <UButton
                  size="sm"
                  :color="historyTab === 'log' ? 'primary' : 'neutral'"
                  :variant="historyTab === 'log' ? 'soft' : 'ghost'"
                  @click="historyTab = 'log'"
                >
                  Play log
                </UButton>
                <UButton
                  size="sm"
                  :color="historyTab === 'top' ? 'primary' : 'neutral'"
                  :variant="historyTab === 'top' ? 'soft' : 'ghost'"
                  @click="historyTab = 'top'"
                >
                  Top tracks
                </UButton>
              </div>
            </div>

            <template v-if="historyTab === 'recent'">
              <div v-if="recentTracks.length" class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, idx) in recentTracks"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.artist"
                  :trailing-text="formatTime(track.duration)"
                  :show-star="false"
                  :show-add-to-playlist="false"
                  @play="audio.playTrack(track, recentTracks, idx)"
                  @cover-error="markCoverBroken"
                />
              </div>
              <UEmpty v-else icon="i-material-symbols:history-rounded" title="No listening history yet" />
            </template>

            <template v-else-if="historyTab === 'log'">
              <div v-if="historyItems.length" class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <template v-for="entry in historyItems" :key="entry.id">
                  <UContextMenu
                    v-if="entry.available && entry.track"
                    :items="trackMenuItems(entry.track) as unknown as ContextMenuItem[][]"
                    :ui="{ content: 'z-50' }"
                  >
                    <div
                      class="group flex items-center justify-between gap-3 px-3.5 py-2.5 transition-colors hover:bg-elevated/60"
                      :class="isCurrentTrack(entry.track.track_uuid) ? 'bg-primary/10' : ''"
                    >
                      <button
                        type="button"
                        class="flex items-center gap-3 flex-1 min-w-0 text-start cursor-pointer"
                        @click="playHistoryEntry(entry)"
                      >
                        <div class="size-10 rounded-md overflow-hidden bg-muted shrink-0 flex items-center justify-center">
                          <img v-if="coverSrc(entry.track.cover_url)" :src="coverSrc(entry.track.cover_url)" :alt="entry.track.title" class="size-full object-cover" @error="markCoverBroken(entry.track.cover_url)" />
                          <UIcon v-else name="i-material-symbols:music-note-rounded" class="size-5 text-muted" aria-hidden="true" />
                        </div>
                        <div class="min-w-0 flex-1">
                          <p class="flex items-center gap-1.5 font-track min-w-0" :class="isCurrentTrack(entry.track.track_uuid) ? 'text-primary' : 'text-highlighted'">
                            <span v-if="isCurrentTrack(entry.track.track_uuid) && audio.isPlaying.value" class="keo-eq shrink-0" role="img" aria-label="Playing"><span /><span /><span /></span>
                            <UIcon v-else-if="isCurrentTrack(entry.track.track_uuid)" name="i-material-symbols:pause-rounded" class="size-4 text-primary shrink-0" aria-label="Paused" />
                            <span class="truncate">{{ entry.track.title }}</span>
                          </p>
                          <p class="text-sm text-muted truncate">
                            {{ entry.track.artist }} · {{ entry.seconds_played }}s<span v-if="entry.completed"> · completed</span>
                          </p>
                        </div>
                      </button>
                      <span class="text-xs text-muted tabular-nums shrink-0">{{ new Date(entry.played_at).toLocaleString() }}</span>
                      <UDropdownMenu :items="trackMenuItems(entry.track)" :content="{ align: 'end' }">
                        <UButton
                          size="sm"
                          color="neutral"
                          variant="ghost"
                          icon="i-material-symbols:more-horiz"
                          class="min-h-9 min-w-9 justify-center opacity-100 md:opacity-0 md:group-hover:opacity-100 md:group-focus-within:opacity-100 focus-visible:opacity-100 transition-opacity"
                          aria-label="Track actions"
                        />
                      </UDropdownMenu>
                    </div>
                  </UContextMenu>
                  <div v-else class="flex items-center justify-between gap-3 px-3.5 py-2.5">
                    <div class="flex items-center gap-3 flex-1 min-w-0">
                      <div class="size-10 rounded-md bg-muted shrink-0 flex items-center justify-center">
                        <UIcon name="i-material-symbols:music-off-rounded" class="size-5 text-muted" aria-hidden="true" />
                      </div>
                      <div class="min-w-0">
                        <p class="text-sm text-muted italic truncate">Unavailable track ({{ entry.track_uuid.slice(0, 8) }})</p>
                        <p class="text-xs text-muted truncate">
                          {{ entry.seconds_played }}s<span v-if="entry.completed"> · completed</span>
                        </p>
                      </div>
                    </div>
                    <span class="text-xs text-muted tabular-nums shrink-0">{{ new Date(entry.played_at).toLocaleString() }}</span>
                  </div>
                </template>
              </div>
              <UEmpty v-else icon="i-material-symbols:history-rounded" title="No play events yet" />
            </template>

            <template v-else>
              <div v-if="topTracks.length" class="divide-y divide-default rounded-xl border border-default overflow-hidden bg-default">
                <PlayerTrackRow
                  v-for="(track, idx) in topTracks"
                  :key="track.track_uuid"
                  :track="track"
                  :active="isCurrentTrack(track.track_uuid)"
                  :is-playing="audio.isPlaying.value"
                  :menu-items="trackMenuItems(track)"
                  leading-mode="rank"
                  :leading-number="idx + 1"
                  :cover-url="coverSrc(track.cover_url)"
                  :subtitle="track.artist"
                  :trailing-text="pluralize(track.play_count ?? 0, 'play')"
                  :show-star="false"
                  :show-add-to-playlist="false"
                  @play="audio.playTrack(track, topTracks, idx)"
                  @cover-error="markCoverBroken"
                />
              </div>
              <UEmpty v-else icon="i-material-symbols:trending-up-rounded" title="No top tracks yet" />
            </template>
          </div>
        </main>
      </div>
    </div>

    <!-- Desktop Bottom Player Bar -->
    <footer
      v-if="audio.currentTrack.value && currentView !== 'now-playing'"
      class="hidden md:grid grid-cols-12 items-center gap-4 h-20 px-4 border-t border-default bg-elevated/80 backdrop-blur-md shrink-0"
      data-testid="player-bottom-bar"
    >
      <div class="col-span-4 flex items-center gap-3 min-w-0">
        <button
          type="button"
          class="size-12 rounded-lg overflow-hidden bg-muted shrink-0 flex items-center justify-center cursor-pointer"
          aria-label="Open Now Playing"
          @click="router.push('/player/now-playing')"
        >
          <img v-if="coverSrc(audio.currentTrack.value.cover_url)" :src="coverSrc(audio.currentTrack.value.cover_url)" :alt="audio.currentTrack.value.title" class="size-full object-cover" @error="markCoverBroken(audio.currentTrack.value.cover_url)" />
          <UIcon v-else name="i-material-symbols:music-note-rounded" class="size-6 text-muted" aria-hidden="true" />
        </button>
        <div class="min-w-0 flex-1">
          <button
            type="button"
            class="font-track text-highlighted truncate block hover:underline cursor-pointer text-start w-full"
            @click="router.push('/player/now-playing')"
          >
            {{ audio.currentTrack.value.title }}
          </button>
          <p class="text-sm text-muted truncate">
            <RouterLink
              v-if="audio.currentTrack.value.artist_id"
              :to="`/player/artists/${audio.currentTrack.value.artist_id}`"
              class="hover:text-highlighted hover:underline"
            >
              {{ audio.currentTrack.value.artist }}
            </RouterLink>
            <span v-else>{{ audio.currentTrack.value.artist }}</span>
          </p>
        </div>
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          :icon="audio.currentTrack.value.starred ? 'i-material-symbols:star-rounded' : 'i-material-symbols:star-outline-rounded'"
          :class="audio.currentTrack.value.starred ? 'min-h-9 min-w-9 justify-center text-primary' : 'min-h-9 min-w-9 justify-center text-muted'"
          aria-label="Toggle favorite"
          @click="toggleStar(audio.currentTrack.value)"
        />
      </div>

      <div class="col-span-4 flex flex-col items-center gap-1">
        <div class="flex items-center gap-2">
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:shuffle-rounded"
            class="min-h-9 min-w-9 justify-center"
            :class="audio.shuffle.value ? 'text-primary' : 'text-muted'"
            aria-label="Toggle shuffle"
            @click="audio.toggleShuffle()"
          />
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:skip-previous-rounded"
            class="min-h-9 min-w-9 justify-center"
            aria-label="Previous"
            @click="audio.prev()"
          />
          <UButton
            color="primary"
            variant="solid"
            :icon="audio.isPlaying.value ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
            class="rounded-full size-9 justify-center"
            :aria-label="audio.isPlaying.value ? 'Pause' : 'Play'"
            @click="audio.togglePlay()"
          />
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:skip-next-rounded"
            class="min-h-9 min-w-9 justify-center"
            aria-label="Next"
            @click="audio.next()"
          />
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            :icon="audio.repeat.value === 'one' ? 'i-material-symbols:repeat-one-rounded' : 'i-material-symbols:repeat-rounded'"
            class="min-h-9 min-w-9 justify-center"
            :class="audio.repeat.value !== 'off' ? 'text-primary' : 'text-muted'"
            :aria-label="`Repeat: ${audio.repeat.value}`"
            @click="audio.cycleRepeat()"
          />
        </div>
        <div class="flex items-center gap-3 w-full max-w-md">
          <span class="text-xs text-muted tabular-nums w-10 text-end shrink-0">{{ formatTime(audio.currentTime.value) }}</span>
          <USlider
            v-model="barScrubber"
            :min="0"
            :max="effectiveDuration"
            :step="0.5"
            size="xs"
            :ui="{ thumb: 'size-3 ring-2' }"
            color="primary"
            aria-label="Seek track (Player bar)"
            class="flex-1"
          />
          <span class="text-xs text-muted tabular-nums w-10 shrink-0">{{ formatTime(effectiveDuration) }}</span>
        </div>
      </div>

      <div class="col-span-4 flex items-center justify-end gap-1.5">
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:queue-music-rounded"
          aria-label="Open queue"
          data-testid="bottom-bar-queue-btn"
          class="min-h-9 min-w-9 justify-center tabular-nums"
          @click="queueSlideoverOpen = true"
        >
          <span class="text-xs">{{ audio.queue.value.length }}</span>
        </UButton>
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:lyrics-outline-rounded"
          class="min-h-9 min-w-9 justify-center"
          aria-label="Open Now Playing and lyrics"
          to="/player/now-playing"
        />
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:fullscreen-rounded"
          class="min-h-9 min-w-9 justify-center"
          aria-label="Fullscreen player"
          @click="audio.fullscreenOpen.value = true"
        />
        <UPopover :content="{ align: 'end', side: 'top' }">
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:bedtime-outline-rounded"
            data-testid="sleep-speed-btn"
            aria-label="Sleep timer and playback speed"
            class="min-h-9 min-w-9 justify-center tabular-nums"
            :class="audio.sleepTimerMode.value !== 'off' || audio.playbackRate.value !== 1 ? 'text-primary' : 'text-muted'"
          >
            <span v-if="sleepButtonLabel" class="text-xs font-medium">{{ sleepButtonLabel }}</span>
          </UButton>
          <template #content>
            <div class="p-3.5 w-64 space-y-3.5" data-testid="sleep-speed-popover">
              <div class="space-y-1.5">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-medium uppercase tracking-wider text-muted">Playback speed</span>
                  <span class="tabular-nums text-highlighted font-medium">{{ audio.playbackRate.value }}×</span>
                </div>
                <div class="grid grid-cols-5 gap-1">
                  <UButton
                    v-for="rate in speedOptions"
                    :key="rate"
                    size="xs"
                    :color="audio.playbackRate.value === rate ? 'primary' : 'neutral'"
                    :variant="audio.playbackRate.value === rate ? 'solid' : 'outline'"
                    :data-testid="`speed-opt-${rate}`"
                    class="justify-center tabular-nums px-1"
                    @click="audio.setPlaybackRate(rate)"
                  >
                    {{ rate }}×
                  </UButton>
                </div>
              </div>

              <div class="border-t border-default pt-3 space-y-2">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-medium uppercase tracking-wider text-muted">Sleep timer</span>
                  <span
                    class="tabular-nums font-medium"
                    :class="audio.sleepTimerMode.value !== 'off' ? 'text-primary' : 'text-muted'"
                    data-testid="sleep-status"
                  >
                    {{
                      audio.sleepTimerMode.value === 'end-of-track'
                        ? 'End of track'
                        : audio.sleepTimerMode.value === 'countdown'
                          ? formatTime(audio.sleepTimerRemainingSec.value)
                          : 'Off'
                    }}
                  </span>
                </div>
                <UButton
                  size="xs"
                  block
                  :color="audio.sleepTimerMode.value === 'end-of-track' ? 'primary' : 'neutral'"
                  :variant="audio.sleepTimerMode.value === 'end-of-track' ? 'solid' : 'outline'"
                  data-testid="sleep-end-of-track"
                  @click="audio.setSleepTimerEndOfTrack()"
                >
                  End of track
                </UButton>
                <div class="grid grid-cols-4 gap-1">
                  <UButton
                    v-for="mins in sleepMinuteOptions"
                    :key="mins"
                    size="xs"
                    color="neutral"
                    variant="outline"
                    :data-testid="`sleep-min-${mins}`"
                    class="justify-center tabular-nums"
                    @click="audio.setSleepTimerMinutes(mins)"
                  >
                    {{ mins }}m
                  </UButton>
                </div>
                <UButton
                  v-if="audio.sleepTimerMode.value !== 'off'"
                  size="xs"
                  block
                  color="neutral"
                  variant="ghost"
                  data-testid="sleep-cancel-btn"
                  @click="audio.clearSleepTimer()"
                >
                  Cancel timer
                </UButton>
              </div>
            </div>
          </template>
        </UPopover>

        <div class="flex items-center gap-1.5" data-testid="bottom-bar-volume" @wheel.prevent="onVolumeWheel">
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            class="min-h-9 min-w-9 justify-center"
            :icon="audio.muted.value || audio.volume.value === 0 ? 'i-material-symbols:volume-off-rounded' : 'i-material-symbols:volume-up-rounded'"
            aria-label="Toggle mute"
            @click="audio.toggleMute()"
          />
          <USlider
            v-model="barVolume"
            :min="0"
            :max="100"
            :step="1"
            size="xs"
            :ui="{ thumb: 'size-3 ring-2' }"
            color="neutral"
            aria-label="Volume (Player bar)"
            class="w-24"
          />
        </div>
      </div>
    </footer>

    <!-- Mobile Mini-Player + Bottom Navigation -->
    <div class="md:hidden fixed bottom-0 inset-x-0 z-30 bg-default/95 backdrop-blur-md border-t border-default">
      <div
        v-if="audio.currentTrack.value && currentView !== 'now-playing'"
        class="relative flex items-center gap-2.5 px-3 py-2 border-b border-default/60"
        data-testid="player-mini-bar"
      >
        <div
          class="pointer-events-none absolute top-0 inset-x-0 h-0.5 bg-muted/60 overflow-hidden"
          aria-hidden="true"
        >
          <div
            data-testid="mini-bar-progress"
            class="h-full bg-primary transition-[width] duration-150 ease-linear"
            :style="{ width: `${miniBarProgressPct}%` }"
          />
        </div>
        <button
          type="button"
          class="flex items-center gap-2.5 flex-1 min-w-0 text-start cursor-pointer"
          @click="router.push('/player/now-playing')"
        >
          <div class="size-10 rounded-md overflow-hidden bg-muted shrink-0 flex items-center justify-center">
            <img v-if="coverSrc(audio.currentTrack.value.cover_url)" :src="coverSrc(audio.currentTrack.value.cover_url)" :alt="audio.currentTrack.value.title" class="size-full object-cover" @error="markCoverBroken(audio.currentTrack.value.cover_url)" />
            <UIcon v-else name="i-material-symbols:music-note-rounded" class="size-5 text-muted" aria-hidden="true" />
          </div>
          <div class="min-w-0">
            <p class="font-track text-highlighted truncate">{{ audio.currentTrack.value.title }}</p>
            <p class="text-sm text-muted truncate">{{ audio.currentTrack.value.artist }}</p>
          </div>
        </button>
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          :icon="audio.currentTrack.value.starred ? 'i-material-symbols:star-rounded' : 'i-material-symbols:star-outline-rounded'"
          :class="audio.currentTrack.value.starred ? 'min-h-9 min-w-9 justify-center text-primary' : 'min-h-9 min-w-9 justify-center text-muted'"
          aria-label="Toggle favorite"
          @click="toggleStar(audio.currentTrack.value)"
        />
        <UButton
          size="sm"
          color="primary"
          variant="solid"
          :icon="audio.isPlaying.value ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
          class="rounded-full size-9 justify-center"
          :aria-label="audio.isPlaying.value ? 'Pause' : 'Play'"
          @click="audio.togglePlay()"
        />
      </div>

      <nav class="grid grid-cols-6 h-14 px-1" aria-label="Mobile player navigation">
        <RouterLink
          v-for="item in mobileNavItems"
          :key="item.to"
          :to="item.to"
          class="flex flex-col items-center justify-center gap-0.5 text-xs leading-tight font-medium"
          :class="isNavActive(item.view) ? 'text-primary' : 'text-muted'"
        >
          <UIcon :name="item.icon" class="size-5" aria-hidden="true" />
          <span class="truncate max-w-full">{{ item.label }}</span>
        </RouterLink>
      </nav>
    </div>

    <!-- Desktop Queue Slideover -->
    <USlideover
      v-model:open="queueSlideoverOpen"
      title="Queue"
      :ui="{ overlay: 'z-50', content: 'z-50 bg-default max-w-md flex flex-col', body: 'flex-1 min-h-0 flex flex-col overflow-hidden p-3 sm:p-4' }"
    >
      <template #body>
        <PlayerQueueList tone="surface" @playlist-saved="loadPlaylists" />
      </template>
    </USlideover>

    <!-- Global Quick Search Modal (Ctrl+K / Cmd+K) -->
    <PlayerSearchModal v-model:open="searchModalOpen" />

    <!-- Fullscreen Now Playing Overlay -->
    <Teleport to="body">
      <PlayerNowPlaying
        v-if="audio.fullscreenOpen.value"
        fullscreen
        @close="audio.fullscreenOpen.value = false"
        @toggle-fullscreen="audio.fullscreenOpen.value = false"
        @toggle-star="toggleStar"
        @add-to-playlist="openAddToPlaylist"
      />
    </Teleport>

    <!-- Keyboard Shortcuts Modal -->
    <UModal v-model:open="shortcutsOpen" title="Keyboard shortcuts">
      <template #body>
        <div class="divide-y divide-default" data-testid="shortcuts-modal">
          <div
            v-for="item in keyboardShortcuts"
            :key="item.label"
            class="flex items-center justify-between gap-4 py-2.5 text-sm"
          >
            <span class="text-default">{{ item.label }}</span>
            <span class="flex items-center gap-1 shrink-0">
              <template v-for="(k, kIdx) in item.keys" :key="k">
                <span v-if="kIdx > 0" class="text-xs text-muted">/</span>
                <UKbd size="sm">{{ k }}</UKbd>
              </template>
            </span>
          </div>
        </div>
      </template>
    </UModal>

    <!-- Create Playlist Modal -->
    <UModal v-model:open="createPlaylistOpen" title="New playlist">
      <template #body>
        <form class="space-y-4" @submit.prevent="createPlaylist">
          <UFormField label="Playlist name" name="new-playlist-name">
            <UInput
              id="new-playlist-name"
              v-model="newPlaylistName"
              name="new-playlist-name"
              placeholder="Late night drive"
              autofocus
              class="w-full"
            />
          </UFormField>
          <div class="flex justify-end gap-2">
            <UButton color="neutral" variant="ghost" @click="createPlaylistOpen = false">Cancel</UButton>
            <UButton type="submit" color="primary" variant="solid" :disabled="!newPlaylistName.trim()">Create</UButton>
          </div>
        </form>
      </template>
    </UModal>

    <!-- Rename Playlist Modal -->
    <UModal v-model:open="renamePlaylistOpen" title="Rename playlist">
      <template #body>
        <form class="space-y-4" @submit.prevent="submitRenamePlaylist">
          <UFormField label="Playlist name" name="rename-playlist-name">
            <UInput
              id="rename-playlist-name"
              v-model="renamePlaylistName"
              name="rename-playlist-name"
              autofocus
              class="w-full"
            />
          </UFormField>
          <div class="flex justify-end gap-2">
            <UButton color="neutral" variant="ghost" @click="renamePlaylistOpen = false">Cancel</UButton>
            <UButton type="submit" color="primary" variant="solid" :disabled="!renamePlaylistName.trim()">Save</UButton>
          </div>
        </form>
      </template>
    </UModal>

    <!-- Delete Playlist Confirmation -->
    <UModal v-model:open="deletePlaylistOpen" title="Delete playlist">
      <template #body>
        <div class="space-y-4">
          <p class="text-sm text-muted">
            Delete "{{ activePlaylist?.name }}"? Your library files will not be affected.
          </p>
          <div class="flex justify-end gap-2">
            <UButton color="neutral" variant="ghost" @click="deletePlaylistOpen = false">Cancel</UButton>
            <UButton color="error" variant="solid" @click="confirmDeletePlaylist">Delete</UButton>
          </div>
        </div>
      </template>
    </UModal>

    <!-- Add to Playlist Modal -->
    <UModal v-model:open="addToPlaylistOpen" title="Add to playlist">
      <template #body>
        <div class="space-y-4">
          <p v-if="trackForPlaylist" class="text-sm text-muted truncate">
            {{ trackForPlaylist.title }} — {{ trackForPlaylist.artist }}
          </p>

          <div v-if="playlists.length" class="divide-y divide-default rounded-lg border border-default overflow-hidden">
            <button
              v-for="pl in playlists"
              :key="pl.id"
              type="button"
              class="w-full flex items-center justify-between px-3 py-2.5 text-sm hover:bg-muted/50 cursor-pointer"
              @click="addTrackToPlaylist(pl.id)"
            >
              <span class="font-medium text-highlighted truncate">{{ pl.name }}</span>
              <span class="text-xs text-muted">{{ pluralize(pl.track_count, 'track') }}</span>
            </button>
          </div>
          <p v-else class="text-sm text-muted rounded-lg border border-dashed border-default px-3 py-3 text-center">
            No playlists yet. Create one below to add this track.
          </p>

          <form class="space-y-1.5" @submit.prevent="createAndAddToPlaylist">
            <div class="flex items-center gap-2">
              <UInput
                id="quick-playlist-name"
                v-model="quickNewPlaylistName"
                name="quick-playlist-name"
                placeholder="Or create new playlist…"
                class="flex-1"
              />
              <UButton
                type="submit"
                color="primary"
                variant="solid"
                :disabled="!quickNewPlaylistName.trim()"
              >
                Create &amp; add
              </UButton>
            </div>
            <p v-if="!quickNewPlaylistName.trim()" class="text-xs text-muted">
              Enter a playlist name to create and add this track.
            </p>
          </form>
        </div>
      </template>
    </UModal>
  </div>
</template>
