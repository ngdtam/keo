<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { apiGet, apiPostForm, apiPostJson } from '../api'

interface LibraryRow {
  href: string
  color: 'green' | 'red' | 'yellow'
  label: string
  artist: string
  title: string
  album: string
  mb_release_group_id: string
  cover_url: string
  album_type: string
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
  mb_release_group_id: string
  album_type: string
  cover: string
  cover_url: string
  track_count: number
  owned_count: number
  active_count: number
  missing_count: number
  tracks: LibraryRow[]
}

interface LibraryResponse {
  rows: LibraryRow[]
  non_album_rows: LibraryRow[]
  albums: LibraryAlbum[]
  filter: string
  q: string
  sort: string
  artist: string
  view: string
  stats: string
  total_count: number
  missing_count: number
  upgradable_count: number
  unmatched_count: number
  in_album_count: number
  no_album_count: number
  albums_count: number
  non_album_count: number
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
}

interface ReleaseGroupTrack {
  recording_id: string
  title: string
  artist: string
  album: string
  rg_id: string
  album_type: string
  track_number: number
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
const DEFAULT_COVER_SIZE = 160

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
const brokenCovers = reactive<Record<string, boolean>>({})

const libraryView = ref<'albums' | 'non-albums'>(
  route.query.view === 'non-albums' ? 'non-albums' : 'albums',
)
const filter = ref(typeof route.query.filter === 'string' ? route.query.filter : 'all')
const search = ref(typeof route.query.q === 'string' ? route.query.q : '')
const sort = ref(typeof route.query.sort === 'string' ? route.query.sort : 'artist')
const artistFilter = ref(typeof route.query.artist === 'string' ? route.query.artist : '')
const coverSize = ref(readStoredCoverSize())
const viewMode = ref<'grid' | 'list'>(localStorage.getItem(VIEW_MODE_KEY) === 'list' ? 'list' : 'grid')
const checkingAlbumKey = ref('')

const selectedAlbumKey = ref('')
const downloadingAlbumMissing = ref(false)
const downloadingAlbumTrackKey = ref('')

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
]

const filterButtons = computed(() => [
  { id: 'all', label: `All (${data.value?.total_count ?? 0})` },
  { id: 'missing', label: `Missing (${data.value?.missing_count ?? 0})` },
  { id: 'upgradable', label: `Upgradable (${data.value?.upgradable_count ?? 0})` },
  { id: 'unmatched', label: `Unmatched (${data.value?.unmatched_count ?? 0})` },
])

const visibleAlbums = computed(() => data.value?.albums ?? [])
const visibleRows = computed(() => data.value?.non_album_rows ?? data.value?.rows ?? [])

const selectedAlbum = computed(
  () => visibleAlbums.value.find((a) => a.key === selectedAlbumKey.value) ?? null,
)
const albumDetailOpen = computed({
  get: () => selectedAlbum.value !== null,
  set: (open: boolean) => {
    if (!open) selectedAlbumKey.value = ''
  },
})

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
  const rows = visibleRows.value
  if (rows.length === 0) return false
  const count = rows.filter((r) => selected.value.includes(itemKey(r))).length
  if (count === 0) return false
  return count === rows.length ? true : 'indeterminate'
})

function toggleAllVisible(checked: boolean | 'indeterminate') {
  const rows = visibleRows.value
  const keys = rows.map(itemKey)
  if (checked === true) {
    selected.value = Array.from(new Set([...selected.value, ...keys]))
  } else {
    const keySet = new Set(keys)
    selected.value = selected.value.filter((k) => !keySet.has(k))
  }
}

function statusStripClass(color: LibraryRow['color']): string {
  if (color === 'green') return 'bg-success'
  if (color === 'yellow') return 'bg-warning'
  if (color === 'blue') return 'bg-info'
  return 'bg-error'
}

function isSingleAlbum(row: LibraryRow): boolean {
  return (
    row.album_type === 'single' ||
    (!!row.album && row.album.trim().toLowerCase() === row.title.trim().toLowerCase())
  )
}

