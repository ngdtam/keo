<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { DropdownMenuItem, TableColumn, TableRow, TabsItem } from '@nuxt/ui'
import { apiDelete, apiGet, apiPostJson } from '../api'
import SourceBadge from '../components/SourceBadge.vue'
import StatusDot from '../components/StatusDot.vue'
import AlbumDetailSlideover, { type AlbumSlideoverTrack } from '../components/AlbumDetailSlideover.vue'

interface LibraryRow {
  href: string
  color: 'green' | 'red' | 'yellow' | 'blue'
  label: string
  artist: string
  title: string
  album: string
  album_artist?: string
  deezer_album_id: string
  cover_url: string
  album_type: string
  track_number?: number | null
  disc_number?: number | null
  year?: string
  genre?: string
  path: string
  size: number | null
  size_human: string
  can_delete: boolean
  ident: string
  cover: string
  kind: 'spotify' | 'video' | 'song'
  spotify_id: string
  video_id: string
  quality: string
  details: [string, string][]
}

interface LibraryAlbum {
  key: string
  album: string
  artist: string
  deezer_album_id: string
  album_type: string
  year?: string
  genre?: string
  cover: string
  cover_url: string
  track_count: number
  owned_count: number
  active_count: number
  missing_count: number
  tracks: LibraryRow[]
}

interface LibraryArtist {
  key: string
  artist: string
  cover: string
  cover_cached?: boolean
  album_count: number
  track_count: number
  owned_count: number
  active_count: number
  missing_count: number
  size: number
  size_human: string
}

interface LibraryResponse {
  rows: LibraryRow[]
  non_album_rows: LibraryRow[]
  albums: LibraryAlbum[]
  artists: LibraryArtist[]
  filter: string
  q: string
  sort: string
  order: 'asc' | 'desc'
  artist: string
  artist_cover?: string
  artist_cover_cached?: boolean
  view: string
  stats: string
  scoped_size: number
  scoped_size_human: string
  scoped_owned_count: number
  total_count: number
  missing_count: number
  upgradable_count: number
  unmatched_count: number
  in_album_count: number
  no_album_count: number
  albums_count: number
  non_album_count: number
  artists_count: number
}

interface ArtistTrack {
  video_id: string
  title: string
  artists: string
  album: string
  in_album: boolean
  owned: boolean
  active: boolean
}

interface ReleaseGroupItem {
  rg_id: string
  title: string
  artist: string
  primary_type: string
  first_release_date: string
  cover_url: string
  in_library?: boolean
}

interface ReleaseGroupTrack {
  recording_id: string
  title: string
  artist: string
  album: string
  rg_id: string
  album_type: string
  track_number: number
  disc_number?: number
  track_count: number
  cover_url: string
  owned: boolean
  active: boolean
}

interface ArtistCheckResponse {
  found: boolean
  source: 'deezer' | 'musicbrainz' | 'ytm'
  artist: string
  mbid?: string | null
  channel_id: string | null
  total: number
  owned_count?: number
  missing_count?: number
  release_groups: ReleaseGroupItem[]
  tracks: ArtistTrack[]
}

const COVER_SIZE_KEY = 'keo_cover_size'
const VIEW_MODE_KEY = 'keo_library_view'
const HIDDEN_COLS_KEY = 'keo_library_hidden_cols'
const DEFAULT_COVER_SIZE = 160

function readStoredHiddenCols(): string[] {
  try {
    const raw = localStorage.getItem(HIDDEN_COLS_KEY)
    const parsed = raw ? JSON.parse(raw) : null
    return Array.isArray(parsed) ? parsed.filter((x): x is string => typeof x === 'string') : []
  } catch {
    return []
  }
}

function formatAlbumType(raw?: string): string {
  const val = (raw || 'album').trim()
  const lower = val.toLowerCase()
  if (lower === 'ep') return 'EP'
  if (lower === 'lp') return 'LP'
  if (lower === 'ost') return 'OST'
  return val.charAt(0).toUpperCase() + val.slice(1).toLowerCase()
}

function readStoredCoverSize(): number {
  const raw = localStorage.getItem(COVER_SIZE_KEY)
  const parsed = raw ? Number(raw) : NaN
  if (Number.isFinite(parsed) && parsed >= 96 && parsed <= 320) {
    return parsed
  }
  return DEFAULT_COVER_SIZE
}

const route = useRoute()
const router = useRouter()
const toast = useToast()

const data = ref<LibraryResponse | null>(null)
const error = ref('')
const loading = ref(false)
const busy = ref('')
const downloadingKey = ref('')
const selected = ref<string[]>([])
const selectedAlbums = ref<string[]>([])
const brokenCovers = reactive<Record<string, boolean>>({})
const confirmBulkDeleteOpen = ref(false)
const confirmBulkAlbumDeleteOpen = ref(false)
type PendingLibraryAction =
  | { type: 'organize' }
  | { type: 'track-delete'; row: LibraryRow; scope: 'file' | 'library' }
const pendingAction = ref<PendingLibraryAction | null>(null)
const confirmPendingActionOpen = computed({
  get: () => pendingAction.value !== null,
  set: (open: boolean) => {
    if (!open) pendingAction.value = null
  },
})
const activityToastActions = [{ label: 'View activity', to: '/activity', variant: 'outline' as const, color: 'neutral' as const }]
const playingTrackKey = ref('')
const deletingTrackKey = ref('')

function defaultSortOrder(s: string): 'asc' | 'desc' {
  return s === 'size' ? 'desc' : 'asc'
}

const artistFilter = ref(typeof route.query.artist === 'string' ? route.query.artist : '')
const libraryView = ref<'albums' | 'non-albums' | 'artists'>(
  route.query.view === 'non-albums'
    ? 'non-albums'
    : route.query.view === 'artists' && !artistFilter.value.trim()
      ? 'artists'
      : 'albums',
)
const filter = ref(typeof route.query.filter === 'string' ? route.query.filter : 'all')
const search = ref(typeof route.query.q === 'string' ? route.query.q : '')
const sort = ref(typeof route.query.sort === 'string' ? route.query.sort : 'artist')
const order = ref<'asc' | 'desc'>(
  route.query.order === 'asc' || route.query.order === 'desc'
    ? route.query.order
    : defaultSortOrder(sort.value),
)
const coverSize = ref(readStoredCoverSize())
const viewMode = ref<'grid' | 'list'>(localStorage.getItem(VIEW_MODE_KEY) === 'list' ? 'list' : 'grid')
const checkingAlbumKey = ref('')

const selectedAlbumKey = ref('')
const downloadingAlbumMissing = ref(false)
const downloadingAlbumKey = ref('')
const downloadingAlbumTrackKey = ref('')
const syncingAlbum = ref(false)

const artistCheckOpen = ref(false)
const artistCheckLoading = ref(false)
const artistCheckError = ref('')
const artistCheckQuery = ref('')
const artistCheckData = ref<ArtistCheckResponse | null>(null)
const artistCheckFilter = ref<'all' | 'missing' | 'owned'>('all')
const queueingVideoId = ref('')
const expandedRgIds = reactive<Record<string, boolean>>({})
const rgTracks = reactive<Record<string, ReleaseGroupTrack[]>>({})
const rgLoading = reactive<Record<string, boolean>>({})
const rgErrors = reactive<Record<string, string>>({})
const addingRg = reactive<Record<string, boolean>>({})
const addedRg = reactive<Record<string, boolean>>({})
const addingRgTrack = ref('')
const addedRgTracks = reactive<Record<string, boolean>>({})
const queueingRgTrack = ref('')

const sortItems = [
  { label: 'Artist', value: 'artist' },
  { label: 'Title', value: 'title' },
  { label: 'Size', value: 'size' },
  { label: 'Completion', value: 'completion' },
]

const libraryViewTabs = computed<TabsItem[]>(() => {
  const tabs: TabsItem[] = [
    { label: `Albums (${data.value?.albums_count ?? 0})`, value: 'albums', icon: 'i-material-symbols:album-outline' },
    { label: `Non-albums (${data.value?.non_album_count ?? 0})`, value: 'non-albums', icon: 'i-material-symbols:music-note-rounded' },
  ]
  if (!artistFilter.value.trim()) {
    tabs.push({ label: `Artists (${data.value?.artists_count ?? 0})`, value: 'artists', icon: 'i-material-symbols:person-outline-rounded' })
  }
  return tabs
})

const filterButtons = computed(() => [
  { id: 'all', label: `All (${data.value?.total_count ?? 0})` },
  { id: 'missing', label: `Missing (${data.value?.missing_count ?? 0})` },
  { id: 'upgradable', label: `Upgradable (${data.value?.upgradable_count ?? 0})` },
  { id: 'unmatched', label: `Unmatched (${data.value?.unmatched_count ?? 0})` },
])

const libraryMenuItems = computed<DropdownMenuItem[][]>(() => [
  [
    {
      label: 'Preview rename',
      icon: 'i-material-symbols:edit-note-rounded',
      to: '/library/organize/preview',
    },
    {
      label: busy.value === 'organize' ? 'Organizing…' : 'Organize library',
      icon: 'i-material-symbols:drive-file-move-outline-rounded',
      disabled: busy.value !== '',
      onSelect: () => {
        pendingAction.value = { type: 'organize' }
      },
    },
  ],
  [
    {
      label: 'Duplicates',
      icon: 'i-material-symbols:content-copy-rounded',
      to: '/library/duplicates',
    },
    {
      label: 'Trash',
      icon: 'i-material-symbols:delete-outline-rounded',
      to: '/library/trash',
    },
  ],
])

const albumColumns: TableColumn<LibraryAlbum>[] = [
  { id: 'select', header: '', meta: { class: { th: 'w-11', td: 'w-11' } } },
  { id: 'album', header: 'Album', meta: { class: { td: 'overflow-hidden' } } },
  { accessorKey: 'album_type', header: 'Type', meta: { class: { th: 'hidden md:table-cell w-28', td: 'hidden md:table-cell w-28' } } },
  { accessorKey: 'year', header: 'Year', meta: { class: { th: 'hidden lg:table-cell w-20', td: 'hidden lg:table-cell w-20' } } },
  { id: 'progress', header: 'Owned', meta: { class: { th: 'w-24 md:w-44', td: 'w-24 md:w-44' } } },
  { id: 'actions', header: '', meta: { class: { th: 'w-20 md:w-40', td: 'w-20 md:w-40' } } },
]

const artistColumns: TableColumn<LibraryArtist>[] = [
  { id: 'artist', header: 'Artist', meta: { class: { td: 'overflow-hidden' } } },
  { id: 'albums', header: 'Releases', meta: { class: { th: 'hidden md:table-cell w-48', td: 'hidden md:table-cell w-48' } } },
  { id: 'progress', header: 'Owned', meta: { class: { th: 'w-28 md:w-44', td: 'w-28 md:w-44' } } },
  { accessorKey: 'size_human', header: 'Size', meta: { class: { th: 'hidden lg:table-cell w-28', td: 'hidden lg:table-cell w-28' } } },
  { id: 'actions', header: '', meta: { class: { th: 'w-24 md:w-36', td: 'w-24 md:w-36' } } },
]

const nonAlbumColumns: TableColumn<LibraryRow>[] = [
  { id: 'select', header: '', meta: { class: { th: 'w-11', td: 'w-11' } } },
  { id: 'song', header: 'Song', meta: { class: { td: 'overflow-hidden' } } },
  { id: 'album', header: 'Album', meta: { class: { th: 'hidden md:table-cell w-48', td: 'hidden md:table-cell w-48' } } },
  { accessorKey: 'quality', header: 'Quality', meta: { class: { th: 'hidden lg:table-cell w-32', td: 'hidden lg:table-cell w-32' } } },
  { accessorKey: 'size_human', header: 'Size', meta: { class: { th: 'hidden lg:table-cell w-24', td: 'hidden lg:table-cell w-24' } } },
  { id: 'source', header: 'Source', meta: { class: { th: 'hidden sm:table-cell w-24', td: 'hidden sm:table-cell w-24' } } },
  { id: 'status', header: 'Status', meta: { class: { th: 'hidden sm:table-cell w-32', td: 'hidden sm:table-cell w-32' } } },
  { id: 'actions', header: '', meta: { class: { th: 'w-24 md:w-40', td: 'w-24 md:w-40' } } },
]

const hiddenCols = ref<string[]>(readStoredHiddenCols())

watch(
  hiddenCols,
  (val) => {
    try {
      localStorage.setItem(HIDDEN_COLS_KEY, JSON.stringify(val))
    } catch {
      // ignore storage quota errors
    }
  },
  { deep: true },
)

const albumOptionalCols = [
  { key: 'album_type', label: 'Type' },
  { key: 'year', label: 'Year' },
  { key: 'progress', label: 'Owned' },
]

const nonAlbumOptionalCols = [
  { key: 'album', label: 'Album' },
  { key: 'quality', label: 'Quality' },
  { key: 'size_human', label: 'Size' },
  { key: 'source', label: 'Source' },
  { key: 'status', label: 'Status' },
]