function sourceMeta(kind: LibraryRow['kind']): { label: string; color: 'success' | 'error' | 'neutral' } {
  if (kind === 'spotify') return { label: 'Spotify', color: 'success' }
  if (kind === 'video') return { label: 'YouTube', color: 'error' }
  return { label: 'Local', color: 'neutral' }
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

async function loadLibrary() {
  loading.value = true
  error.value = ''
  try {
    const params = new URLSearchParams()
    if (filter.value && filter.value !== 'all') params.set('filter', filter.value)
    if (search.value.trim()) params.set('q', search.value.trim())
    if (sort.value && sort.value !== 'artist') params.set('sort', sort.value)
    if (artistFilter.value.trim()) params.set('artist', artistFilter.value.trim())
    if (libraryView.value === 'non-albums') params.set('view', 'non-albums')
    const qs = params.toString()
    data.value = await apiGet<LibraryResponse>(`/api/library${qs ? `?${qs}` : ''}`)
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load library'
  } finally {
    loading.value = false
  }
}

async function syncQueryAndReload() {
  const query: Record<string, string> = {}
  if (libraryView.value === 'non-albums') query.view = 'non-albums'
  if (filter.value && filter.value !== 'all') query.filter = filter.value
  if (search.value.trim()) query.q = search.value.trim()
  if (sort.value && sort.value !== 'artist') query.sort = sort.value
  if (artistFilter.value.trim()) query.artist = artistFilter.value.trim()
  await router.replace({ query })
  await loadLibrary()
}

function setLibraryView(next: 'albums' | 'non-albums') {
  if (libraryView.value === next) return
  libraryView.value = next
  selected.value = []
  void syncQueryAndReload()
}

function primaryArtistName(artist: string): string {
  const first = artist.split(',')[0]?.trim()
  return first || artist.trim()
}

function filterByArtist(artist: string) {
  artistFilter.value = primaryArtistName(artist)
  void syncQueryAndReload()
}

function clearArtistFilter() {
  artistFilter.value = ''
  void syncQueryAndReload()
}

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
      mb_release_group_id: track.rg_id || rg.rg_id,
      cover_url: track.cover_url || rg.cover_url,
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
    toast.add({ title: `Queued ${track.title}`, color: 'success' })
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
    toast.add({ title: `Queued ${track.title}`, color: 'success' })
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
    toast.add({ title: `Queued ${row.title}`, color: 'success' })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to queue track')
  } finally {
    downloadingAlbumTrackKey.value = ''
  }
}

async function downloadAlbumMissing(album: LibraryAlbum) {
  const missing = album.tracks.filter((t) => t.color === 'red' || t.color === 'blue')
  if (missing.length === 0) return
  downloadingAlbumMissing.value = true
  let queuedCount = 0
  try {
    for (const track of missing) {
      await apiPostJson('/api/downloads', {
        video_id: track.video_id || undefined,
        spotify_id: track.spotify_id || undefined,
        title: track.title,
        artists: track.artist ? [track.artist] : [],
        allow_missing: true,
      })
      queuedCount += 1
    }
    toast.add({ title: `Queued ${missing.length} missing tracks`, color: 'success' })
  } catch (err) {
    showError(err, 'Failed to queue missing tracks')
  } finally {
    if (queuedCount > 0) {
      await loadLibrary()
    }
    downloadingAlbumMissing.value = false
  }
}

function setFilter(next: string) {
  filter.value = next
  void syncQueryAndReload()
}

let searchTimer: ReturnType<typeof setTimeout> | undefined
function onSearchInput() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    void syncQueryAndReload()
  }, 250)
}

function onSortChange() {
  void syncQueryAndReload()
}

async function runAction(key: string, url: string, successTitle: string) {
  busy.value = key
  try {
    await apiPostForm(url)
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
    toast.add({ title: `Queued ${row.title}`, color: 'success' })
    await loadLibrary()
  } catch (err) {
    showError(err, 'Failed to queue download')
  } finally {
    downloadingKey.value = ''
  }
}

async function runBulk(action: 'redownload' | 'delete') {
  if (selected.value.length === 0) return
  busy.value = `bulk-${action}`
  try {
    await apiPostForm('/library/bulk', {
      action,
      items: selected.value,
    })
    toast.add({
      title: action === 'redownload' ? 'Queued selected items' : 'Deleted selected items',
      color: 'success',
    })
    selected.value = []
    await loadLibrary()
  } catch (err) {
    showError(err, 'Bulk action failed')
  } finally {
    busy.value = ''
  }
}

onMounted(loadLibrary)
</script>