function isColVisible(key: string): boolean {
  return !hiddenCols.value.includes(key)
}

function toggleCol(key: string, visible: boolean | 'indeterminate') {
  const show = visible === true
  if (show) {
    hiddenCols.value = hiddenCols.value.filter((k) => k !== key)
  } else if (!hiddenCols.value.includes(key)) {
    hiddenCols.value = [...hiddenCols.value, key]
  }
}

const visibleAlbumColumns = computed(() =>
  albumColumns.filter((col) => {
    const key = (col as { id?: string; accessorKey?: string }).id ?? (col as { accessorKey?: string }).accessorKey ?? ''
    if (!albumOptionalCols.some((c) => c.key === key)) return true
    return isColVisible(key)
  }),
)

const visibleNonAlbumColumns = computed(() =>
  nonAlbumColumns.filter((col) => {
    const key = (col as { id?: string; accessorKey?: string }).id ?? (col as { accessorKey?: string }).accessorKey ?? ''
    if (!nonAlbumOptionalCols.some((c) => c.key === key)) return true
    return isColVisible(key)
  }),
)

const listContainerRef = ref<HTMLElement | null>(null)
const scrollY = ref(0)
const viewportH = ref(900)
const containerWidth = ref(1200)
const containerTop = ref(0)

let scrollTarget: HTMLElement | Window = window

function findScrollParent(el: HTMLElement | null): HTMLElement | Window {
  let cur = el?.parentElement ?? null
  while (cur) {
    const oy = window.getComputedStyle(cur).overflowY
    if (oy === 'auto' || oy === 'scroll') return cur
    cur = cur.parentElement
  }
  return window
}

function measureVirtualViewport() {
  const el = listContainerRef.value
  const nextTarget = findScrollParent(el)
  if (nextTarget !== scrollTarget) {
    scrollTarget.removeEventListener('scroll', scheduleMeasure)
    scrollTarget = nextTarget
    scrollTarget.addEventListener('scroll', scheduleMeasure, { passive: true })
  }
  scrollY.value = scrollTarget instanceof Window ? window.scrollY : scrollTarget.scrollTop
  viewportH.value = scrollTarget instanceof Window ? (window.innerHeight || 900) : scrollTarget.clientHeight
  if (el) {
    const rect = el.getBoundingClientRect()
    const targetTop = scrollTarget instanceof Window ? 0 : scrollTarget.getBoundingClientRect().top
    containerWidth.value = rect.width || 1200
    containerTop.value = rect.top - targetTop
  }
}

let rafId = 0
function scheduleMeasure() {
  if (rafId) return
  rafId = window.requestAnimationFrame(() => {
    rafId = 0
    measureVirtualViewport()
  })
}

function virtualWindow(total: number, cols: number, rowHeight: number) {
  if (total <= 120) {
    return { start: 0, end: total, padTop: 0, padBottom: 0 }
  }
  const safeCols = Math.max(1, cols)
  const totalRows = Math.ceil(total / safeCols)
  const scrolledInto = Math.max(0, -containerTop.value)
  const overscan = 3
  const startRow = Math.max(0, Math.floor(scrolledInto / rowHeight) - overscan)
  const visibleCount = Math.ceil(viewportH.value / rowHeight) + overscan * 2
  const endRow = Math.min(totalRows, startRow + visibleCount)
  return {
    start: startRow * safeCols,
    end: Math.min(total, endRow * safeCols),
    padTop: startRow * rowHeight,
    padBottom: Math.max(0, (totalRows - endRow) * rowHeight),
  }
}

const gridCols = computed(() => Math.max(1, Math.floor((containerWidth.value + 16) / (coverSize.value + 16))))

const allVisibleAlbums = computed(() => data.value?.albums ?? [])
const allVisibleArtists = computed(() => data.value?.artists ?? [])
const allVisibleRows = computed(() =>
  libraryView.value === 'non-albums'
    ? (data.value?.rows?.length ? data.value.rows : data.value?.non_album_rows) ?? []
    : (data.value?.non_album_rows?.length ? data.value.non_album_rows : data.value?.rows) ?? [],
)
const albumWindow = computed(() =>
  viewMode.value === 'grid'
    ? virtualWindow(allVisibleAlbums.value.length, gridCols.value, coverSize.value + 76)
    : virtualWindow(allVisibleAlbums.value.length, 1, 57),
)
const artistWindow = computed(() =>
  viewMode.value === 'grid'
    ? virtualWindow(allVisibleArtists.value.length, gridCols.value, coverSize.value + 76)
    : virtualWindow(allVisibleArtists.value.length, 1, 57),
)
const rowWindow = computed(() =>
  viewMode.value === 'grid'
    ? virtualWindow(allVisibleRows.value.length, gridCols.value, coverSize.value + 76)
    : virtualWindow(allVisibleRows.value.length, 1, 57),
)
const visibleAlbums = computed(() =>
  allVisibleAlbums.value.slice(albumWindow.value.start, albumWindow.value.end),
)
const visibleArtists = computed(() =>
  allVisibleArtists.value.slice(artistWindow.value.start, artistWindow.value.end),
)
const visibleRows = computed(() =>
  allVisibleRows.value.slice(rowWindow.value.start, rowWindow.value.end),
)

const artistAlbumGroups = computed(() => {
  if (!artistFilter.value.trim() || libraryView.value !== 'albums') return []
  const byType = new Map<string, LibraryAlbum[]>()
  for (const album of allVisibleAlbums.value) {
    const t = (album.album_type || 'album').toLowerCase()
    const bucket = byType.get(t) ?? []
    bucket.push(album)
    byType.set(t, bucket)
  }
  const typeOrder = ['album', 'ep', 'single']
  const labelMap: Record<string, string> = { album: 'Albums', ep: 'EPs', single: 'Singles' }
  return Array.from(byType.entries())
    .sort(([a], [b]) => {
      const ia = typeOrder.indexOf(a)
      const ib = typeOrder.indexOf(b)
      return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib) || a.localeCompare(b)
    })
    .map(([type, albums]) => ({
      type,
      label: labelMap[type] ?? `${type.charAt(0).toUpperCase()}${type.slice(1)}s`,
      albums,
    }))
})

const albumSections = computed(() =>
  artistAlbumGroups.value.length > 1
    ? artistAlbumGroups.value
    : [{ type: 'all', label: '', albums: visibleAlbums.value }],
)

function onArtistRowSelect(e: Event, row: TableRow<LibraryArtist>) {
  if ((e.target as HTMLElement | null)?.closest('button, a')) return
  openArtistFromList(row.original)
}

const artistSummaryPct = computed(() => {
  const total = data.value?.total_count ?? 0
  const owned = data.value?.scoped_owned_count ?? 0
  return total > 0 ? Math.round((owned / total) * 100) : 0
})

const artistStageCover = computed(() => {
  const explicit = data.value?.artist_cover
  if (explicit && !brokenCovers[explicit]) return explicit
  const albumWithCover = allVisibleAlbums.value.find((a) => albumCoverSrc(a))
  if (albumWithCover) return albumCoverSrc(albumWithCover)
  const rowWithCover = allVisibleRows.value.find((r) => r.cover)
  if (rowWithCover) return rowWithCover.cover
  const artistWithCover = allVisibleArtists.value.find((a) => a.cover)
  return artistWithCover?.cover ?? ''
})

const requestedArtistCoverKeys = new Set<string>()
let artistCoversTimer: number | undefined
let artistCoversUnmounted = false

async function fetchMissingArtistCovers() {
  if (artistCoversUnmounted || !data.value || libraryView.value !== 'artists') return
  const batch = visibleArtists.value
    .filter((a) => !a.cover_cached && !requestedArtistCoverKeys.has(a.key))
    .slice(0, 20)
  if (batch.length === 0) return
  for (const a of batch) requestedArtistCoverKeys.add(a.key)
  try {
    const res = await apiPostJson<{ covers: Record<string, string> }>(
      '/api/library/artist-covers',
      { artists: batch.map((a) => ({ key: a.key, artist: a.artist })) },
    )
    if (artistCoversUnmounted || !data.value) return
    const batchKeys = new Set(batch.map((a) => a.key))
    data.value = {
      ...data.value,
      artists: data.value.artists.map((a) => {
        if (!batchKeys.has(a.key)) return a
        const nextCover = res.covers[a.key]
        return {
          ...a,
          cover_cached: true,
          cover: nextCover || a.cover,
        }
      }),
    }
  } catch {
    // Keep album cover fallback on network/API failure
  }
}

async function fetchStageArtistCover() {
  const name = artistFilter.value.trim()
  if (artistCoversUnmounted || !name || !data.value || data.value.artist_cover_cached) return
  const key = `stage:${name.toLowerCase()}`
  if (requestedArtistCoverKeys.has(key)) return
  requestedArtistCoverKeys.add(key)
  try {
    const res = await apiPostJson<{ covers: Record<string, string> }>(
      '/api/library/artist-covers',
      { artists: [{ artist: name }] },
    )
    if (artistCoversUnmounted || !data.value) return
    const firstCover = Object.values(res.covers)[0] || ''
    data.value = {
      ...data.value,
      artist_cover: firstCover || data.value.artist_cover || '',
      artist_cover_cached: true,
    }
  } catch {
    // Keep album cover fallback
  }
}

function scheduleArtistCoversFetch() {
  if (artistCoversTimer !== undefined) window.clearTimeout(artistCoversTimer)
  artistCoversTimer = window.setTimeout(() => {
    artistCoversTimer = undefined
    void fetchMissingArtistCovers()
  }, 150)
}

watch([visibleArtists, libraryView], () => {
  if (libraryView.value === 'artists') {
    scheduleArtistCoversFetch()
  }
})

watch([data, artistFilter], () => {
  if (artistFilter.value.trim() && data.value && !data.value.artist_cover_cached) {
    void fetchStageArtistCover()
  }
})

onMounted(() => {
  measureVirtualViewport()
  scrollTarget.addEventListener('scroll', scheduleMeasure, { passive: true })
  window.addEventListener('resize', scheduleMeasure, { passive: true })
})

onBeforeUnmount(() => {
  artistCoversUnmounted = true
  if (artistCoversTimer !== undefined) window.clearTimeout(artistCoversTimer)
  scrollTarget.removeEventListener('scroll', scheduleMeasure)
  window.removeEventListener('resize', scheduleMeasure)
  if (rafId) window.cancelAnimationFrame(rafId)
  libraryAbort?.abort()
  stopSlideoverAudio()
})

watch([data, viewMode, libraryView, coverSize], () => {
  nextTick(measureVirtualViewport)
})

const selectedAlbum = computed(
  () => allVisibleAlbums.value.find((a) => a.key === selectedAlbumKey.value) ?? null,
)
const albumDetailOpen = computed({
  get: () => selectedAlbum.value !== null,
  set: (open: boolean) => {
    if (!open) selectedAlbumKey.value = ''
  },
})

let previewAudio: HTMLAudioElement | null = null

function stopSlideoverAudio() {
  if (previewAudio) {
    // Detach handlers before clearing src so teardown does not trigger onerror
    previewAudio.onended = null
    previewAudio.onerror = null
    previewAudio.pause()
    previewAudio.removeAttribute('src')
    previewAudio.load()
    previewAudio = null
  }
  playingTrackKey.value = ''
}

function toggleSlideoverTrackPlay(row: LibraryRow) {
  const key = itemKey(row)
  if (playingTrackKey.value === key) {
    stopSlideoverAudio()
    return
  }
  stopSlideoverAudio()
  const audio = new Audio(`/api/library/${encodeURIComponent(row.kind)}/${encodeURIComponent(row.ident)}/stream`)
  audio.onended = () => {
    if (previewAudio === audio && playingTrackKey.value === key) playingTrackKey.value = ''
  }
  audio.onerror = () => {
    if (previewAudio !== audio) return
    if (playingTrackKey.value === key) playingTrackKey.value = ''
    toast.add({ title: `Failed to play ${row.title}`, color: 'error' })
  }
  previewAudio = audio
  playingTrackKey.value = key
  void audio.play().catch(() => {
    if (previewAudio === audio && playingTrackKey.value === key) playingTrackKey.value = ''
  })
}

watch(albumDetailOpen, (open) => {
  if (!open) stopSlideoverAudio()
})

const selectedAlbumTracks = computed<(AlbumSlideoverTrack & { raw: LibraryRow })[]>(() =>
  (selectedAlbum.value?.tracks ?? []).map((track, idx) => ({
    key: itemKey(track),
    trackNumber: track.track_number ?? idx + 1,
    title: track.title,
    artist: track.artist,
    href: track.href,
    meta: [track.quality, track.size_human].filter(Boolean).join(' · '),
    dotClass: statusDotClass(track.color),
    raw: track,
  })),
)

const filteredArtistTracks = computed(() => {
  const tracks = artistCheckData.value?.tracks ?? []
  if (artistCheckFilter.value === 'missing') return tracks.filter((t) => !t.owned)
  if (artistCheckFilter.value === 'owned') return tracks.filter((t) => t.owned)
  return tracks
})

watch(coverSize, (val) => {
  localStorage.setItem(COVER_SIZE_KEY, String(val))
})

watch(viewMode, (val) => {
  localStorage.setItem(VIEW_MODE_KEY, val)
})

function itemKey(row: Pick<LibraryRow, 'kind' | 'ident'>): string {
  return `${row.kind}:${row.ident}`
}

function isSelected(row: LibraryRow): boolean {
  return selected.value.includes(itemKey(row))
}

function toggleSelected(row: LibraryRow, checked: boolean | 'indeterminate') {
  const key = itemKey(row)
  if (checked === true) {
    if (!selected.value.includes(key)) {
      selected.value = [...selected.value, key]
    }
  } else {
    selected.value = selected.value.filter((item) => item !== key)
  }
}

const allVisibleSelected = computed<boolean | 'indeterminate'>(() => {
  const rows = allVisibleRows.value
  if (rows.length === 0) return false
  const count = rows.filter((r) => selected.value.includes(itemKey(r))).length
  if (count === 0) return false
  return count === rows.length ? true : 'indeterminate'
})

function toggleAllVisible(checked: boolean | 'indeterminate') {
  const rows = allVisibleRows.value
  const keys = rows.map(itemKey)
  if (checked === true) {
    selected.value = Array.from(new Set([...selected.value, ...keys]))
  } else {
    const keySet = new Set(keys)
    selected.value = selected.value.filter((k) => !keySet.has(k))
  }
}

function isAlbumSelected(album: LibraryAlbum): boolean {
  return selectedAlbums.value.includes(album.key)
}

function toggleAlbumSelected(album: LibraryAlbum, checked: boolean | 'indeterminate') {
  if (checked === true) {
    if (!selectedAlbums.value.includes(album.key)) {
      selectedAlbums.value = [...selectedAlbums.value, album.key]
    }
  } else {
    selectedAlbums.value = selectedAlbums.value.filter((k) => k !== album.key)
  }
}

const allVisibleAlbumsSelected = computed<boolean | 'indeterminate'>(() => {
  const albums = allVisibleAlbums.value
  if (albums.length === 0) return false
  const count = albums.filter((a) => selectedAlbums.value.includes(a.key)).length
  if (count === 0) return false
  return count === albums.length ? true : 'indeterminate'
})

function toggleAllVisibleAlbums(checked: boolean | 'indeterminate') {
  const keys = allVisibleAlbums.value.map((a) => a.key)
  if (checked === true) {
    selectedAlbums.value = Array.from(new Set([...selectedAlbums.value, ...keys]))
  } else {
    const keySet = new Set(keys)
    selectedAlbums.value = selectedAlbums.value.filter((k) => !keySet.has(k))
  }
}

function progressBarClass(owned: number, total: number, active: number, missing: number): string {
  if (total > 0 && owned === total) return 'bg-success'
  if (active > 0) return 'bg-warning'
  if (owned === 0 && missing > 0) return 'bg-error'
  return 'bg-primary'
}

function artistProgressPct(artist: LibraryArtist): number {
  if (!artist.track_count) return 0
  return Math.round((artist.owned_count / artist.track_count) * 100)
}

function statusDotClass(color: LibraryRow['color']): string {
  if (color === 'green') return 'bg-success'
  if (color === 'yellow') return 'bg-warning'
  if (color === 'blue') return 'bg-info'
  return 'bg-error'
}

function statusBadgeColor(color: LibraryRow['color']): 'success' | 'warning' | 'info' | 'error' {
  if (color === 'green') return 'success'
  if (color === 'yellow') return 'warning'
  if (color === 'blue') return 'info'
  return 'error'
}

function albumProgressPct(album: LibraryAlbum): number {
  if (!album.track_count) return 0
  return Math.round((album.owned_count / album.track_count) * 100)
}

function isSingleAlbum(row: LibraryRow): boolean {
  return (
    row.album_type === 'single' ||
    (!!row.album && row.album.trim().toLowerCase() === row.title.trim().toLowerCase())
  )
}

function rowMenuItems(row: LibraryRow): DropdownMenuItem[][] {
  const items: DropdownMenuItem[] = [
    {
      label: 'Open details',
      icon: 'i-material-symbols:open-in-new-rounded',
      to: row.href,
    },
    {
      label: 'Artist releases',
      icon: 'i-material-symbols:album-outline',
      onSelect: () => {
        void openArtistCheck(row.artist)
      },
    },
  ]
  if (!row.album) {
    items.splice(1, 0, {
      label: checkingAlbumKey.value === itemKey(row) ? 'Checking album…' : 'Check album',
      icon: 'i-material-symbols:search-rounded',
      disabled: checkingAlbumKey.value === itemKey(row),
      onSelect: () => {
        void checkRowAlbum(row)
      },
    })
  }
  return [items]
}

function showError(err: unknown, fallback: string) {
  const message = err instanceof Error ? err.message : fallback
  toast.add({ title: message, color: 'error' })
}

function albumCoverSrc(album: LibraryAlbum): string {
  return album.cover || album.cover_url || ''
}

function markCoverBroken(src: string) {
  if (src) brokenCovers[src] = true
}

function onAlbumRowSelect(e: Event, row: TableRow<LibraryAlbum>) {
  if ((e.target as HTMLElement | null)?.closest('button, a, input, [role="checkbox"]')) return
  selectedAlbumKey.value = row.original.key
}

let libraryAbort: AbortController | undefined

async function loadLibrary() {
  libraryAbort?.abort()
  const controller = new AbortController()
  libraryAbort = controller
  loading.value = true
  error.value = ''
  try {
    const params = new URLSearchParams()
    if (filter.value && filter.value !== 'all') params.set('filter', filter.value)
    if (search.value.trim()) params.set('q', search.value.trim())
    if (sort.value && sort.value !== 'artist') params.set('sort', sort.value)
    if (order.value !== defaultSortOrder(sort.value)) params.set('order', order.value)
    if (artistFilter.value.trim()) params.set('artist', artistFilter.value.trim())
    params.set('view', libraryView.value)
    const qs = params.toString()
    data.value = await apiGet<LibraryResponse>(`/api/library${qs ? `?${qs}` : ''}`, controller.signal)
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    error.value = err instanceof Error ? err.message : 'Failed to load library'
  } finally {
    if (libraryAbort === controller) {
      loading.value = false
    }
  }
}

async function syncQueryAndReload() {
  const query: Record<string, string> = {}
  if (libraryView.value !== 'albums') query.view = libraryView.value
  if (filter.value && filter.value !== 'all') query.filter = filter.value
  if (search.value.trim()) query.q = search.value.trim()
  if (sort.value && sort.value !== 'artist') query.sort = sort.value
  if (order.value !== defaultSortOrder(sort.value)) query.order = order.value
  if (artistFilter.value.trim()) query.artist = artistFilter.value.trim()
  await router.replace({ query })
  await loadLibrary()
}

function setLibraryView(next: 'albums' | 'non-albums' | 'artists') {
  if (libraryView.value === next) return
  libraryView.value = next
  selected.value = []
  selectedAlbums.value = []
  void syncQueryAndReload()
}

function openArtistFromList(artist: LibraryArtist) {
  artistFilter.value = artist.artist
  selectedAlbumKey.value = ''
  selected.value = []
  selectedAlbums.value = []
  libraryView.value = artist.album_count > 0 ? 'albums' : 'non-albums'
  void syncQueryAndReload()
}

function primaryArtistName(artist: string): string {
  const first = artist.split(',')[0]?.trim()
  return first || artist.trim()
}

function filterByArtist(artist: string) {
  artistFilter.value = primaryArtistName(artist)
  selectedAlbumKey.value = ''
  if (libraryView.value === 'artists') {
    libraryView.value = 'albums'
  }
  void syncQueryAndReload()
}

function clearArtistFilter() {
  artistFilter.value = ''
  void syncQueryAndReload()
}

function clearSearchFilter() {
  search.value = ''
  void syncQueryAndReload()
}

watch(
  () => route.query.q,
  (nextQ) => {
    const val = typeof nextQ === 'string' ? nextQ : ''
    if (val !== search.value) {
      search.value = val
      void loadLibrary()
    }
  },
)

watch(
  () => [route.query.artist, route.query.check] as const,
  ([nextArtistRaw, nextCheck]) => {
    const nextArtist = typeof nextArtistRaw === 'string' ? nextArtistRaw : ''
    if (nextArtist !== artistFilter.value) {
      artistFilter.value = nextArtist
      selectedAlbumKey.value = ''
      void loadLibrary()
    }
    if (nextCheck === '1' && nextArtist.trim()) {
      void openArtistCheck(nextArtist)
    }
  },
)

watch(artistFilter, (nextArtist) => {
  if (nextArtist.trim() && libraryView.value === 'artists') {
    libraryView.value = 'albums'
  }
})

async function openArtistCheck(artist: string) {
  const target = primaryArtistName(artist)
  if (!target) return
  artistCheckQuery.value = target
  artistCheckOpen.value = true
  artistCheckLoading.value = true
  artistCheckError.value = ''
  artistCheckData.value = null
  artistCheckFilter.value = 'all'
  for (const k of Object.keys(expandedRgIds)) delete expandedRgIds[k]
  for (const k of Object.keys(rgTracks)) delete rgTracks[k]
  for (const k of Object.keys(rgErrors)) delete rgErrors[k]
  try {
    const params = new URLSearchParams({ artist: target })
    artistCheckData.value = await apiGet<ArtistCheckResponse>(`/api/library/artist-check?${params}`)
  } catch (err) {
    artistCheckError.value = err instanceof Error ? err.message : 'Failed to check artist releases'
  } finally {
    artistCheckLoading.value = false
  }
}

async function toggleReleaseGroup(rg: ReleaseGroupItem) {
  const next = !expandedRgIds[rg.rg_id]
  expandedRgIds[rg.rg_id] = next
  if (!next || rgTracks[rg.rg_id]) return
  rgLoading[rg.rg_id] = true
  rgErrors[rg.rg_id] = ''
  try {
    const res = await apiGet<{ rg_id: string; tracks: ReleaseGroupTrack[] }>(
      `/api/library/release-group/${encodeURIComponent(rg.rg_id)}/tracks`,
    )
    rgTracks[rg.rg_id] = res.tracks ?? []
  } catch (err) {
    rgErrors[rg.rg_id] = err instanceof Error ? err.message : 'Failed to load tracks'
  } finally {
    rgLoading[rg.rg_id] = false
  }
}

async function addReleaseGroupToLibrary(rg: ReleaseGroupItem) {
  addingRg[rg.rg_id] = true
  try {
    await apiPostJson('/api/library/albums', {
      rg_id: rg.rg_id,
      album: rg.title,
      artist: rg.artist || artistCheckData.value?.artist || '',
      album_type: rg.primary_type,
      cover_url: rg.cover_url,
    })
    addedRg[rg.rg_id] = true
    toast.add({ title: `Added ${rg.title} to library`, color: 'success' })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to add album to library')
  } finally {
    addingRg[rg.rg_id] = false
  }
}

async function addRgTrackToLibrary(rg: ReleaseGroupItem, track: ReleaseGroupTrack) {
  const key = track.recording_id || track.title
  addingRgTrack.value = key
  try {
    await apiPostJson('/api/library/tracks', {
      title: track.title,
      artist: track.artist || rg.artist || artistCheckData.value?.artist || '',
      recording_id: track.recording_id || undefined,
      album: track.album || rg.title,
      album_type: track.album_type || rg.primary_type,
      deezer_album_id: track.rg_id || rg.rg_id,
      cover_url: track.cover_url || rg.cover_url,
      track_number: track.track_number ?? null,
      disc_number: track.disc_number ?? 1,
    })
    addedRgTracks[key] = true
    toast.add({ title: `Added ${track.title} to library`, color: 'success' })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to add track to library')
  } finally {
    addingRgTrack.value = ''
  }
}

async function queueRgTrack(track: ReleaseGroupTrack) {
  const key = track.recording_id || track.title
  queueingRgTrack.value = key
  try {
    await apiPostJson('/api/downloads', {
      recording_id: track.recording_id || undefined,
      title: track.title,
      artists: track.artist ? [track.artist] : [],
      allow_missing: true,
    })
    track.active = true
    toast.add({ title: `Queued ${track.title}`, color: 'success', actions: activityToastActions })
  } catch (err) {
    showError(err, 'Failed to queue song')
  } finally {
    queueingRgTrack.value = ''
  }
}