<template>
  <UDashboardPanel id="library">
    <template #header>
      <UDashboardNavbar title="Library">
        <template #trailing>
          <UBadge v-if="data?.stats" color="neutral" variant="subtle">
            {{ data.stats }}
          </UBadge>
        </template>

        <template #right>
          <div class="flex flex-wrap items-center gap-2">
            <UButton
              size="sm"
              variant="outline"
              color="neutral"
              icon="i-lucide-refresh-cw"
              :loading="busy === 'rescan'"
              @click="runAction('rescan', '/library/rescan', 'Library rescanned')"
            >
              Rescan
            </UButton>
            <UButton
              size="sm"
              variant="outline"
              color="neutral"
              icon="i-lucide-folder-pen"
              to="/library/organize/preview"
            >
              Preview rename
            </UButton>
            <UButton
              size="sm"
              variant="outline"
              color="neutral"
              icon="i-lucide-folder-sync"
              :loading="busy === 'organize'"
              @click="runAction('organize', '/library/organize', 'Library organized')"
            >
              Organize
            </UButton>
            <UButton
              size="sm"
              variant="outline"
              color="neutral"
              icon="i-lucide-trash-2"
              to="/library/trash"
            >
              Trash
            </UButton>
            <UButton
              v-if="data && data.missing_count > 0"
              size="sm"
              color="primary"
              icon="i-lucide-download"
              :loading="busy === 'redownload-missing'"
              @click="runAction('redownload-missing', '/library/redownload-missing', 'Queued missing downloads')"
            >
              Re-download missing
            </UButton>
            <UButton
              v-if="data && data.upgradable_count > 0"
              size="sm"
              color="primary"
              variant="soft"
              icon="i-lucide-arrow-up-circle"
              :loading="busy === 'upgrade-all'"
              @click="runAction('upgrade-all', '/library/upgrade-all', 'Queued upgrades')"
            >
              Upgrade all
            </UButton>
          </div>
        </template>
      </UDashboardNavbar>

      <UDashboardToolbar>
        <template #left>
          <div class="flex flex-wrap items-center gap-2">
            <UFieldGroup size="sm">
              <UButton
                :color="libraryView === 'albums' ? 'primary' : 'neutral'"
                :variant="libraryView === 'albums' ? 'solid' : 'outline'"
                icon="i-lucide-disc-3"
                @click="setLibraryView('albums')"
              >
                Albums ({{ data?.albums_count ?? 0 }})
              </UButton>
              <UButton
                :color="libraryView === 'non-albums' ? 'primary' : 'neutral'"
                :variant="libraryView === 'non-albums' ? 'solid' : 'outline'"
                icon="i-lucide-music"
                @click="setLibraryView('non-albums')"
              >
                Non-albums ({{ data?.non_album_count ?? 0 }})
              </UButton>
            </UFieldGroup>

            <UFieldGroup size="sm">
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
        </template>

        <template #right>
          <div class="flex flex-wrap items-center gap-3">
            <UInput
              v-model="search"
              placeholder="Search artist, title, or album..."
              icon="i-lucide-search"
              size="sm"
              @update:model-value="onSearchInput"
            />
            <USelect
              v-model="sort"
              :items="sortItems"
              size="sm"
              class="w-28"
              @update:model-value="onSortChange"
            />
            <div v-if="viewMode === 'grid'" class="flex items-center gap-2 w-28" title="Cover size">
              <UIcon name="i-lucide-grid-2x2" class="size-4 text-muted shrink-0" />
              <USlider v-model="coverSize" :min="96" :max="320" :step="8" size="sm" />
            </div>
            <UFieldGroup size="sm">
              <UButton
                icon="i-lucide-layout-grid"
                aria-label="Grid view"
                :color="viewMode === 'grid' ? 'primary' : 'neutral'"
                :variant="viewMode === 'grid' ? 'solid' : 'outline'"
                @click="viewMode = 'grid'"
              >
                Grid
              </UButton>
              <UButton
                icon="i-lucide-list"
                aria-label="List view"
                :color="viewMode === 'list' ? 'primary' : 'neutral'"
                :variant="viewMode === 'list' ? 'solid' : 'outline'"
                @click="viewMode = 'list'"
              >
                List
              </UButton>
            </UFieldGroup>
          </div>
        </template>
      </UDashboardToolbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-4">
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />

        <div
          v-if="artistFilter"
          class="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-default bg-elevated/50 px-3 py-2 text-sm"
        >
          <div class="flex items-center gap-2">
            <UIcon name="i-lucide-user" class="size-4 text-primary" />
            <span>Artist: <strong>{{ artistFilter }}</strong></span>
          </div>
          <div class="flex items-center gap-2">
            <UButton
              size="xs"
              color="primary"
              variant="soft"
              icon="i-lucide-disc-3"
              @click="openArtistCheck(artistFilter)"
            >
              Check artist releases
            </UButton>
            <UButton
              size="xs"
              color="neutral"
              variant="ghost"
              icon="i-lucide-x"
              @click="clearArtistFilter"
            >
              Clear
            </UButton>
          </div>
        </div>

        <!-- Albums view -->
        <template v-if="libraryView === 'albums'">
          <div
            v-if="data && visibleAlbums.length === 0 && !loading"
            class="py-12 text-center text-sm text-muted"
          >
            No albums match the current filter.
            <UButton
              v-if="data.non_album_count > 0"
              size="xs"
              variant="link"
              @click="setLibraryView('non-albums')"
            >
              View Non-albums ({{ data.non_album_count }})
            </UButton>
          </div>

          <div
            v-if="data && visibleAlbums.length > 0 && viewMode === 'grid'"
            class="grid gap-4"
            :style="{
              '--cover': `${coverSize}px`,
              gridTemplateColumns: 'repeat(auto-fill, minmax(var(--cover, 160px), 1fr))',
            }"
          >
            <div
              v-for="album in visibleAlbums"
              :key="album.key"
              class="group relative flex cursor-pointer flex-col overflow-hidden rounded-lg border border-default bg-elevated/40 transition-colors hover:border-primary/50"
              @click="selectedAlbumKey = album.key"
            >
              <div class="absolute top-2 right-2 z-10">
                <UBadge
                  :color="album.owned_count === album.track_count ? 'success' : album.active_count > 0 ? 'warning' : 'neutral'"
                  variant="subtle"
                  size="xs"
                  class="bg-default/85 backdrop-blur-xs"
                >
                  {{ album.owned_count }} / {{ album.track_count }}
                </UBadge>
              </div>

              <div class="aspect-square w-full overflow-hidden bg-muted">
                <img
                  v-if="albumCoverSrc(album) && !brokenCovers[albumCoverSrc(album)]"
                  :src="albumCoverSrc(album)"
                  :alt="album.album"
                  loading="lazy"
                  class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.02]"
                  @error="markCoverBroken(albumCoverSrc(album))"
                />
                <div v-else class="flex h-full w-full items-center justify-center text-muted">
                  <UIcon name="i-lucide-disc-3" class="size-10" />
                </div>
              </div>

              <div class="flex flex-1 flex-col gap-1 p-2.5">
                <p class="truncate text-sm font-medium">{{ album.album }}</p>
                <button
                  type="button"
                  class="truncate text-left text-xs text-muted hover:text-highlighted hover:underline"
                  :title="`Filter library by ${album.artist}`"
                  @click.stop="filterByArtist(album.artist)"
                >
                  {{ album.artist }}
                </button>
                <p class="truncate text-[11px] text-muted capitalize">
                  {{ album.album_type || 'Album' }} · {{ album.track_count }} tracks
                </p>
              </div>
            </div>
          </div>

          <div
            v-else-if="data && visibleAlbums.length > 0"
            class="overflow-x-auto rounded-lg border border-default"
          >
            <table class="w-full text-left text-sm">
              <thead class="border-b border-default bg-elevated/60 text-xs text-muted">
                <tr>
                  <th class="px-3 py-2.5 font-medium">Album</th>
                  <th class="hidden sm:table-cell px-3 py-2.5 font-medium">Type</th>
                  <th class="px-3 py-2.5 font-medium">Owned</th>
                  <th class="w-28 px-3 py-2.5 text-right font-medium" />
                </tr>
              </thead>
              <tbody class="divide-y divide-default">
                <tr
                  v-for="album in visibleAlbums"
                  :key="album.key"
                  class="cursor-pointer hover:bg-elevated/40"
                  @click="selectedAlbumKey = album.key"
                >
                  <td class="px-3 py-2 max-w-0 w-full">
                    <div class="flex items-center gap-3 min-w-0">
                      <div class="size-10 shrink-0 overflow-hidden rounded bg-muted">
                        <img
                          v-if="albumCoverSrc(album) && !brokenCovers[albumCoverSrc(album)]"
                          :src="albumCoverSrc(album)"
                          :alt="album.album"
                          loading="lazy"
                          class="h-full w-full object-cover"
                          @error="markCoverBroken(albumCoverSrc(album))"
                        />
                        <div v-else class="flex h-full w-full items-center justify-center text-muted">
                          <UIcon name="i-lucide-disc-3" class="size-4" />
                        </div>
                      </div>
                      <div class="min-w-0 flex-1">
                        <p class="truncate font-medium">{{ album.album }}</p>
                        <button
                          type="button"
                          class="block max-w-full truncate text-left text-xs text-muted hover:text-highlighted hover:underline"
                          @click.stop="filterByArtist(album.artist)"
                        >
                          {{ album.artist }}
                        </button>
                      </div>
                    </div>
                  </td>
                  <td class="hidden sm:table-cell px-3 py-2 text-xs text-muted capitalize whitespace-nowrap">
                    {{ album.album_type || 'album' }}
                  </td>
                  <td class="px-3 py-2 whitespace-nowrap">
                    <UBadge
                      :color="album.owned_count === album.track_count ? 'success' : album.active_count > 0 ? 'warning' : 'neutral'"
                      variant="subtle"
                      size="xs"
                    >
                      {{ album.owned_count }} / {{ album.track_count }}
                    </UBadge>
                  </td>
                  <td class="px-3 py-2 text-right whitespace-nowrap">
                    <UButton
                      size="xs"
                      color="neutral"
                      variant="ghost"
                      @click.stop="selectedAlbumKey = album.key"
                    >
                      Tracks
                    </UButton>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>

        <!-- Non-albums view -->
        <template v-else>
          <div
            v-if="data && visibleRows.length === 0 && !loading"
            class="py-12 text-center text-sm text-muted"
          >
            No songs match the current filter.
          </div>

          <div
            v-if="data && visibleRows.length > 0 && viewMode === 'grid'"
            class="grid gap-4"
            :style="{
              '--cover': `${coverSize}px`,
              gridTemplateColumns: 'repeat(auto-fill, minmax(var(--cover, 160px), 1fr))',
            }"
          >
            <div
              v-for="row in visibleRows"
              :key="itemKey(row)"
              class="group relative flex flex-col overflow-hidden rounded-lg border border-default bg-elevated/40"
            >
              <div class="absolute top-2 left-2 z-10 rounded bg-default/80 p-0.5 backdrop-blur-xs">
                <UCheckbox
                  :model-value="isSelected(row)"
                  :aria-label="`Select ${row.title}`"
                  @update:model-value="toggleSelected(row, $event)"
                />
              </div>

              <div class="absolute top-2 right-2 z-10">
                <UTooltip :text="sourceMeta(row.kind).label">
                  <UBadge
                    :color="sourceMeta(row.kind).color"
                    variant="subtle"
                    size="xs"
                    :aria-label="sourceMeta(row.kind).label"
                    class="px-1.5 py-1 bg-default/85 backdrop-blur-xs"
                  >
                    <svg v-if="row.kind === 'spotify'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
                      <path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm4.59 14.42a.62.62 0 0 1-.86.2c-2.35-1.44-5.31-1.76-8.8-.96a.62.62 0 1 1-.28-1.22c3.82-.87 7.1-.5 9.74 1.12.3.18.39.56.2.86Zm1.22-2.72a.78.78 0 0 1-1.07.26c-2.69-1.65-6.79-2.13-9.97-1.16a.78.78 0 1 1-.46-1.5c3.63-1.1 8.15-.57 11.24 1.33.37.22.48.7.26 1.07Zm.11-2.83c-3.22-1.91-8.54-2.09-11.62-1.15a.94.94 0 0 1-.54-1.8c3.53-1.07 9.4-.87 13.11 1.34a.94.94 0 0 1-.95 1.61Z" />
                    </svg>
                    <svg v-else-if="row.kind === 'video'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
                      <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.78 12 4.78 12 4.78s-5.93 0-7.64.46A2.75 2.75 0 0 0 2.42 7.2 28.6 28.6 0 0 0 1.96 12a28.6 28.6 0 0 0 .46 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.46 7.64.46 7.64.46s5.93 0 7.64-.46a2.75 2.75 0 0 0 1.94-1.95A28.6 28.6 0 0 0 22.04 12a28.6 28.6 0 0 0-.46-4.81ZM9.98 15.02V8.98L15.22 12l-5.24 3.02Z" />
                    </svg>
                    <UIcon v-else name="i-lucide-hard-drive" class="size-3.5 shrink-0" />
                  </UBadge>
                </UTooltip>
              </div>

              <RouterLink :to="row.href" class="block aspect-square w-full overflow-hidden bg-muted">
                <img
                  v-if="row.cover && !brokenCovers[row.cover]"
                  :src="row.cover"
                  :alt="row.title"
                  loading="lazy"
                  class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.02]"
                  @error="markCoverBroken(row.cover)"
                />
                <div v-else class="flex h-full w-full items-center justify-center text-muted">
                  <UIcon name="i-lucide-music" class="size-8" />
                </div>
              </RouterLink>

              <div class="flex flex-1 flex-col gap-1 p-2.5">
                <RouterLink :to="row.href" class="truncate text-sm font-medium hover:underline">
                  {{ row.title }}
                </RouterLink>
                <button
                  type="button"
                  class="truncate text-left text-xs text-muted hover:text-highlighted hover:underline"
                  :title="`Filter library by ${row.artist}`"
                  @click="filterByArtist(row.artist)"
                >
                  {{ row.artist }}
                </button>
                <p class="truncate text-[11px] text-muted">
                  <span v-if="row.album">{{ isSingleAlbum(row) ? 'Single' : `Album: ${row.album}` }}</span>
                  <span v-else class="italic">No album</span>
                </p>
                <p v-if="row.quality" class="truncate text-[11px] text-muted">{{ row.quality }}</p>
                <div class="mt-auto flex flex-wrap items-center gap-1 pt-1">
                  <UButton
                    v-if="row.color === 'red' || row.color === 'blue'"
                    size="xs"
                    color="primary"
                    variant="soft"
                    :loading="downloadingKey === itemKey(row)"
                    @click="downloadRow(row)"
                  >
                    Download
                  </UButton>
                  <UButton
                    v-if="!row.album"
                    size="xs"
                    color="neutral"
                    variant="ghost"
                    :loading="checkingAlbumKey === itemKey(row)"
                    @click="checkRowAlbum(row)"
                  >
                    Check album
                  </UButton>
                  <UButton
                    size="xs"
                    color="neutral"
                    variant="ghost"
                    @click="openArtistCheck(row.artist)"
                  >
                    Artist
                  </UButton>
                </div>
              </div>

              <UTooltip :text="row.label">
                <div class="h-1.5 w-full" :class="statusStripClass(row.color)" />
              </UTooltip>
            </div>
          </div>

          <div
            v-else-if="data && visibleRows.length > 0"
            class="overflow-x-auto rounded-lg border border-default"
          >
            <table class="w-full text-left text-sm">
              <thead class="border-b border-default bg-elevated/60 text-xs text-muted">
                <tr>
                  <th class="w-9 px-3 py-2.5">
                    <UCheckbox
                      :model-value="allVisibleSelected"
                      aria-label="Select all visible songs"
                      @update:model-value="toggleAllVisible"
                    />
                  </th>
                  <th class="px-3 py-2.5 font-medium">Song</th>
                  <th class="hidden lg:table-cell px-3 py-2.5 font-medium">Album</th>
                  <th class="hidden md:table-cell px-3 py-2.5 font-medium">Quality</th>
                  <th class="hidden sm:table-cell px-3 py-2.5 font-medium">Size</th>
                  <th class="hidden sm:table-cell px-3 py-2.5 font-medium">Source</th>
                  <th class="px-3 py-2.5 font-medium">Status</th>
                  <th class="w-40 px-3 py-2.5 text-right font-medium" />
                </tr>
              </thead>
              <tbody class="divide-y divide-default">
                <tr
                  v-for="row in visibleRows"
                  :key="itemKey(row)"
                  class="hover:bg-elevated/40"
                >
                  <td class="px-3 py-2">
                    <UCheckbox
                      :model-value="isSelected(row)"
                      :aria-label="`Select ${row.title}`"
                      @update:model-value="toggleSelected(row, $event)"
                    />
                  </td>
                  <td class="px-3 py-2 max-w-0 w-full">
                    <div class="flex items-center gap-3 min-w-0">
                      <RouterLink :to="row.href" class="size-10 shrink-0 overflow-hidden rounded bg-muted">
                        <img
                          v-if="row.cover && !brokenCovers[row.cover]"
                          :src="row.cover"
                          :alt="row.title"
                          loading="lazy"
                          class="h-full w-full object-cover"
                          @error="markCoverBroken(row.cover)"
                        />
                        <div v-else class="flex h-full w-full items-center justify-center text-muted">
                          <UIcon name="i-lucide-music" class="size-4" />
                        </div>
                      </RouterLink>
                      <div class="min-w-0 flex-1">
                        <RouterLink :to="row.href" class="block truncate font-medium hover:underline">
                          {{ row.title }}
                        </RouterLink>
                        <button
                          type="button"
                          class="block max-w-full truncate text-left text-xs text-muted hover:text-highlighted hover:underline"
                          :title="`Filter library by ${row.artist}`"
                          @click="filterByArtist(row.artist)"
                        >
                          {{ row.artist }}
                        </button>
                      </div>
                    </div>
                  </td>
                  <td class="hidden lg:table-cell px-3 py-2 text-xs text-muted max-w-48">
                    <span v-if="row.album" class="block truncate" :title="row.album">{{ isSingleAlbum(row) ? 'Single' : row.album }}</span>
                    <div v-else class="flex items-center gap-1.5">
                      <UBadge color="neutral" variant="subtle" size="xs">No album</UBadge>
                      <UButton
                        size="xs"
                        color="neutral"
                        variant="ghost"
                        :loading="checkingAlbumKey === itemKey(row)"
                        @click="checkRowAlbum(row)"
                      >
                        Check
                      </UButton>
                    </div>
                  </td>
                  <td class="hidden md:table-cell px-3 py-2 text-xs text-muted whitespace-nowrap">
                    {{ row.quality || '—' }}
                  </td>
                  <td class="hidden sm:table-cell px-3 py-2 text-xs text-muted whitespace-nowrap">
                    {{ row.size_human || '—' }}
                  </td>
                  <td class="hidden sm:table-cell px-3 py-2 whitespace-nowrap">
                    <UTooltip :text="sourceMeta(row.kind).label">
                      <UBadge
                        :color="sourceMeta(row.kind).color"
                        variant="subtle"
                        size="xs"
                        :aria-label="sourceMeta(row.kind).label"
                        class="px-1.5 py-1"
                      >
                        <svg v-if="row.kind === 'spotify'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
                          <path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm4.59 14.42a.62.62 0 0 1-.86.2c-2.35-1.44-5.31-1.76-8.8-.96a.62.62 0 1 1-.28-1.22c3.82-.87 7.1-.5 9.74 1.12.3.18.39.56.2.86Zm1.22-2.72a.78.78 0 0 1-1.07.26c-2.69-1.65-6.79-2.13-9.97-1.16a.78.78 0 1 1-.46-1.5c3.63-1.1 8.15-.57 11.24 1.33.37.22.48.7.26 1.07Zm.11-2.83c-3.22-1.91-8.54-2.09-11.62-1.15a.94.94 0 0 1-.54-1.8c3.53-1.07 9.4-.87 13.11 1.34a.94.94 0 0 1-.95 1.61Z" />
                        </svg>
                        <svg v-else-if="row.kind === 'video'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
                          <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.78 12 4.78 12 4.78s-5.93 0-7.64.46A2.75 2.75 0 0 0 2.42 7.2 28.6 28.6 0 0 0 1.96 12a28.6 28.6 0 0 0 .46 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.46 7.64.46 7.64.46s5.93 0 7.64-.46a2.75 2.75 0 0 0 1.94-1.95A28.6 28.6 0 0 0 22.04 12a28.6 28.6 0 0 0-.46-4.81ZM9.98 15.02V8.98L15.22 12l-5.24 3.02Z" />
                        </svg>
                        <UIcon v-else name="i-lucide-hard-drive" class="size-3.5 shrink-0" />
                      </UBadge>
                    </UTooltip>
                  </td>
                  <td class="px-3 py-2 whitespace-nowrap">
                    <UBadge
                      :color="row.color === 'green' ? 'success' : row.color === 'yellow' ? 'warning' : row.color === 'blue' ? 'info' : 'error'"
                      variant="subtle"
                      size="xs"
                    >
                      {{ row.label }}
                    </UBadge>
                  </td>
                  <td class="px-3 py-2 text-right whitespace-nowrap">
                    <div class="inline-flex items-center gap-1">
                      <UButton
                        size="xs"
                        color="neutral"
                        variant="ghost"
                        @click="openArtistCheck(row.artist)"
                      >
                        Artist
                      </UButton>
                      <UButton
                        v-if="row.color === 'red' || row.color === 'blue'"
                        size="xs"
                        color="primary"
                        variant="soft"
                        :loading="downloadingKey === itemKey(row)"
                        @click="downloadRow(row)"
                      >
                        Download
                      </UButton>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>

        <div
          v-if="selected.length > 0"
          class="sticky bottom-2 z-20 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-default bg-default/95 p-3 shadow-lg backdrop-blur"
        >
          <span class="text-sm font-medium">{{ selected.length }} selected</span>
          <div class="flex flex-wrap items-center gap-2">
            <UButton size="sm" variant="ghost" color="neutral" @click="selected = []">
              Clear
            </UButton>
            <UButton
              size="sm"
              color="primary"
              :loading="busy === 'bulk-redownload'"
              @click="runBulk('redownload')"
            >
              Re-download selected
            </UButton>
            <UButton
              size="sm"
              color="error"
              variant="outline"
              :loading="busy === 'bulk-delete'"
              @click="runBulk('delete')"
            >
              Delete selected
            </UButton>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-4 pt-2 text-xs text-muted">
          <span class="inline-flex items-center gap-1.5">
            <span class="status-dot inline-block size-2 rounded-full bg-success" />
            On disk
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

        <!-- Album Detail Modal -->
        <UModal
          v-model:open="albumDetailOpen"
          :title="selectedAlbum ? `${selectedAlbum.album} — ${selectedAlbum.artist}` : 'Album'"
          :ui="{ content: 'sm:max-w-2xl' }"
        >
          <template #body>
            <div v-if="selectedAlbum" class="flex flex-col gap-4">
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div class="flex items-center gap-3 min-w-0">
                  <div class="size-14 shrink-0 overflow-hidden rounded bg-muted">
                    <img
                      v-if="albumCoverSrc(selectedAlbum) && !brokenCovers[albumCoverSrc(selectedAlbum)]"
                      :src="albumCoverSrc(selectedAlbum)"
                      :alt="selectedAlbum.album"
                      class="h-full w-full object-cover"
                      @error="markCoverBroken(albumCoverSrc(selectedAlbum))"
                    />
                    <div v-else class="flex h-full w-full items-center justify-center text-muted">
                      <UIcon name="i-lucide-disc-3" class="size-6" />
                    </div>
                  </div>
                  <div class="min-w-0">
                    <p class="truncate font-medium">{{ selectedAlbum.album }}</p>
                    <p class="truncate text-xs text-muted">
                      {{ selectedAlbum.artist }} · {{ selectedAlbum.owned_count }} of {{ selectedAlbum.track_count }} on disk
                    </p>
                  </div>
                </div>
                <UButton
                  v-if="selectedAlbum.missing_count > 0"
                  size="xs"
                  color="primary"
                  icon="i-lucide-download"
                  :loading="downloadingAlbumMissing"
                  @click="downloadAlbumMissing(selectedAlbum)"
                >
                  Download missing ({{ selectedAlbum.missing_count }})
                </UButton>
              </div>

              <div class="max-h-96 divide-y divide-default overflow-y-auto rounded-lg border border-default">
                <div
                  v-for="track in selectedAlbum.tracks"
                  :key="itemKey(track)"
                  class="flex items-center justify-between gap-3 px-3 py-2 text-sm"
                >
                  <div class="flex items-center gap-2.5 min-w-0 flex-1">
                    <span class="inline-block size-2 shrink-0 rounded-full" :class="statusStripClass(track.color)" />
                    <div class="min-w-0 flex-1">
                      <RouterLink :to="track.href" class="block truncate font-medium hover:underline">
                        {{ track.title }}
                      </RouterLink>
                      <p class="truncate text-xs text-muted">
                        {{ track.artist }}
                        <template v-if="track.quality"> · {{ track.quality }}</template>
                        <template v-if="track.size_human"> · {{ track.size_human }}</template>
                      </p>
                    </div>
                  </div>
                  <div class="flex items-center gap-2 shrink-0">
                    <UBadge
                      :color="track.color === 'green' ? 'success' : track.color === 'yellow' ? 'warning' : track.color === 'blue' ? 'info' : 'error'"
                      variant="subtle"
                      size="xs"
                    >
                      {{ track.label }}
                    </UBadge>
                    <UButton
                      v-if="track.color === 'red' || track.color === 'blue'"
                      size="xs"
                      color="primary"
                      variant="soft"
                      :loading="downloadingAlbumTrackKey === itemKey(track)"
                      @click="downloadAlbumTrack(track)"
                    >
                      Download
                    </UButton>
                  </div>
                </div>
              </div>
            </div>
          </template>
        </UModal>

        <!-- Artist Check Modal -->
        <UModal
          v-model:open="artistCheckOpen"
          :title="artistCheckData ? `${artistCheckData.artist} (${artistCheckData.source === 'ytm' ? 'YouTube Music' : 'Deezer'})` : `Checking ${artistCheckQuery}`"
          :ui="{ content: 'sm:max-w-2xl' }"
        >
          <template #body>
            <div class="flex flex-col gap-3">
              <UAlert v-if="artistCheckError" color="error" variant="subtle" :description="artistCheckError" />
              <div v-else-if="artistCheckLoading" class="py-8 text-center text-sm text-muted">
                Loading artist releases...
              </div>
              <div v-else-if="artistCheckData && !artistCheckData.found" class="py-6 text-center text-sm text-muted">
                Artist "{{ artistCheckData.artist }}" was not found.
              </div>
              <template v-else-if="artistCheckData && artistCheckData.source !== 'ytm'">
                <p class="text-xs text-muted">
                  {{ artistCheckData.total }} releases on Deezer
                </p>
                <div
                  v-if="artistCheckData.release_groups.length === 0"
                  class="py-6 text-center text-sm text-muted"
                >
                  No release groups found.
                </div>
                <div v-else class="max-h-96 divide-y divide-default overflow-y-auto rounded-lg border border-default">
                  <div
                    v-for="rg in artistCheckData.release_groups"
                    :key="rg.rg_id"
                    class="flex flex-col"
                  >
                    <div class="flex items-center justify-between gap-3 px-3 py-2 text-sm">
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
                            <UIcon name="i-lucide-disc-3" class="size-4" />
                          </div>
                        </div>
                        <div class="min-w-0 flex-1">
                          <p class="truncate font-medium">{{ rg.title }}</p>
                          <p class="truncate text-xs text-muted">
                            {{ rg.primary_type || 'Release' }}
                            <template v-if="rg.first_release_date"> · {{ rg.first_release_date.slice(0, 4) }}</template>
                          </p>
                        </div>
                      </div>
                      <div class="flex items-center gap-1.5 shrink-0">
                        <UButton
                          size="xs"
                          color="primary"
                          variant="soft"
                          :disabled="addedRg[rg.rg_id] || addingRg[rg.rg_id]"
                          :loading="addingRg[rg.rg_id]"
                          @click="addReleaseGroupToLibrary(rg)"
                        >
                          {{ addedRg[rg.rg_id] ? 'Added' : 'Add album to library' }}
                        </UButton>
                        <UButton
                          size="xs"
                          color="neutral"
                          variant="ghost"
                          :icon="expandedRgIds[rg.rg_id] ? 'i-lucide-chevron-up' : 'i-lucide-chevron-down'"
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
                      <UAlert v-if="rgErrors[rg.rg_id]" color="error" variant="subtle" :description="rgErrors[rg.rg_id]" />
                      <p v-else-if="rgLoading[rg.rg_id]" class="py-2 text-xs text-muted">
                        Loading tracks...
                      </p>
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
                            <p class="truncate font-medium">
                              <span v-if="track.track_number" class="mr-1 text-muted">{{ track.track_number }}.</span>
                              {{ track.title }}
                            </p>
                          </div>
                          <div class="flex items-center gap-1.5 shrink-0">
                            <UBadge v-if="track.owned" color="success" variant="subtle" size="xs">
                              Owned
                            </UBadge>
                            <UBadge v-else-if="track.active" color="warning" variant="subtle" size="xs">
                              Queued
                            </UBadge>
                            <template v-else>
                              <UButton
                                size="xs"
                                color="neutral"
                                variant="outline"
                                :disabled="addedRgTracks[track.recording_id || track.title] || addingRgTrack === (track.recording_id || track.title)"
                                :loading="addingRgTrack === (track.recording_id || track.title)"
                                @click="addRgTrackToLibrary(rg, track)"
                              >
                                {{ addedRgTracks[track.recording_id || track.title] ? 'Added' : 'Add to library' }}
                              </UButton>
                              <UButton
                                size="xs"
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
                  <p class="text-xs text-muted">
                    {{ artistCheckData.owned_count ?? 0 }} owned · {{ artistCheckData.missing_count ?? 0 }} missing ({{ artistCheckData.total }} total)
                  </p>
                  <UFieldGroup size="xs">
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

                <div class="max-h-96 divide-y divide-default overflow-y-auto rounded-lg border border-default">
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
                      <p class="truncate font-medium">{{ track.title }}</p>
                      <p class="truncate text-xs text-muted">
                        {{ track.artists }} ·
                        <span v-if="track.in_album">Album: {{ track.album }}</span>
                        <span v-else class="italic">No album / single</span>
                      </p>
                    </div>
                    <UBadge v-if="track.owned" color="success" variant="subtle" size="xs">
                      Owned
                    </UBadge>
                    <UBadge v-else-if="track.active" color="warning" variant="subtle" size="xs">
                      Queued
                    </UBadge>
                    <UButton
                      v-else
                      size="xs"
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
        </UModal>
      </div>
    </template>
  </UDashboardPanel>
</template>