async function queueArtistTrack(track: ArtistTrack) {
  queueingVideoId.value = track.video_id
  try {
    await apiPostJson('/api/downloads', {
      video_id: track.video_id,
      title: track.title,
      artists: [track.artists],
      allow_missing: true,
    })
    track.active = true
    toast.add({ title: `Queued ${track.title}`, color: 'success', actions: activityToastActions })
  } catch (err) {
    showError(err, 'Failed to queue song')
  } finally {
    queueingVideoId.value = ''
  }
}

async function checkRowAlbum(row: LibraryRow) {
  const key = itemKey(row)
  checkingAlbumKey.value = key
  try {
    const res = await apiPostJson<{ found: boolean; album: string }>(
      `/api/library/${row.kind}/${row.ident}/check-album`,
    )
    if (res.found && res.album) {
      row.album = res.album
      toast.add({ title: `Album: ${res.album}`, color: 'success' })
      await loadLibrary()
    } else {
      toast.add({ title: `No album found for ${row.title}`, color: 'neutral' })
    }
  } catch (err) {
    showError(err, 'Album check failed')
  } finally {
    checkingAlbumKey.value = ''
  }
}

async function downloadAlbumTrack(row: LibraryRow) {
  const key = itemKey(row)
  downloadingAlbumTrackKey.value = key
  try {
    await apiPostJson('/api/downloads', {
      video_id: row.video_id || undefined,
      spotify_id: row.spotify_id || undefined,
      title: row.title,
      artists: row.artist ? [row.artist] : [],
      allow_missing: true,
    })
    toast.add({ title: `Queued ${row.title}`, color: 'success', actions: activityToastActions })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to queue track')
  } finally {
    downloadingAlbumTrackKey.value = ''
  }
}

const DOWNLOAD_BATCH_LIMIT = 200

async function postDownloadBatch(
  tracks: LibraryRow[],
): Promise<{ queued: number; owned: number }> {
  let queued = 0
  let owned = 0
  for (let i = 0; i < tracks.length; i += DOWNLOAD_BATCH_LIMIT) {
    const chunk = tracks.slice(i, i + DOWNLOAD_BATCH_LIMIT)
    const res = await apiPostJson<{ queued: number; owned?: number }>('/api/downloads/batch', {
      items: chunk.map((track) => ({
        video_id: track.video_id || undefined,
        spotify_id: track.spotify_id || undefined,
        title: track.title,
        artists: track.artist ? [track.artist] : [],
        allow_missing: true,
      })),
    })
    queued += res.queued
    owned += res.owned ?? 0
  }
  return { queued, owned }
}

async function downloadAlbumMissing(album: LibraryAlbum) {
  const missing = album.tracks.filter((t) => t.color === 'red' || t.color === 'blue')
  if (missing.length === 0) return
  downloadingAlbumMissing.value = true
  downloadingAlbumKey.value = album.key
  try {
    const res = await postDownloadBatch(missing)
    toast.add({
      title: `Queued ${res.queued} missing track${res.queued === 1 ? '' : 's'}`,
      color: 'success',
      actions: res.queued > 0 ? activityToastActions : undefined,
    })
    if (res.queued > 0 || res.owned > 0) {
      await loadLibrary()
    }
  } catch (err) {
    showError(err, 'Failed to queue missing tracks')
  } finally {
    downloadingAlbumMissing.value = false
    downloadingAlbumKey.value = ''
  }
}

async function syncAlbumFromDeezer(album: LibraryAlbum) {
  syncingAlbum.value = true
  try {
    const res = await apiPostJson<{ found: boolean; rg_id: string | null; album: string; added: number }>(
      '/api/library/albums/sync',
      {
        album: album.album,
        artist: album.artist,
        rg_id: album.deezer_album_id || undefined,
      },
    )
    if (!res.found) {
      toast.add({ title: 'No matching album found on Deezer', color: 'neutral' })
      return
    }
    await loadLibrary()
    if (res.rg_id) {
      selectedAlbumKey.value = `rg::${res.rg_id}`
    }
    toast.add({ title: `Synced ${res.album} (${res.added} tracks)`, color: 'success' })
  } catch (err) {
    showError(err, 'Failed to sync album from Deezer')
  } finally {
    syncingAlbum.value = false
  }
}

function setFilter(next: string) {
  filter.value = next
  void syncQueryAndReload()
}

function onSortChange() {
  order.value = defaultSortOrder(sort.value)
  void syncQueryAndReload()
}

function toggleSortOrder() {
  order.value = order.value === 'asc' ? 'desc' : 'asc'
  void syncQueryAndReload()
}

async function deleteSlideoverTrack(row: LibraryRow, scope: 'file' | 'library') {
  const key = itemKey(row)
  deletingTrackKey.value = key
  if (playingTrackKey.value === key) {
    stopSlideoverAudio()
  }
  try {
    await apiDelete(`/api/library/${encodeURIComponent(row.kind)}/${encodeURIComponent(row.ident)}?scope=${scope}`)
    toast.add({
      title: scope === 'file' ? `Moved ${row.title} to Trash` : `Removed ${row.title} from library`,
      color: 'success',
    })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to remove track')
  } finally {
    deletingTrackKey.value = ''
  }
}

function slideoverTrackMenuItems(row: LibraryRow): DropdownMenuItem[][] {
  const items: DropdownMenuItem[] = [
    {
      label: 'Open details',
      icon: 'i-material-symbols:open-in-new-rounded',
      to: row.href,
    },
  ]
  if (row.color === 'green') {
    items.push({
      label: 'Remove file (Trash)',
      icon: 'i-material-symbols:delete-outline-rounded',
      onSelect: () => {
        pendingAction.value = { type: 'track-delete', row, scope: 'file' }
      },
    })
  }
  if (row.color !== 'yellow') {
    items.push({
      label: 'Remove from library',
      icon: 'i-material-symbols:close-rounded',
      color: 'error',
      onSelect: () => {
        pendingAction.value = { type: 'track-delete', row, scope: 'library' }
      },
    })
  }
  return [items]
}

const selectedAlbumObjects = computed(() =>
  allVisibleAlbums.value.filter((a) => selectedAlbums.value.includes(a.key)),
)

const selectedAlbumTrackCount = computed(() =>
  selectedAlbumObjects.value.reduce((acc, a) => acc + a.tracks.length, 0),
)

async function runBulkAlbums(action: 'redownload' | 'sync' | 'delete') {
  const albums = selectedAlbumObjects.value
  if (albums.length === 0) return
  busy.value = `bulk-album-${action}`
  try {
    if (action === 'redownload') {
      const missing = albums.flatMap((a) =>
        a.tracks.filter((t) => t.color === 'red' || t.color === 'blue'),
      )
      if (missing.length === 0) {
        toast.add({ title: 'No missing tracks in selected albums', color: 'neutral' })
        return
      }
      const res = await postDownloadBatch(missing)
      toast.add({
        title: `Queued ${res.queued} missing track${res.queued === 1 ? '' : 's'}`,
        color: 'success',
      })
    } else if (action === 'sync') {
      let synced = 0
      for (const album of albums) {
        try {
          const res = await apiPostJson<{ found: boolean }>('/api/library/albums/sync', {
            album: album.album,
            artist: album.artist,
            rg_id: album.deezer_album_id || undefined,
          })
          if (res.found) synced += 1
        } catch {
          // continue syncing remaining selected albums
        }
      }
      toast.add({
        title: `Synced ${synced} of ${albums.length} album(s)`,
        color: synced > 0 ? 'success' : 'neutral',
      })
    } else if (action === 'delete') {
      const items = albums.flatMap((a) => a.tracks.map(itemKey))
      await apiPostJson('/api/library/bulk', { action: 'delete', items })
      toast.add({ title: `Deleted ${albums.length} album(s)`, color: 'success' })
      confirmBulkAlbumDeleteOpen.value = false
    }
    selectedAlbums.value = []
    await loadLibrary()
  } catch (err) {
    showError(err, 'Bulk album action failed')
  } finally {
    busy.value = ''
  }
}

async function runAction(key: string, url: string, successTitle: string) {
  busy.value = key
  try {
    await apiPostJson(url)
    toast.add({ title: successTitle, color: 'success' })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Action failed')
  } finally {
    busy.value = ''
  }
}

async function downloadRow(row: LibraryRow) {
  const key = itemKey(row)
  downloadingKey.value = key
  try {
    if (row.kind === 'song') {
      await apiPostJson('/api/downloads', {
        video_id: row.video_id || undefined,
        spotify_id: row.spotify_id || undefined,
        title: row.title,
        artists: row.artist ? [row.artist] : [],
        allow_missing: true,
      })
    } else {
      await apiPostJson(`/api/library/${row.kind}/${row.ident}/download`)
    }
    toast.add({ title: `Queued ${row.title}`, color: 'success', actions: activityToastActions })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to queue download')
  } finally {
    downloadingKey.value = ''
  }
}

async function confirmPendingLibraryAction() {
  const action = pendingAction.value
  if (!action) return
  if (action.type === 'organize') {
    await runAction('organize', '/api/library/organize', 'Library organized')
  } else {
    await deleteSlideoverTrack(action.row, action.scope)
  }
  pendingAction.value = null
}

async function runBulk(action: 'redownload' | 'delete') {
  if (selected.value.length === 0) return
  busy.value = `bulk-${action}`
  try {
    await apiPostJson('/api/library/bulk', {
      action,
      items: selected.value,
    })
    toast.add({
      title: action === 'redownload' ? 'Queued selected items' : 'Deleted selected items',
      color: 'success',
      actions: action === 'redownload' ? activityToastActions : undefined,
    })
    selected.value = []
    confirmBulkDeleteOpen.value = false
    await loadLibrary()
  } catch (err) {
    showError(err, 'Bulk action failed')
  } finally {
    busy.value = ''
  }
}

onMounted(() => {
  void loadLibrary()
  if (route.query.check === '1' && artistFilter.value.trim()) {
    void openArtistCheck(artistFilter.value)
  }
})
</script>

<template>
  <UDashboardPanel id="library">
    <template #header>
      <UDashboardNavbar title="Library">
        <template #right>
          <div class="flex items-center gap-1.5 sm:gap-2">
            <UButton
              v-if="data && data.missing_count > 0"
              size="md"
              color="primary"
              icon="i-material-symbols:download-rounded"
              aria-label="Re-download missing"
              title="Re-download missing"
              :loading="busy === 'redownload-missing'"
              @click="runAction('redownload-missing', '/api/library/redownload-missing', 'Queued missing downloads')"
            >
              <span class="hidden md:inline">Re-download missing</span>
            </UButton>
            <UButton
              v-if="data && data.upgradable_count > 0"
              size="md"
              color="primary"
              variant="soft"
              icon="i-material-symbols:arrow-circle-up-outline-rounded"
              aria-label="Upgrade all"
              title="Upgrade all"
              :loading="busy === 'upgrade-all'"
              @click="runAction('upgrade-all', '/api/library/upgrade-all', 'Queued upgrades')"
            >
              <span class="hidden md:inline">Upgrade all</span>
            </UButton>
            <UButton
              size="lg"
              variant="outline"
              color="neutral"
              icon="i-material-symbols:refresh-rounded"
              aria-label="Rescan"
              title="Rescan"
              :loading="busy === 'rescan'"
              @click="runAction('rescan', '/api/library/rescan', 'Library rescanned')"
            >
              <span class="hidden md:inline">Rescan</span>
            </UButton>
            <UDropdownMenu :items="libraryMenuItems">
              <UButton
                size="lg"
                variant="outline"
                color="neutral"
                icon="i-material-symbols:more-horiz"
                aria-label="Library actions"
              />
            </UDropdownMenu>
          </div>
        </template>
      </UDashboardNavbar>

      <UDashboardToolbar
        :ui="{
          root: 'h-auto min-h-(--ui-header-height) flex-wrap gap-y-2 py-2 overflow-visible',
          left: 'w-full sm:w-auto max-w-full overflow-x-auto',
          right: 'w-full sm:w-auto justify-between sm:justify-end',
        }"
      >
        <template #left>
          <UTabs
            :model-value="libraryView"
            :items="libraryViewTabs"
            :content="false"
            size="lg"
            :ui="{ trigger: 'px-2.5 sm:px-3 text-xs sm:text-sm whitespace-nowrap' }"
            @update:model-value="setLibraryView($event as 'albums' | 'non-albums' | 'artists')"
          />
        </template>

        <template #right>
          <div class="flex flex-wrap items-center gap-2 sm:gap-2.5 w-full sm:w-auto justify-between sm:justify-end">
            <div class="flex items-center gap-1">
              <USelect
                id="library-sort"
                v-model="sort"
                name="sort"
                aria-label="Sort by"
                :items="sortItems"
                size="lg"
                class="w-32"
                @update:model-value="onSortChange"
              />
              <UButton
                size="lg"
                color="neutral"
                variant="outline"
                :icon="order === 'asc' ? 'i-material-symbols:arrow-upward-rounded' : 'i-material-symbols:arrow-downward-rounded'"
                :aria-label="`Sort direction: ${order === 'asc' ? 'ascending' : 'descending'}`"
                :title="order === 'asc' ? 'Ascending (click to reverse)' : 'Descending (click to reverse)'"
                @click="toggleSortOrder"
              />
            </div>
            <div class="flex items-center gap-2">
              <UFieldGroup size="lg">
                <UButton
                  icon="i-material-symbols:grid-view-outline-rounded"
                  aria-label="Grid view"
                  :color="viewMode === 'grid' ? 'primary' : 'neutral'"
                  :variant="viewMode === 'grid' ? 'solid' : 'outline'"
                  @click="viewMode = 'grid'"
                >
                  <span class="hidden sm:inline">Grid</span>
                </UButton>
                <UButton
                  icon="i-material-symbols:view-list-outline-rounded"
                  aria-label="List view"
                  :color="viewMode === 'list' ? 'primary' : 'neutral'"
                  :variant="viewMode === 'list' ? 'solid' : 'outline'"
                  @click="viewMode = 'list'"
                >
                  <span class="hidden sm:inline">List</span>
                </UButton>
              </UFieldGroup>

              <UPopover
                :content="{ align: 'end' }"
                :ui="{ content: 'p-0 max-h-[70vh] overflow-y-auto w-[min(92vw,34rem)]' }"
              >
                <UButton
                  size="lg"
                  color="neutral"
                  variant="outline"
                  icon="i-material-symbols:tune-rounded"
                  aria-label="View options"
                >
                  <span class="hidden sm:inline">View</span>
                  <span
                    v-if="filter !== 'all' || hiddenCols.length > 0"
                    class="size-1.5 rounded-full bg-primary"
                    aria-hidden="true"
                  />
                </UButton>

                <template #content>
                  <div class="grid grid-cols-1 sm:grid-cols-3 divide-y sm:divide-y-0 sm:divide-x divide-default">
                    <div class="p-3.5 flex flex-col gap-3">
                      <p class="text-xs font-semibold text-muted">Layout</p>
                      <div class="flex flex-col gap-1">
                        <UButton
                          size="md"
                          block
                          :color="viewMode === 'grid' ? 'primary' : 'neutral'"
                          :variant="viewMode === 'grid' ? 'soft' : 'ghost'"
                          icon="i-material-symbols:grid-view-outline-rounded"
                          class="justify-start"
                          @click="viewMode = 'grid'"
                        >
                          Grid
                        </UButton>
                        <UButton
                          size="md"
                          block
                          :color="viewMode === 'list' ? 'primary' : 'neutral'"
                          :variant="viewMode === 'list' ? 'soft' : 'ghost'"
                          icon="i-material-symbols:view-list-outline-rounded"
                          class="justify-start"
                          @click="viewMode = 'list'"
                        >
                          List
                        </UButton>
                      </div>
                      <div v-if="viewMode === 'grid'" class="pt-1 flex flex-col gap-2">
                        <span class="text-xs text-muted tabular-nums">Cover size ({{ coverSize }}px)</span>
                        <USlider
                          id="library-cover-size"
                          v-model="coverSize"
                          name="cover_size"
                          aria-label="Cover size"
                          :min="96"
                          :max="320"
                          :step="8"
                          size="lg"
                        />
                      </div>
                    </div>

                    <div class="p-3.5 flex flex-col gap-2.5">
                      <p class="text-xs font-semibold text-muted">Status</p>
                      <div class="flex flex-col gap-1">
                        <UButton
                          v-for="btn in filterButtons"
                          :key="btn.id"
                          size="md"
                          block
                          :color="filter === btn.id ? 'primary' : 'neutral'"
                          :variant="filter === btn.id ? 'soft' : 'ghost'"
                          class="justify-start tabular-nums"
                          @click="setFilter(btn.id)"
                        >
                          {{ btn.label }}
                        </UButton>
                      </div>
                    </div>

                    <div class="p-3.5 flex flex-col gap-2.5">
                      <div class="flex items-center justify-between gap-2">
                        <p class="text-xs font-semibold text-muted">Columns</p>
                        <UButton
                          v-if="hiddenCols.length > 0"
                          size="xs"
                          color="neutral"
                          variant="link"
                          class="p-0 h-auto"
                          @click="hiddenCols = []"
                        >
                          Reset
                        </UButton>
                      </div>
                      <div v-if="libraryView === 'albums'" class="flex flex-col gap-2">
                        <UCheckbox
                          v-for="col in albumOptionalCols"
                          :key="col.key"
                          :id="`col-album-${col.key}`"
                          :name="`col_album_${col.key}`"
                          :label="col.label"
                          size="md"
                          :model-value="isColVisible(col.key)"
                          @update:model-value="toggleCol(col.key, $event)"
                        />
                      </div>
                      <div v-else-if="libraryView === 'non-albums'" class="flex flex-col gap-2">
                        <UCheckbox
                          v-for="col in nonAlbumOptionalCols"
                          :key="col.key"
                          :id="`col-song-${col.key}`"
                          :name="`col_song_${col.key}`"
                          :label="col.label"
                          size="md"
                          :model-value="isColVisible(col.key)"
                          @update:model-value="toggleCol(col.key, $event)"
                        />
                      </div>
                      <p v-else class="text-xs text-muted">
                        All artist columns are shown.
                      </p>
                    </div>
                  </div>
                </template>
              </UPopover>
            </div>
          </div>
        </template>
      </UDashboardToolbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-5">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <!-- Status filter strip & legend -->
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="flex flex-wrap items-center gap-2 max-w-full">
            <UTooltip text="Filter counts are in tracks; tabs count albums, non-album tracks, and artists">
              <span class="text-xs text-muted whitespace-nowrap cursor-help">Track counts</span>
            </UTooltip>
            <UFieldGroup size="md" class="max-w-full overflow-x-auto">
            <UButton
              v-for="btn in filterButtons"
              :key="btn.id"
              :color="filter === btn.id ? 'primary' : 'neutral'"
              :variant="filter === btn.id ? 'solid' : 'outline'"
              @click="setFilter(btn.id)"
            >
              {{ btn.label }}
            </UButton>
            </UFieldGroup>
          </div>

          <div class="hidden lg:flex items-center gap-4 text-xs text-muted">
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-success" />
              On disk
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-info" />
              Bookmarked
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-error" />
              Missing
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-warning" />
              Queued or running
            </span>
          </div>
        </div>

        <div
          v-if="search"
          class="flex flex-wrap items-center justify-between gap-2 rounded-md border border-default bg-elevated/40 px-3.5 py-2 text-sm"
        >
          <div class="flex items-center gap-2">
            <UIcon name="i-material-symbols:search-rounded" class="size-4 text-primary" />
            <span class="text-muted">Search:</span>
            <strong class="text-highlighted">{{ search }}</strong>
          </div>
          <UButton
            size="md"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:close-rounded"
            @click="clearSearchFilter"
          >
            Clear
          </UButton>
        </div>

        <div
          v-if="artistFilter"
          class="flex flex-wrap items-center justify-between gap-4 rounded-md border border-default bg-elevated/50 p-4"
        >
          <div class="flex items-center gap-4 min-w-0 flex-1">
            <div class="size-16 shrink-0 overflow-hidden rounded-md bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10">
              <img
                v-if="artistStageCover && !brokenCovers[artistStageCover]"
                :src="artistStageCover"
                :alt="artistFilter"
                class="h-full w-full object-cover"
                @error="markCoverBroken(artistStageCover)"
              />
              <div v-else class="flex h-full w-full items-center justify-center text-muted">
                <UIcon name="i-material-symbols:person-outline-rounded" class="size-7" />
              </div>
            </div>

            <div class="min-w-0 flex-1 space-y-1.5">
              <h2 class="truncate text-lg font-semibold tracking-tight text-highlighted">
                {{ artistFilter }}
              </h2>
              <div v-if="data" class="flex flex-wrap items-center gap-x-3 gap-y-1.5 text-xs text-muted tabular-nums">
                <div class="flex items-center gap-2">
                  <div class="w-24 h-1.5 overflow-hidden rounded-full bg-muted">
                    <div
                      class="h-full transition-[width] duration-300 ease-out"
                      :class="progressBarClass(data.scoped_owned_count, data.total_count, 0, data.missing_count)"
                      :style="{ width: `${artistSummaryPct}%` }"
                    />
                  </div>
                  <span>{{ data.scoped_owned_count }}/{{ data.total_count }} tracks ({{ artistSummaryPct }}%)</span>
                </div>
                <span v-if="data.albums_count > 0">· {{ data.albums_count }} album{{ data.albums_count === 1 ? '' : 's' }}</span>
                <span v-if="data.scoped_size_human">· {{ data.scoped_size_human }}</span>
              </div>
            </div>
          </div>

          <div class="flex items-center gap-2 shrink-0">
            <UButton
              size="md"
              color="primary"
              variant="soft"
              icon="i-material-symbols:album-outline"
              @click="openArtistCheck(artistFilter)"
            >
              Check artist releases
            </UButton>
            <UButton
              size="md"
              color="neutral"
              variant="ghost"
              icon="i-material-symbols:close-rounded"
              @click="clearArtistFilter"
            >
              Clear
            </UButton>
          </div>
        </div>

        <!-- Loading skeleton -->
        <div
          v-if="loading && !data"
          class="grid gap-4"
          :style="{
            '--cover': `${coverSize}px`,
            gridTemplateColumns: 'repeat(auto-fill, minmax(var(--cover, 160px), 1fr))',
          }"
        >
          <div v-for="n in 10" :key="n" class="flex flex-col gap-2">
            <USkeleton class="aspect-square w-full rounded-lg" />
            <USkeleton class="h-4 w-3/4" />
            <USkeleton class="h-3 w-1/2" />
          </div>
        </div>

        <!-- Albums view -->
        <template v-else-if="libraryView === 'albums'">
          <UEmpty
            v-if="data && allVisibleAlbums.length === 0 && !loading"
            icon="i-material-symbols:album-outline"
            title="No albums match the current filter"
            :description="data.non_album_count > 0 ? `You have ${data.non_album_count} non-album tracks.` : 'Try adjusting your search or filter.'"
            :actions="data.non_album_count > 0 ? [{ label: `View Non-albums (${data.non_album_count})`, variant: 'outline', color: 'neutral', onClick: () => setLibraryView('non-albums') }] : undefined"
          />

          <div
            v-else-if="data && allVisibleAlbums.length > 0 && viewMode === 'grid'"
            ref="listContainerRef"
            class="flex flex-col gap-8"
            :style="artistAlbumGroups.length > 1 ? undefined : { paddingTop: `${albumWindow.padTop}px`, paddingBottom: `${albumWindow.padBottom}px` }"
          >
            <div v-for="section in albumSections" :key="section.type" class="flex flex-col gap-3">
              <div v-if="section.label" class="flex items-center justify-between border-b border-default pb-2">
                <h3 class="text-[13px] font-medium text-muted">
                  {{ section.label }}
                </h3>
                <UBadge color="neutral" variant="soft" class="tabular-nums">
                  {{ section.albums.length }}
                </UBadge>
              </div>
              <div
                class="grid gap-x-4 gap-y-6"
                :style="{
                  '--cover': `${coverSize}px`,
                  gridTemplateColumns: 'repeat(auto-fill, minmax(var(--cover, 160px), 1fr))',
                }"
              >
                <div
                  v-for="(album, idx) in section.albums"
                  :key="album.key"
                  class="group relative flex cursor-pointer flex-col"
                  @click="selectedAlbumKey = album.key"
                >
                  <div class="relative aspect-square w-full overflow-hidden rounded-lg bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:shadow-md group-hover:ring-primary/40">
                    <div
                      class="absolute top-2 left-2 z-10 rounded bg-default/90 p-0.5 shadow-xs backdrop-blur-xs transition-opacity"
                      :class="isAlbumSelected(album) || selectedAlbums.length > 0 ? 'opacity-100' : 'opacity-100 md:[@media(hover:hover)]:opacity-0 md:group-hover:opacity-100 focus-within:opacity-100'"
                      @click.stop
                    >
                      <UCheckbox
                        :id="`album-grid-select-${section.type}-${idx}`"
                        :name="`album_select_${idx}`"
                        :model-value="isAlbumSelected(album)"
                        :aria-label="`Select ${album.album}`"
                        @update:model-value="toggleAlbumSelected(album, $event)"
                      />
                    </div>

                    <UTooltip
                      v-if="album.missing_count > 0"
                      :text="`Download ${album.missing_count} missing track${album.missing_count === 1 ? '' : 's'}`"
                    >
                      <UButton
                        size="md"
                        color="primary"
                        variant="solid"
                        icon="i-material-symbols:download-rounded"
                        :aria-label="`Download ${album.missing_count} missing track${album.missing_count === 1 ? '' : 's'} from ${album.album}`"
                        :loading="downloadingAlbumKey === album.key"
                        class="absolute right-2 bottom-2.5 z-10 min-h-9 min-w-9 justify-center shadow-sm transition-opacity sm:min-h-0 sm:min-w-0"
                        :class="downloadingAlbumKey === album.key ? 'opacity-100' : 'opacity-100 md:[@media(hover:hover)]:opacity-0 md:group-hover:opacity-100 focus-visible:opacity-100'"
                        @click.stop="downloadAlbumMissing(album)"
                      >
                        {{ album.missing_count }}
                      </UButton>
                    </UTooltip>

                    <img
                      v-if="albumCoverSrc(album) && !brokenCovers[albumCoverSrc(album)]"
                      :src="albumCoverSrc(album)"
                      :alt="album.album"
                      loading="lazy"
                      class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.03]"
                      @error="markCoverBroken(albumCoverSrc(album))"
                    />
                    <div v-else class="flex h-full w-full items-center justify-center text-muted">
                      <UIcon name="i-material-symbols:album-outline" class="size-10" />
                    </div>

                    <div class="absolute inset-x-0 bottom-0 h-1 bg-black/20 dark:bg-black/40">
                      <div
                        class="h-full transition-[width] duration-300 ease-out"
                        :class="progressBarClass(album.owned_count, album.track_count, album.active_count, album.missing_count)"
                        :style="{ width: `${albumProgressPct(album)}%` }"
                      />
                    </div>
                  </div>

                  <div class="flex flex-col gap-0.5 pt-2.5">
                    <p class="truncate font-track leading-snug text-highlighted group-hover:text-primary transition-colors">
                      {{ album.album }}
                    </p>
                    <button
                      type="button"
                      class="truncate text-left text-sm text-muted hover:text-highlighted hover:underline"
                      :title="`Filter library by ${album.artist}`"
                      @click.stop="filterByArtist(album.artist)"
                    >
                      {{ album.artist }}
                    </button>
                    <p class="truncate pt-0.5 text-xs text-muted tabular-nums">
                      {{ album.owned_count }}/{{ album.track_count }} · {{ formatAlbumType(album.album_type)
                      }}<template v-if="album.year"> · {{ album.year }}</template>
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div
            v-else-if="data && allVisibleAlbums.length > 0"
            ref="listContainerRef"
            class="flex flex-col gap-8"
            :style="artistAlbumGroups.length > 1 ? undefined : { paddingTop: `${albumWindow.padTop}px`, paddingBottom: `${albumWindow.padBottom}px` }"
          >
            <div v-for="section in albumSections" :key="section.type" class="flex flex-col gap-2.5">
              <div v-if="section.label" class="flex items-center justify-between border-b border-default pb-2">
                <h3 class="text-[13px] font-medium text-muted">
                  {{ section.label }}
                </h3>
                <UBadge color="neutral" variant="soft" class="tabular-nums">
                  {{ section.albums.length }}
                </UBadge>
              </div>
              <UTable
                :data="section.albums"
                :columns="visibleAlbumColumns"
                :loading="loading"
                :ui="{ base: 'table-auto md:table-fixed w-full md:min-w-[700px]', tr: 'cursor-pointer hover:bg-elevated/50 transition-colors' }"
                class="rounded-md border border-default overflow-x-auto"
                @select="onAlbumRowSelect"
              >
                <template #select-header>
                  <div @click.stop>
                    <UCheckbox
                      :id="`select-all-albums-${section.type}`"
                      name="select_all_albums"
                      :model-value="allVisibleAlbumsSelected"
                      aria-label="Select all visible albums"
                      @update:model-value="toggleAllVisibleAlbums"
                    />
                  </div>
                </template>

                <template #select-cell="{ row }">
                  <div @click.stop>
                    <UCheckbox
                      :id="`select-album-${section.type}-${row.index}`"
                      :name="`select_album_${row.index}`"
                      :model-value="isAlbumSelected(row.original)"
                      :aria-label="`Select ${row.original.album}`"
                      @update:model-value="toggleAlbumSelected(row.original, $event)"
                    />
                  </div>
                </template>

                <template #album-cell="{ row }">
                  <div class="flex items-center gap-3 min-w-0">
                    <div class="size-10 shrink-0 overflow-hidden rounded-sm bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10">
                      <img
                        v-if="albumCoverSrc(row.original) && !brokenCovers[albumCoverSrc(row.original)]"
                        :src="albumCoverSrc(row.original)"
                        :alt="row.original.album"
                        loading="lazy"
                        class="h-full w-full object-cover"
                        @error="markCoverBroken(albumCoverSrc(row.original))"
                      />
                      <div v-else class="flex h-full w-full items-center justify-center text-muted">
                        <UIcon name="i-material-symbols:album-outline" class="size-4" />
                      </div>
                    </div>
                    <div class="min-w-0 flex-1">
                      <p class="truncate font-track text-highlighted">{{ row.original.album }}</p>
                      <button
                        type="button"
                        class="block max-w-full truncate text-left text-sm text-muted hover:text-highlighted hover:underline"
                        @click.stop="filterByArtist(row.original.artist)"
                      >
                        {{ row.original.artist }}
                      </button>
                    </div>
                  </div>
                </template>

                <template #album_type-cell="{ row }">
                  <span class="text-xs text-muted whitespace-nowrap">
                    {{ formatAlbumType(row.original.album_type) }}
                  </span>
                </template>

                <template #year-cell="{ row }">
                  <span class="text-xs text-muted tabular-nums whitespace-nowrap">
                    {{ row.original.year || '—' }}
                  </span>
                </template>

                <template #progress-cell="{ row }">
                  <UTooltip :text="`${albumProgressPct(row.original)}% (${row.original.owned_count}/${row.original.track_count} tracks)`">
                    <div class="flex items-center gap-2.5 whitespace-nowrap">
                      <div class="w-20 h-1.5 overflow-hidden rounded-full bg-muted">
                        <div
                          class="h-full transition-[width] duration-300 ease-out"
                          :class="progressBarClass(row.original.owned_count, row.original.track_count, row.original.active_count, row.original.missing_count)"
                          :style="{ width: `${albumProgressPct(row.original)}%` }"
                        />
                      </div>
                      <span class="text-xs text-muted tabular-nums">
                        {{ row.original.owned_count }}/{{ row.original.track_count }}
                      </span>
                    </div>
                  </UTooltip>
                </template>

                <template #actions-cell="{ row }">
                  <div class="flex justify-end">
                    <UButton
                      v-if="row.original.missing_count > 0"
                      size="sm"
                      color="primary"
                      variant="soft"
                      icon="i-material-symbols:download-rounded"
                      :aria-label="`Download ${row.original.missing_count} missing tracks from ${row.original.album}`"
                      :loading="downloadingAlbumKey === row.original.key"
                      @click.stop="downloadAlbumMissing(row.original)"
                    >
                      <span class="hidden md:inline">Download </span>({{ row.original.missing_count }})
                    </UButton>
                  </div>
                </template>
              </UTable>
            </div>
          </div>
        </template>

        <!-- Artists view -->
        <template v-else-if="libraryView === 'artists'">
          <UEmpty
            v-if="data && allVisibleArtists.length === 0 && !loading"
            icon="i-material-symbols:person-outline-rounded"
            title="No artists match the current filter"
            description="Try clearing your search or switching filters."
          />

          <div
            v-else-if="data && allVisibleArtists.length > 0 && viewMode === 'grid'"
            ref="listContainerRef"
            :style="{ paddingTop: `${artistWindow.padTop}px`, paddingBottom: `${artistWindow.padBottom}px` }"
          >
            <div
              class="grid gap-x-4 gap-y-6"
              :style="{
                '--cover': `${coverSize}px`,
                gridTemplateColumns: 'repeat(auto-fill, minmax(var(--cover, 160px), 1fr))',
              }"
            >
              <div
                v-for="artist in visibleArtists"
                :key="artist.key"
                class="group relative flex cursor-pointer flex-col"
                @click="openArtistFromList(artist)"
              >
                <div class="relative aspect-square w-full overflow-hidden rounded-lg bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:shadow-md group-hover:ring-primary/40">
                  <img
                    v-if="artist.cover && !brokenCovers[artist.cover]"
                    :src="artist.cover"
                    :alt="artist.artist"
                    loading="lazy"
                    class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.03]"
                    @error="markCoverBroken(artist.cover)"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-muted">
                    <UIcon name="i-material-symbols:person-outline-rounded" class="size-10" />
                  </div>

                  <div class="absolute inset-x-0 bottom-0 h-1 bg-black/20 dark:bg-black/40">
                    <div
                      class="h-full transition-[width] duration-300 ease-out"
                      :class="progressBarClass(artist.owned_count, artist.track_count, artist.active_count, artist.missing_count)"
                      :style="{ width: `${artistProgressPct(artist)}%` }"
                    />
                  </div>
                </div>

                <div class="flex flex-col gap-0.5 pt-2.5">
                  <p class="truncate font-track leading-snug text-highlighted group-hover:text-primary transition-colors">
                    {{ artist.artist }}
                  </p>
                  <p class="truncate text-sm text-muted tabular-nums">
                    {{ artist.owned_count }}/{{ artist.track_count }} · {{ artist.album_count }} album{{ artist.album_count === 1 ? '' : 's' }}<template v-if="artist.size_human"> · {{ artist.size_human }}</template>
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div
            v-else-if="data && allVisibleArtists.length > 0"
            ref="listContainerRef"
            :style="{ paddingTop: `${artistWindow.padTop}px`, paddingBottom: `${artistWindow.padBottom}px` }"
          >
            <UTable
              :data="visibleArtists"
              :columns="artistColumns"
              :loading="loading"
              :ui="{ base: 'table-auto md:table-fixed w-full md:min-w-[820px]', tr: 'cursor-pointer hover:bg-elevated/50 transition-colors' }"
              class="rounded-md border border-default overflow-x-auto"
              @select="onArtistRowSelect"
            >
              <template #artist-cell="{ row }">
                <div class="flex items-center gap-3 min-w-0">
                  <div class="size-10 shrink-0 overflow-hidden rounded-sm bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10">
                    <img
                      v-if="row.original.cover && !brokenCovers[row.original.cover]"
                      :src="row.original.cover"
                      :alt="row.original.artist"
                      loading="lazy"
                      class="h-full w-full object-cover"
                      @error="markCoverBroken(row.original.cover)"
                    />
                    <div v-else class="flex h-full w-full items-center justify-center text-muted">
                      <UIcon name="i-material-symbols:person-outline-rounded" class="size-4" />
                    </div>
                  </div>
                  <span class="truncate font-track text-highlighted">{{ row.original.artist }}</span>
                </div>
              </template>

              <template #albums-cell="{ row }">
                <span class="text-sm text-muted tabular-nums whitespace-nowrap">
                  {{ row.original.album_count }} album{{ row.original.album_count === 1 ? '' : 's' }} · {{ row.original.track_count }} track{{ row.original.track_count === 1 ? '' : 's' }}
                </span>
              </template>

              <template #progress-cell="{ row }">
                <div class="flex items-center gap-2.5 whitespace-nowrap">
                  <div class="w-20 h-1.5 overflow-hidden rounded-full bg-muted">
                    <div
                      class="h-full transition-[width] duration-300 ease-out"
                      :class="progressBarClass(row.original.owned_count, row.original.track_count, row.original.active_count, row.original.missing_count)"
                      :style="{ width: `${artistProgressPct(row.original)}%` }"
                    />
                  </div>
                  <span class="text-xs text-muted tabular-nums">
                    {{ row.original.owned_count }}/{{ row.original.track_count }}
                  </span>
                </div>
              </template>

              <template #size_human-cell="{ row }">
                <span class="text-xs text-muted tabular-nums whitespace-nowrap">
                  {{ row.original.size_human || '—' }}
                </span>
              </template>

              <template #actions-cell="{ row }">
                <div class="flex justify-end">
                  <UButton
                    size="md"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:album-outline"
                    @click.stop="openArtistCheck(row.original.artist)"
                  >
                    Releases
                  </UButton>
                </div>
              </template>
            </UTable>
          </div>
        </template>

        <!-- Non-albums view -->
        <template v-else>
          <UEmpty
            v-if="data && allVisibleRows.length === 0 && !loading"
            icon="i-material-symbols:music-note-rounded"
            title="No songs match the current filter"
            description="Try clearing your search or switching filters."
          />

          <div
            v-else-if="data && allVisibleRows.length > 0 && viewMode === 'grid'"
            ref="listContainerRef"
            :style="{ paddingTop: `${rowWindow.padTop}px`, paddingBottom: `${rowWindow.padBottom}px` }"
          >
            <div
              class="grid gap-x-4 gap-y-6"
              :style="{
                '--cover': `${coverSize}px`,
                gridTemplateColumns: 'repeat(auto-fill, minmax(var(--cover, 160px), 1fr))',
              }"
            >
            <div
              v-for="(row, idx) in visibleRows"
              :key="itemKey(row)"
              class="group relative flex flex-col"
            >
              <div class="relative aspect-square w-full overflow-hidden rounded-lg bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:shadow-md group-hover:ring-primary/40">
                <div
                  class="absolute top-2 left-2 z-10 rounded bg-default/90 p-0.5 shadow-xs backdrop-blur-xs transition-opacity"
                  :class="isSelected(row) || selected.length > 0 ? 'opacity-100' : 'opacity-100 md:[@media(hover:hover)]:opacity-0 md:group-hover:opacity-100 focus-within:opacity-100'"
                >
                  <UCheckbox
                    :id="`song-grid-select-${idx}`"
                    :name="`song_grid_select_${idx}`"
                    :model-value="isSelected(row)"
                    :aria-label="`Select ${row.title}`"
                    @update:model-value="toggleSelected(row, $event)"
                  />
                </div>

                <div class="absolute top-2 right-2 z-10 flex size-6 items-center justify-center rounded-full bg-default/90 shadow-xs ring-1 ring-inset ring-black/10 backdrop-blur-xs dark:ring-white/10">
                  <SourceBadge :kind="row.kind" :video-id="row.video_id" />
                </div>

                <RouterLink :to="row.href" class="block h-full w-full">
                  <img
                    v-if="row.cover && !brokenCovers[row.cover]"
                    :src="row.cover"
                    :alt="row.title"
                    loading="lazy"
                    class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.03]"
                    @error="markCoverBroken(row.cover)"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-muted">
                    <UIcon name="i-material-symbols:music-note-rounded" class="size-8" />
                  </div>
                </RouterLink>
              </div>

              <div class="flex flex-1 flex-col gap-0.5 pt-2.5">
                <RouterLink :to="row.href" class="truncate font-track leading-snug text-highlighted hover:text-primary transition-colors">
                  {{ row.title }}
                </RouterLink>
                <button
                  type="button"
                  class="truncate text-left text-sm text-muted hover:text-highlighted hover:underline"
                  :title="`Filter library by ${row.artist}`"
                  @click="filterByArtist(row.artist)"
                >
                  {{ row.artist }}
                </button>
                <div class="mt-auto flex items-center justify-between gap-1 pt-1">
                  <div class="flex items-center gap-1.5 min-w-0">
                    <UTooltip :text="row.label">
                      <span class="inline-block size-2 shrink-0 rounded-full" :class="statusDotClass(row.color)" />
                    </UTooltip>
                    <span class="truncate text-xs text-muted tabular-nums">
                      {{ row.quality || (row.album ? (isSingleAlbum(row) ? 'Single' : row.album) : row.label) }}
                    </span>
                  </div>
                  <div class="flex items-center gap-1 shrink-0">
                    <UTooltip v-if="row.color === 'red' || row.color === 'blue'" :text="`Download ${row.title}`">
                      <UButton
                        size="md"
                        color="primary"
                        variant="soft"
                        icon="i-material-symbols:download-rounded"
                        :aria-label="`Download ${row.title}`"
                        class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
                        :loading="downloadingKey === itemKey(row)"
                        @click="downloadRow(row)"
                      />
                    </UTooltip>
                    <UDropdownMenu :items="rowMenuItems(row)">
                      <UButton
                        size="md"
                        color="neutral"
                        variant="ghost"
                        icon="i-material-symbols:more-horiz"
                        title="Song actions"
                        :aria-label="`Actions for ${row.title}`"
                        class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
                      />
                    </UDropdownMenu>
                  </div>
                </div>
              </div>
            </div>
          </div>
          </div>

          <div
            v-else-if="data && allVisibleRows.length > 0"
            ref="listContainerRef"
            :style="{ paddingTop: `${rowWindow.padTop}px`, paddingBottom: `${rowWindow.padBottom}px` }"
          >
          <UTable
            :data="visibleRows"
            :columns="visibleNonAlbumColumns"
            :loading="loading"
            :ui="{ base: 'table-auto md:table-fixed w-full md:min-w-[1080px]', tr: 'hover:bg-elevated/50 transition-colors' }"
            class="rounded-md border border-default overflow-x-auto"
          >
            <template #select-header>
              <UCheckbox
                id="select-all-songs"
                name="select_all_songs"
                :model-value="allVisibleSelected"
                aria-label="Select all visible songs"
                @update:model-value="toggleAllVisible"
              />
            </template>

            <template #select-cell="{ row }">
              <UCheckbox
                :id="`select-song-${row.index}`"
                :name="`select_song_${row.index}`"
                :model-value="isSelected(row.original)"
                :aria-label="`Select ${row.original.title}`"
                @update:model-value="toggleSelected(row.original, $event)"
              />
            </template>

            <template #song-cell="{ row }">
              <div class="flex items-center gap-3 min-w-0">
                <RouterLink :to="row.original.href" class="size-10 shrink-0 overflow-hidden rounded-sm bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10">
                  <img
                    v-if="row.original.cover && !brokenCovers[row.original.cover]"
                    :src="row.original.cover"
                    :alt="row.original.title"
                    loading="lazy"
                    class="h-full w-full object-cover"
                    @error="markCoverBroken(row.original.cover)"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-muted">
                    <UIcon name="i-material-symbols:music-note-rounded" class="size-4" />
                  </div>
                </RouterLink>
                <div class="min-w-0 flex-1">
                  <RouterLink :to="row.original.href" class="block truncate font-track text-highlighted hover:text-primary transition-colors">
                    {{ row.original.title }}
                  </RouterLink>
                  <button
                    type="button"
                    class="block max-w-full truncate text-left text-sm text-muted hover:text-highlighted hover:underline"
                    :title="`Filter library by ${row.original.artist}`"
                    @click="filterByArtist(row.original.artist)"
                  >
                    {{ row.original.artist }}
                  </button>
                </div>
              </div>
            </template>

            <template #album-cell="{ row }">
              <span
                v-if="row.original.album"
                class="block max-w-full truncate text-xs text-muted"
                :title="row.original.album"
              >
                {{ isSingleAlbum(row.original) ? 'Single' : row.original.album }}
              </span>
              <span v-else class="text-[13px] text-muted">No album</span>
            </template>

            <template #quality-cell="{ row }">
              <span class="text-xs text-muted tabular-nums whitespace-nowrap">
                {{ row.original.quality || '—' }}
              </span>
            </template>

            <template #size_human-cell="{ row }">
              <span class="text-xs text-muted tabular-nums whitespace-nowrap">
                {{ row.original.size_human || '—' }}
              </span>
            </template>

            <template #source-cell="{ row }">
              <SourceBadge :kind="row.original.kind" :video-id="row.original.video_id" />
            </template>

            <template #status-cell="{ row }">
              <StatusDot :tone="statusBadgeColor(row.original.color)" :label="row.original.label" />
            </template>

            <template #actions-cell="{ row }">
              <div class="flex justify-end items-center gap-1">
                <UButton
                  v-if="row.original.color === 'red' || row.original.color === 'blue'"
                  size="md"
                  color="primary"
                  variant="soft"
                  :loading="downloadingKey === itemKey(row.original)"
                  @click="downloadRow(row.original)"
                >
                  Download
                </UButton>
                <UDropdownMenu :items="rowMenuItems(row.original)">
                  <UButton
                    size="md"
                    color="neutral"
                    variant="ghost"
                    icon="i-material-symbols:more-horiz"
                    aria-label="Song actions"
                  />
                </UDropdownMenu>
              </div>
            </template>
          </UTable>
          </div>
        </template>

        <Transition name="keo-bar">
          <div
            v-if="libraryView === 'albums' && selectedAlbums.length > 0"
            class="sticky bottom-3 z-20 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-primary/30 bg-default/95 px-4 py-3 shadow-xl backdrop-blur-md"
          >
            <span class="text-sm font-medium tabular-nums">{{ selectedAlbums.length }} album(s) selected</span>
            <div class="flex flex-wrap items-center gap-2">
              <UButton size="lg" variant="ghost" color="neutral" @click="selectedAlbums = []">
                Clear
              </UButton>
              <UButton
                size="lg"
                color="primary"
                :loading="busy === 'bulk-album-redownload'"
                @click="runBulkAlbums('redownload')"
              >
                Download missing
              </UButton>
              <UButton
                size="lg"
                color="neutral"
                variant="outline"
                :loading="busy === 'bulk-album-sync'"
                @click="runBulkAlbums('sync')"
              >
                Sync from Deezer
              </UButton>
              <UButton
                size="lg"
                color="error"
                variant="outline"
                :disabled="busy === 'bulk-album-delete'"
                @click="confirmBulkAlbumDeleteOpen = true"
              >
                Delete selected
              </UButton>
            </div>
          </div>
        </Transition>

        <Transition name="keo-bar">
          <div
            v-if="selected.length > 0"
            class="sticky bottom-3 z-20 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-primary/30 bg-default/95 px-4 py-3 shadow-xl backdrop-blur-md"
          >
            <span class="text-sm font-medium tabular-nums">{{ selected.length }} selected</span>
            <div class="flex flex-wrap items-center gap-2">
              <UButton size="lg" variant="ghost" color="neutral" @click="selected = []">
                Clear
              </UButton>
              <UButton
                size="lg"
                color="primary"
                :loading="busy === 'bulk-redownload'"
                @click="runBulk('redownload')"
              >
                Re-download selected
              </UButton>
              <UButton
                size="lg"
                color="error"
                variant="outline"
                :disabled="busy === 'bulk-delete'"
                @click="confirmBulkDeleteOpen = true"
              >
                Delete selected
              </UButton>
            </div>
          </div>
        </Transition>

        <div
          class="flex flex-wrap items-center justify-between gap-x-6 gap-y-2 border-t border-default pt-3 pr-14 pb-2 text-xs text-muted"
          :class="{ 'lg:hidden': !data?.stats }"
        >
          <div class="flex flex-wrap items-center gap-4 lg:hidden">
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-success" />
              On disk
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-info" />
              Bookmarked
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-error" />
              Missing
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="status-dot inline-block size-2 rounded-full bg-warning" />
              Queued or running
            </span>
          </div>
          <span v-if="data?.stats" class="tabular-nums">{{ data.stats }}</span>
        </div>

        <!-- Bulk Delete Confirmation Modal (Songs) -->
        <UModal
          v-model:open="confirmBulkDeleteOpen"
          title="Delete selected songs?"
          :description="`This will remove ${selected.length} selected item(s) from disk (moved to Trash when enabled).`"
        >
          <template #footer="{ close }">
            <div class="flex justify-end gap-2 w-full">
              <UButton color="neutral" variant="ghost" :disabled="busy === 'bulk-delete'" @click="close">
                Cancel
              </UButton>
              <UButton color="error" :loading="busy === 'bulk-delete'" @click="runBulk('delete')">
                Delete {{ selected.length }} item(s)
              </UButton>
            </div>
          </template>
        </UModal>

        <!-- Bulk Delete Confirmation Modal (Albums) -->
        <UModal
          v-model:open="confirmBulkAlbumDeleteOpen"
          title="Delete selected albums?"
          :description="`This will remove ${selectedAlbumTrackCount} track(s) across ${selectedAlbums.length} selected album(s) from disk and library.`"
        >
          <template #footer="{ close }">
            <div class="flex justify-end gap-2 w-full">
              <UButton color="neutral" variant="ghost" :disabled="busy === 'bulk-album-delete'" @click="close">
                Cancel
              </UButton>
              <UButton color="error" :loading="busy === 'bulk-album-delete'" @click="runBulkAlbums('delete')">
                Delete {{ selectedAlbums.length }} album(s)
              </UButton>
            </div>
          </template>
        </UModal>

        <!-- Organize / Slideover Track Delete Confirmation Modal -->
        <UModal
          v-model:open="confirmPendingActionOpen"
          :title="
            pendingAction?.type === 'organize'
              ? 'Organize entire library?'
              : pendingAction?.scope === 'file'
                ? 'Move audio file to Trash?'
                : 'Remove track from library?'
          "
          :description="
            pendingAction?.type === 'organize'
              ? 'Renames and moves audio files (and .lrc sidecars) on disk to match your output template.'
              : pendingAction
                ? pendingAction.scope === 'file'
                  ? `Moves ${pendingAction.row.title} by ${pendingAction.row.artist} to Trash while keeping the song tracked as missing.`
                  : `Deletes ${pendingAction.row.title} by ${pendingAction.row.artist} (file moved to Trash) and removes it from your library.`
                : ''
          "
        >
          <template #footer="{ close }">
            <div class="flex flex-wrap items-center justify-between gap-2 w-full">
              <UButton
                v-if="pendingAction?.type === 'organize'"
                to="/library/organize/preview"
                color="neutral"
                variant="outline"
                :disabled="busy === 'organize'"
                @click="close"
              >
                Preview rename
              </UButton>
              <span v-else />
              <div class="flex items-center gap-2">
                <UButton
                  color="neutral"
                  variant="ghost"
                  :disabled="busy === 'organize' || deletingTrackKey !== ''"
                  @click="close"
                >
                  Cancel
                </UButton>
                <UButton
                  :color="pendingAction?.type === 'organize' ? 'primary' : 'error'"
                  :loading="busy === 'organize' || deletingTrackKey !== ''"
                  @click="confirmPendingLibraryAction"
                >
                  {{
                    pendingAction?.type === 'organize'
                      ? 'Organize library'
                      : pendingAction?.scope === 'file'
                        ? 'Remove file'
                        : 'Remove from library'
                  }}
                </UButton>
              </div>
            </div>
          </template>
        </UModal>

        <!-- Album Detail Slideover -->
        <AlbumDetailSlideover
          v-model:open="albumDetailOpen"
          :title="selectedAlbum?.album ?? 'Album'"
          :artist="selectedAlbum?.artist ?? ''"
          :cover-url="selectedAlbum ? albumCoverSrc(selectedAlbum) : ''"
          :subtitle="selectedAlbum ? `${selectedAlbum.owned_count} of ${selectedAlbum.track_count} on disk · ${formatAlbumType(selectedAlbum.album_type)}` : ''"
          :progress-pct="selectedAlbum ? albumProgressPct(selectedAlbum) : undefined"
          :complete="selectedAlbum ? selectedAlbum.owned_count === selectedAlbum.track_count : false"
          :tracks="selectedAlbumTracks"
        >
          <template #artist>
            <button
              v-if="selectedAlbum"
              type="button"
              class="text-left text-sm text-muted hover:text-highlighted hover:underline truncate"
              @click="filterByArtist(selectedAlbum.artist)"
            >
              {{ selectedAlbum.artist }}
            </button>
          </template>

          <template #header-action>
            <UButton
              v-if="selectedAlbum && selectedAlbum.missing_count > 0"
              size="md"
              color="primary"
              icon="i-material-symbols:download-rounded"
              :loading="downloadingAlbumMissing"
              @click="downloadAlbumMissing(selectedAlbum)"
            >
              Download missing ({{ selectedAlbum.missing_count }})
            </UButton>
            <UButton
              v-if="selectedAlbum"
              size="lg"
              color="neutral"
              variant="outline"
              icon="i-material-symbols:refresh-rounded"
              :loading="syncingAlbum"
              @click="syncAlbumFromDeezer(selectedAlbum)"
            >
              Sync from Deezer
            </UButton>
          </template>

          <template #track-actions="{ track }">
            <UTooltip v-if="(track as typeof selectedAlbumTracks[number]).raw.color === 'green'" :text="playingTrackKey === track.key ? 'Pause' : 'Play'">
              <UButton
                size="md"
                :color="playingTrackKey === track.key ? 'primary' : 'neutral'"
                :variant="playingTrackKey === track.key ? 'soft' : 'ghost'"
                :icon="playingTrackKey === track.key ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
                :aria-label="playingTrackKey === track.key ? `Pause ${track.title}` : `Play ${track.title}`"
                class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
                @click="toggleSlideoverTrackPlay((track as typeof selectedAlbumTracks[number]).raw)"
              />
            </UTooltip>
            <UBadge
              v-if="(track as typeof selectedAlbumTracks[number]).raw.color !== 'green'"
              :color="statusBadgeColor((track as typeof selectedAlbumTracks[number]).raw.color)"
              variant="soft"
            >
              {{ (track as typeof selectedAlbumTracks[number]).raw.label }}
            </UBadge>
            <UButton
              v-if="(track as typeof selectedAlbumTracks[number]).raw.color === 'red' || (track as typeof selectedAlbumTracks[number]).raw.color === 'blue'"
              size="md"
              color="primary"
              variant="soft"
              :loading="downloadingAlbumTrackKey === track.key"
              @click="downloadAlbumTrack((track as typeof selectedAlbumTracks[number]).raw)"
            >
              Download
            </UButton>
            <UDropdownMenu
              v-if="(track as typeof selectedAlbumTracks[number]).raw.color !== 'yellow'"
              :items="slideoverTrackMenuItems((track as typeof selectedAlbumTracks[number]).raw)"
            >
              <UButton
                size="md"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:more-horiz"
                title="Track actions"
                :aria-label="`Actions for ${track.title}`"
                :loading="deletingTrackKey === track.key"
                class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
              />
            </UDropdownMenu>
          </template>
        </AlbumDetailSlideover>

        <!-- Artist Check Slideover -->
        <USlideover
          v-model:open="artistCheckOpen"
          side="right"
          :title="artistCheckData ? `${artistCheckData.artist} (${artistCheckData.source === 'ytm' ? 'YouTube Music' : 'Deezer'})` : `Checking ${artistCheckQuery}`"
          :ui="{ content: 'sm:max-w-xl' }"
        >
          <template #body>
            <div class="flex flex-col gap-3">
              <UAlert v-if="artistCheckError" color="error" variant="soft" :description="artistCheckError" />
              <div v-else-if="artistCheckLoading" class="space-y-2 py-2">
                <USkeleton v-for="n in 6" :key="n" class="h-12 w-full rounded-md" />
              </div>
              <UEmpty
                v-else-if="artistCheckData && !artistCheckData.found"
                icon="i-material-symbols:person-off-outline-rounded"
                :title="`Artist &quot;${artistCheckData.artist}&quot; was not found`"
                variant="subtle"
              />
              <template v-else-if="artistCheckData && artistCheckData.source !== 'ytm'">
                <p class="text-xs text-muted tabular-nums">
                  {{ artistCheckData.total }} releases on Deezer
                </p>
                <UEmpty
                  v-if="artistCheckData.release_groups.length === 0"
                  icon="i-material-symbols:album-outline"
                  title="No release groups found"
                  variant="subtle"
                />
                <div v-else class="divide-y divide-default rounded-lg border border-default">
                  <div
                    v-for="rg in artistCheckData.release_groups"
                    :key="rg.rg_id"
                    class="flex flex-col"
                  >
                    <div class="flex items-center justify-between gap-3 px-3 py-2.5 text-sm">
                      <div class="flex items-center gap-3 min-w-0 flex-1">
                        <div class="size-10 shrink-0 overflow-hidden rounded bg-muted">
                          <img
                            v-if="rg.cover_url && !brokenCovers[rg.cover_url]"
                            :src="rg.cover_url"
                            :alt="rg.title"
                            loading="lazy"
                            class="h-full w-full object-cover"
                            @error="markCoverBroken(rg.cover_url)"
                          />
                          <div v-else class="flex h-full w-full items-center justify-center text-muted">
                            <UIcon name="i-material-symbols:album-outline" class="size-4" />
                          </div>
                        </div>
                        <div class="min-w-0 flex-1">
                          <p class="truncate font-track">{{ rg.title }}</p>
                          <p class="truncate text-xs text-muted tabular-nums">
                            {{ rg.primary_type || 'Release' }}
                            <template v-if="rg.first_release_date"> · {{ rg.first_release_date.slice(0, 4) }}</template>
                          </p>
                        </div>
                      </div>
                      <div class="flex items-center gap-1.5 shrink-0">
                        <UBadge
                          v-if="rg.in_library || addedRg[rg.rg_id]"
                          color="success"
                          variant="soft"
                        >
                          {{ rgTracks[rg.rg_id]?.length && rgTracks[rg.rg_id].every((t) => t.owned) ? 'Owned' : 'In library' }}
                        </UBadge>
                        <UButton
                          v-else
                          size="md"
                          color="primary"
                          variant="soft"
                          :disabled="addingRg[rg.rg_id]"
                          :loading="addingRg[rg.rg_id]"
                          @click="addReleaseGroupToLibrary(rg)"
                        >
                          {{ rg.primary_type?.toLowerCase() === 'single' ? 'Add single' : rg.primary_type?.toLowerCase() === 'ep' ? 'Add EP' : 'Add album' }}
                        </UButton>
                        <UButton
                          size="md"
                          color="neutral"
                          variant="ghost"
                          :icon="expandedRgIds[rg.rg_id] ? 'i-material-symbols:keyboard-arrow-up-rounded' : 'i-material-symbols:keyboard-arrow-down-rounded'"
                          @click="toggleReleaseGroup(rg)"
                        >
                          Tracks
                        </UButton>
                      </div>
                    </div>

                    <div
                      v-if="expandedRgIds[rg.rg_id]"
                      class="border-t border-default bg-elevated/30 px-3 py-2"
                    >
                      <UAlert v-if="rgErrors[rg.rg_id]" color="error" variant="soft" :description="rgErrors[rg.rg_id]" />
                      <div v-else-if="rgLoading[rg.rg_id]" class="space-y-1.5 py-1">
                        <USkeleton v-for="n in 3" :key="n" class="h-6 w-full" />
                      </div>
                      <p v-else-if="!rgTracks[rg.rg_id]?.length" class="py-2 text-xs text-muted">
                        No tracks found.
                      </p>
                      <div v-else class="divide-y divide-default">
                        <div
                          v-for="track in rgTracks[rg.rg_id]"
                          :key="track.recording_id || `${track.track_number}-${track.title}`"
                          class="flex items-center justify-between gap-2 py-1.5 text-xs"
                        >
                          <div class="min-w-0 flex-1">
                            <p class="truncate">
                              <span v-if="track.track_number" class="mr-1 text-muted tabular-nums">{{ track.track_number }}.</span>
                              <span class="font-track">{{ track.title }}</span>
                            </p>
                          </div>
                          <div class="flex items-center gap-1.5 shrink-0">
                            <UBadge v-if="track.owned" color="success" variant="soft">
                              Owned
                            </UBadge>
                            <UBadge v-else-if="track.active" color="warning" variant="soft">
                              Queued
                            </UBadge>
                            <template v-else>
                              <UButton
                                size="md"
                                color="neutral"
                                variant="outline"
                                :disabled="addedRgTracks[track.recording_id || track.title] || addingRgTrack === (track.recording_id || track.title)"
                                :loading="addingRgTrack === (track.recording_id || track.title)"
                                @click="addRgTrackToLibrary(rg, track)"
                              >
                                {{ addedRgTracks[track.recording_id || track.title] ? 'Added' : 'Add' }}
                              </UButton>
                              <UButton
                                size="md"
                                color="primary"
                                variant="soft"
                                :loading="queueingRgTrack === (track.recording_id || track.title)"
                                @click="queueRgTrack(track)"
                              >
                                Queue
                              </UButton>
                            </template>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </template>
              <template v-else-if="artistCheckData">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <p class="text-xs text-muted tabular-nums">
                    {{ artistCheckData.owned_count ?? 0 }} owned · {{ artistCheckData.missing_count ?? 0 }} missing ({{ artistCheckData.total }} total)
                  </p>
                  <UFieldGroup size="md">
                    <UButton
                      :color="artistCheckFilter === 'all' ? 'primary' : 'neutral'"
                      :variant="artistCheckFilter === 'all' ? 'solid' : 'outline'"
                      @click="artistCheckFilter = 'all'"
                    >
                      All ({{ artistCheckData.total }})
                    </UButton>
                    <UButton
                      :color="artistCheckFilter === 'missing' ? 'primary' : 'neutral'"
                      :variant="artistCheckFilter === 'missing' ? 'solid' : 'outline'"
                      @click="artistCheckFilter = 'missing'"
                    >
                      Missing ({{ artistCheckData.missing_count ?? 0 }})
                    </UButton>
                    <UButton
                      :color="artistCheckFilter === 'owned' ? 'primary' : 'neutral'"
                      :variant="artistCheckFilter === 'owned' ? 'solid' : 'outline'"
                      @click="artistCheckFilter = 'owned'"
                    >
                      Owned ({{ artistCheckData.owned_count ?? 0 }})
                    </UButton>
                  </UFieldGroup>
                </div>

                <div class="divide-y divide-default rounded-lg border border-default">
                  <div
                    v-if="filteredArtistTracks.length === 0"
                    class="py-6 text-center text-sm text-muted"
                  >
                    No tracks in this filter.
                  </div>
                  <div
                    v-for="track in filteredArtistTracks"
                    :key="track.video_id"
                    class="flex items-center justify-between gap-3 px-3 py-2 text-sm"
                  >
                    <div class="min-w-0 flex-1">
                      <p class="truncate font-track">{{ track.title }}</p>
                      <p class="truncate text-xs text-muted">
                        {{ track.artists }} ·
                        <span v-if="track.in_album">Album: {{ track.album }}</span>
                        <span v-else class="italic">No album / single</span>
                      </p>
                    </div>
                    <UBadge v-if="track.owned" color="success" variant="soft">
                      Owned
                    </UBadge>
                    <UBadge v-else-if="track.active" color="warning" variant="soft">
                      Queued
                    </UBadge>
                    <UButton
                      v-else
                      size="md"
                      color="primary"
                      variant="soft"
                      :loading="queueingVideoId === track.video_id"
                      @click="queueArtistTrack(track)"
                    >
                      Queue
                    </UButton>
                  </div>
                </div>
              </template>
            </div>
          </template>
        </USlideover>
      </div>
    </template>
  </UDashboardPanel>
</template>
