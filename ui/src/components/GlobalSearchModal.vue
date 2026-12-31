<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { apiGet, apiPostJson } from '../api'
import type { SongItem } from './SongList.vue'

interface LibraryMatch {
  href: string
  kind: 'spotify' | 'video' | 'song'
  ident: string
  artist: string
  title: string
  album: string
  cover: string
  label: string
  quality: string
  color: 'green' | 'red' | 'yellow' | 'blue'
}

interface SearchAlbum {
  rg_id: string
  title: string
  artist: string
  primary_type: string
  first_release_date: string
  cover_url: string
  in_library?: boolean
}

interface LibraryArtist {
  key: string
  artist: string
  cover: string
  track_count: number
  album_count: number
}

interface SearchArtist {
  artist_id: string
  name: string
  picture_url: string
  nb_album: number
  nb_fan: number
  in_library?: boolean
}

interface LibrarySearchResponse {
  rows: LibraryMatch[]
  artists?: LibraryArtist[]
  total_count: number
}

interface CatalogSearchResponse {
  source: 'deezer' | 'musicbrainz' | 'ytm'
  songs: SongItem[]
  albums: SearchAlbum[]
  artists?: SearchArtist[]
}

const open = defineModel<boolean>('open', { default: false })

const router = useRouter()
const toast = useToast()

const query = ref('')
const source = ref<'deezer' | 'ytm'>('deezer')
const loading = ref(false)
const error = ref('')
const libraryRows = ref<LibraryMatch[]>([])
const libraryArtists = ref<LibraryArtist[]>([])
const catalogSongs = ref<SongItem[]>([])
const catalogAlbums = ref<SearchAlbum[]>([])
const catalogArtists = ref<SearchArtist[]>([])
const searchInputRef = ref<{ inputRef?: HTMLInputElement | null } | null>(null)

const brokenCovers = reactive<Record<string, boolean>>({})
const adding = reactive<Record<string, boolean>>({})
const added = reactive<Record<string, boolean>>({})
const downloading = reactive<Record<string, boolean>>({})
const queued = reactive<Record<string, boolean>>({})
const activeIndex = ref(-1)

let timer: ReturnType<typeof setTimeout> | undefined
let abortCtrl: AbortController | undefined

const quickLinks = [
  { label: 'Home', to: '/', icon: 'i-material-symbols:home-outline-rounded' },
  { label: 'Library', to: '/library', icon: 'i-material-symbols:library-music-outline-rounded' },
  { label: 'Charts', to: '/charts', icon: 'i-material-symbols:trending-up-rounded' },
  { label: 'Moods', to: '/moods', icon: 'i-material-symbols:auto-awesome-outline-rounded' },
  { label: 'Review', to: '/review', icon: 'i-material-symbols:inbox-outline-rounded' },
  { label: 'Activity', to: '/activity', icon: 'i-material-symbols:monitoring-rounded' },
  { label: 'Settings', to: '/settings/general', icon: 'i-material-symbols:settings-outline-rounded' },
  { label: 'System', to: '/system/status', icon: 'i-material-symbols:dns-outline-rounded' },
  { label: 'Trash', to: '/library/trash', icon: 'i-material-symbols:delete-outline-rounded' },
]

function cancelPending() {
  if (timer) clearTimeout(timer)
  abortCtrl?.abort()
}

onBeforeUnmount(cancelPending)

watch(open, async (isOpen) => {
  if (isOpen) {
    activeIndex.value = query.value.trim() && selectableItems.value.length > 0 ? 0 : -1
    await nextTick()
    searchInputRef.value?.inputRef?.focus()
  } else {
    activeIndex.value = -1
    cancelPending()
  }
})

function songKey(song: SongItem): string {
  return song.video_id || song.recording_id || `${song.title}::${song.artists.join(',')}`
}

async function runUnifiedSearch(q: string, src: 'deezer' | 'ytm') {
  abortCtrl?.abort()
  const controller = new AbortController()
  abortCtrl = controller
  loading.value = true
  error.value = ''

  try {
    const libParams = new URLSearchParams({ q, limit: '6' })
    const catParams = new URLSearchParams({ q, source: src })
    const [libRes, catRes] = await Promise.allSettled([
      apiGet<LibrarySearchResponse>(`/api/library?${libParams}`, controller.signal),
      apiGet<CatalogSearchResponse>(`/api/search?${catParams}`, controller.signal),
    ])

    if (controller.signal.aborted) return

    libraryRows.value = libRes.status === 'fulfilled' ? (libRes.value.rows ?? []).slice(0, 6) : []
    libraryArtists.value = libRes.status === 'fulfilled' ? (libRes.value.artists ?? []).slice(0, 4) : []
    if (catRes.status === 'fulfilled') {
      catalogArtists.value = (catRes.value.artists ?? []).slice(0, 4)
      catalogAlbums.value = (catRes.value.albums ?? []).slice(0, 4)
      catalogSongs.value = (catRes.value.songs ?? []).slice(0, 6)
    } else {
      catalogArtists.value = []
      catalogAlbums.value = []
      catalogSongs.value = []
      error.value =
        catRes.reason instanceof Error ? catRes.reason.message : 'Catalog search failed'
    }
  } finally {
    if (abortCtrl === controller) {
      loading.value = false
    }
  }
}

watch([query, source], ([qVal, srcVal]) => {
  if (timer) clearTimeout(timer)
  abortCtrl?.abort()
  const trimmed = qVal.trim()
  if (!trimmed) {
    libraryRows.value = []
    libraryArtists.value = []
    catalogSongs.value = []
    catalogAlbums.value = []
    catalogArtists.value = []
    error.value = ''
    loading.value = false
    return
  }
  timer = setTimeout(() => {
    void runUnifiedSearch(trimmed, srcVal)
  }, 250)
})

function navigateTo(path: string, queryParams?: Record<string, string>) {
  open.value = false
  void router.push(queryParams ? { path, query: queryParams } : path)
}

function openFullCatalogSearch() {
  const q = query.value.trim()
  navigateTo('/search', q ? (source.value === 'ytm' ? { q, source: 'ytm' } : { q }) : undefined)
}

function filterInLibrary() {
  const q = query.value.trim()
  navigateTo('/library', q ? { view: 'non-albums', q } : undefined)
}

interface SelectableSearchItem {
  id: string
  action: () => void
}

const selectableItems = computed<SelectableSearchItem[]>(() => {
  if (!query.value.trim()) {
    return quickLinks.map((item) => ({
      id: `quick:${item.to}`,
      action: () => navigateTo(item.to),
    }))
  }
  const items: SelectableSearchItem[] = []
  for (const art of libraryArtists.value) {
    items.push({
      id: `lib-art:${art.key}`,
      action: () => navigateTo('/library', { artist: art.artist }),
    })
  }
  for (const row of libraryRows.value) {
    items.push({
      id: `lib-row:${row.href}`,
      action: () => navigateTo(`/library/${row.kind}/${row.ident}`),
    })
  }
  for (const art of catalogArtists.value) {
    items.push({
      id: `cat-art:${art.artist_id}`,
      action: () => navigateTo('/library', { artist: art.name, check: '1' }),
    })
  }
  for (const alb of catalogAlbums.value) {
    items.push({
      id: `cat-alb:${alb.rg_id}`,
      action: () =>
        navigateTo('/search', source.value === 'ytm' ? { q: alb.title, source: 'ytm' } : { q: alb.title }),
    })
  }
  for (const song of catalogSongs.value) {
    items.push({
      id: `cat-song:${songKey(song)}`,
      action: () =>
        navigateTo('/search', source.value === 'ytm' ? { q: song.title, source: 'ytm' } : { q: song.title }),
    })
  }
  return items
})

watch(selectableItems, (items) => {
  if (!items.length) {
    activeIndex.value = -1
  } else if (query.value.trim()) {
    activeIndex.value = 0
  } else if (activeIndex.value >= items.length) {
    activeIndex.value = -1
  }
})

function itemIndex(id: string): number {
  return selectableItems.value.findIndex((item) => item.id === id)
}

function isItemActive(id: string): boolean {
  const idx = itemIndex(id)
  return idx !== -1 && idx === activeIndex.value
}

function setActiveById(id: string) {
  const idx = itemIndex(id)
  if (idx !== -1) activeIndex.value = idx
}

function scrollActiveIntoView() {
  void nextTick(() => {
    document.querySelector('[data-search-active="true"]')?.scrollIntoView({ block: 'nearest' })
  })
}

function onSearchKeydown(e: KeyboardEvent) {
  const items = selectableItems.value
  if (e.key === 'ArrowDown') {
    if (!items.length) return
    e.preventDefault()
    activeIndex.value = (activeIndex.value + 1) % items.length
    scrollActiveIntoView()
  } else if (e.key === 'ArrowUp') {
    if (!items.length) return
    e.preventDefault()
    activeIndex.value = activeIndex.value <= 0 ? items.length - 1 : activeIndex.value - 1
    scrollActiveIntoView()
  } else if (e.key === 'Enter' && !(e.target instanceof HTMLButtonElement)) {
    const target = items[activeIndex.value]
    if (target) {
      e.preventDefault()
      target.action()
    }
  }
}

async function addAlbum(album: SearchAlbum) {
  const key = `alb:${album.rg_id}`
  adding[key] = true
  try {
    await apiPostJson('/api/library/albums', {
      rg_id: album.rg_id,
      album: album.title,
      artist: album.artist,
      album_type: album.primary_type,
      cover_url: album.cover_url,
    })
    added[key] = true
    toast.add({ title: `Added ${album.title} to library`, color: 'success' })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to add album',
      color: 'error',
    })
  } finally {
    adding[key] = false
  }
}

async function addSong(song: SongItem) {
  const key = songKey(song)
  adding[key] = true
  try {
    await apiPostJson('/api/library/tracks', {
      title: song.title,
      artists: song.artists,
      artist: song.artist ?? '',
      album: song.album,
      album_type: song.album_type ?? null,
      deezer_album_id: song.rg_id ?? null,
      video_id: song.video_id ?? null,
      recording_id: song.recording_id ?? null,
      cover_url: song.cover_url ?? null,
      track_number: song.track_number ?? null,
    })
    added[key] = true
    toast.add({ title: `Added ${song.title} to library`, color: 'success' })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to add track',
      color: 'error',
    })
  } finally {
    adding[key] = false
  }
}

async function downloadSong(song: SongItem) {
  const key = songKey(song)
  downloading[key] = true
  try {
    await apiPostJson('/api/downloads', {
      video_id: song.video_id || undefined,
      recording_id: song.recording_id || undefined,
      title: song.title,
      artists: song.artists.length ? song.artists : song.artist ? [song.artist] : [],
      allow_missing: true,
    })
    queued[key] = true
    toast.add({
      title: `Queued ${song.title}`,
      color: 'success',
      actions: [
        {
          label: 'View activity',
          variant: 'outline',
          color: 'neutral',
          onClick: () => navigateTo('/activity'),
        },
      ],
    })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to queue download',
      color: 'error',
    })
  } finally {
    downloading[key] = false
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    title="Search"
    description="Search your library and discover new songs or albums"
    :ui="{ content: 'sm:max-w-2xl' }"
  >
    <template #header>
      <div class="flex flex-col gap-2.5 w-full">
        <div class="flex items-center gap-2 border-b border-default/60 pb-2.5">
          <UInput
            id="global-search-input"
            ref="searchInputRef"
            v-model="query"
            name="global_search"
            variant="none"
            placeholder="Search your library or new songs, artists, albums..."
            icon="i-material-symbols:search-rounded"
            size="lg"
            class="flex-1"
            :ui="{ base: 'bg-transparent focus-visible:ring-0' }"
            @keydown="onSearchKeydown"
          >
            <template v-if="query" #trailing>
              <UButton
                color="neutral"
                variant="ghost"
                size="md"
                icon="i-material-symbols:close-rounded"
                aria-label="Clear search"
                @click="query = ''"
              />
            </template>
          </UInput>
          <UButton
            color="neutral"
            variant="ghost"
            size="lg"
            icon="i-material-symbols:close-rounded"
            aria-label="Close search"
            @click="open = false"
          />
        </div>

        <div class="flex items-center justify-between gap-2 text-xs text-muted">
          <span>Catalog source</span>
          <UFieldGroup size="md">
            <UButton
              :color="source === 'deezer' ? 'primary' : 'neutral'"
              :variant="source === 'deezer' ? 'solid' : 'outline'"
              @click="source = 'deezer'"
            >
              Deezer
            </UButton>
            <UButton
              :color="source === 'ytm' ? 'primary' : 'neutral'"
              :variant="source === 'ytm' ? 'solid' : 'outline'"
              @click="source = 'ytm'"
            >
              YouTube Music
            </UButton>
          </UFieldGroup>
        </div>
      </div>
    </template>

    <template #body>
      <div class="flex flex-col gap-5 max-h-[65vh] overflow-y-auto pr-1" @keydown="onSearchKeydown">
        <!-- Empty query: quick navigation -->
        <div v-if="!query.trim()" class="flex flex-col gap-2">
          <p class="text-[13px] font-medium text-muted px-1">
            Quick navigation
          </p>
          <div class="grid grid-cols-2 sm:grid-cols-3 gap-1.5" @mouseleave="activeIndex = -1">
            <UButton
              v-for="item in quickLinks"
              :key="item.to"
              color="neutral"
              variant="ghost"
              size="lg"
              :icon="item.icon"
              :data-search-active="isItemActive(`quick:${item.to}`) ? 'true' : undefined"
              class="justify-start"
              :class="isItemActive(`quick:${item.to}`) ? 'bg-elevated text-highlighted' : 'text-default'"
              @mouseenter="setActiveById(`quick:${item.to}`)"
              @click="navigateTo(item.to)"
            >
              {{ item.label }}
            </UButton>
          </div>
        </div>

        <template v-else>
          <UAlert v-if="error" color="warning" variant="soft" :description="error" />

          <div v-if="loading && libraryRows.length === 0 && libraryArtists.length === 0 && catalogSongs.length === 0 && catalogAlbums.length === 0 && catalogArtists.length === 0" class="space-y-2">
            <USkeleton v-for="n in 4" :key="n" class="h-12 w-full" />
          </div>

          <!-- Section 1: In Your Library -->
          <div class="flex flex-col gap-2">
            <div class="flex items-center justify-between px-1">
              <span class="text-[13px] font-medium text-muted">
                In your library
              </span>
              <UButton
                size="md"
                color="neutral"
                variant="link"
                trailing-icon="i-material-symbols:arrow-forward-rounded"
                @click="filterInLibrary"
              >
                Filter in Library
              </UButton>
            </div>

            <div v-if="libraryArtists.length > 0" class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <button
                v-for="art in libraryArtists"
                :key="art.key"
                type="button"
                :data-search-active="isItemActive(`lib-art:${art.key}`) ? 'true' : undefined"
                :aria-selected="isItemActive(`lib-art:${art.key}`)"
                class="flex items-center justify-between gap-2.5 p-2 rounded border text-left transition-colors cursor-pointer"
                :class="isItemActive(`lib-art:${art.key}`) ? 'border-accented bg-elevated' : 'border-default bg-default hover:bg-elevated/60'"
                @mouseenter="setActiveById(`lib-art:${art.key}`)"
                @click="navigateTo('/library', { artist: art.artist })"
              >
                <div class="flex items-center gap-2.5 min-w-0">
                  <img
                    v-if="art.cover && !brokenCovers[`lib-art:${art.key}`]"
                    :src="art.cover"
                    :alt="art.artist"
                    class="size-9 rounded-full object-cover shrink-0 bg-elevated"
                    @error="brokenCovers[`lib-art:${art.key}`] = true"
                  />
                  <div
                    v-else
                    class="size-9 rounded-full bg-elevated flex items-center justify-center shrink-0 text-muted"
                  >
                    <UIcon name="i-material-symbols:person-outline-rounded" class="size-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="font-track truncate">{{ art.artist }}</p>
                    <p class="text-xs text-muted truncate">{{ art.track_count }} tracks</p>
                  </div>
                </div>
                <UBadge color="neutral" variant="soft" class="shrink-0">Artist</UBadge>
              </button>
            </div>

            <p v-if="!loading && libraryArtists.length === 0 && libraryRows.length === 0" class="text-xs text-muted px-1">
              No matching artists or songs in your library.
            </p>

            <div v-else-if="libraryRows.length > 0" class="divide-y divide-default rounded border border-default bg-default">
              <button
                v-for="row in libraryRows"
                :key="row.href"
                type="button"
                :data-search-active="isItemActive(`lib-row:${row.href}`) ? 'true' : undefined"
                :aria-selected="isItemActive(`lib-row:${row.href}`)"
                class="w-full px-3 py-2 flex items-center justify-between gap-3 text-left transition-colors cursor-pointer"
                :class="isItemActive(`lib-row:${row.href}`) ? 'bg-primary/10 ring-1 ring-inset ring-primary/50' : 'hover:bg-elevated/60'"
                @mouseenter="setActiveById(`lib-row:${row.href}`)"
                @click="navigateTo(`/library/${row.kind}/${row.ident}`)"
              >
                <div class="flex items-center gap-3 min-w-0">
                  <img
                    v-if="row.cover && !brokenCovers[row.href]"
                    :src="row.cover"
                    :alt="row.title"
                    class="size-9 rounded object-cover shrink-0 bg-elevated"
                    @error="brokenCovers[row.href] = true"
                  />
                  <div
                    v-else
                    class="size-9 rounded bg-elevated flex items-center justify-center shrink-0 text-muted"
                  >
                    <UIcon name="i-material-symbols:music-note-rounded" class="size-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="font-track truncate">{{ row.title }}</p>
                    <p class="text-sm text-muted truncate">
                      {{ row.artist }}{{ row.album ? ` · ${row.album}` : '' }}
                    </p>
                  </div>
                </div>
                <UBadge
                  :color="row.color === 'green' ? 'success' : row.color === 'red' ? 'error' : row.color === 'yellow' ? 'warning' : 'info'"
                  variant="soft"
                  class="shrink-0"
                >
                  {{ row.label }}
                </UBadge>
              </button>
            </div>
          </div>

          <!-- Section 2: Discover New -->
          <div class="flex flex-col gap-2">
            <div class="flex items-center justify-between px-1">
              <span class="text-[13px] font-medium text-muted">
                Discover new ({{ source === 'ytm' ? 'YouTube Music' : 'Deezer' }})
              </span>
              <UButton
                size="md"
                color="primary"
                variant="link"
                trailing-icon="i-material-symbols:open-in-new-rounded"
                @click="openFullCatalogSearch"
              >
                Open full search
              </UButton>
            </div>

            <div v-if="catalogArtists.length > 0" class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <button
                v-for="art in catalogArtists"
                :key="art.artist_id"
                type="button"
                :data-search-active="isItemActive(`cat-art:${art.artist_id}`) ? 'true' : undefined"
                :aria-selected="isItemActive(`cat-art:${art.artist_id}`)"
                class="flex items-center justify-between gap-2.5 p-2 rounded border text-left transition-colors cursor-pointer"
                :class="isItemActive(`cat-art:${art.artist_id}`) ? 'border-accented bg-elevated' : 'border-default bg-default hover:bg-elevated/60'"
                @mouseenter="setActiveById(`cat-art:${art.artist_id}`)"
                @click="navigateTo('/library', { artist: art.name, check: '1' })"
              >
                <div class="flex items-center gap-2.5 min-w-0">
                  <img
                    v-if="art.picture_url && !brokenCovers[`cat-art:${art.artist_id}`]"
                    :src="art.picture_url"
                    :alt="art.name"
                    class="size-10 rounded-full object-cover shrink-0 bg-elevated"
                    @error="brokenCovers[`cat-art:${art.artist_id}`] = true"
                  />
                  <div
                    v-else
                    class="size-10 rounded-full bg-elevated flex items-center justify-center shrink-0 text-muted"
                  >
                    <UIcon name="i-material-symbols:person-outline-rounded" class="size-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="font-track truncate">{{ art.name }}</p>
                    <p class="text-xs text-muted truncate">
                      {{ art.nb_album > 0 ? `${art.nb_album} releases` : 'Artist' }}
                    </p>
                  </div>
                </div>
                <UBadge v-if="art.in_library" color="success" variant="soft" class="shrink-0">
                  In library
                </UBadge>
                <UIcon v-else name="i-material-symbols:chevron-right-rounded" class="size-4 text-muted shrink-0" />
              </button>
            </div>

            <div v-if="catalogAlbums.length > 0" class="grid grid-cols-1 sm:grid-cols-2 gap-2">
              <div
                v-for="alb in catalogAlbums"
                :key="alb.rg_id"
                :data-search-active="isItemActive(`cat-alb:${alb.rg_id}`) ? 'true' : undefined"
                class="flex items-center justify-between gap-2.5 p-2 rounded border transition-colors"
                :class="isItemActive(`cat-alb:${alb.rg_id}`) ? 'border-accented bg-elevated' : 'border-default bg-default'"
                @mouseenter="setActiveById(`cat-alb:${alb.rg_id}`)"
              >
                <div class="flex items-center gap-2.5 min-w-0">
                  <img
                    v-if="alb.cover_url && !brokenCovers[`alb:${alb.rg_id}`]"
                    :src="alb.cover_url"
                    :alt="alb.title"
                    class="size-10 rounded object-cover shrink-0 bg-elevated"
                    @error="brokenCovers[`alb:${alb.rg_id}`] = true"
                  />
                  <div
                    v-else
                    class="size-10 rounded bg-elevated flex items-center justify-center shrink-0 text-muted"
                  >
                    <UIcon name="i-material-symbols:album-outline" class="size-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="font-track truncate">{{ alb.title }}</p>
                    <p class="text-xs text-muted truncate">{{ alb.artist }}</p>
                  </div>
                </div>
                <UBadge v-if="alb.in_library || added[`alb:${alb.rg_id}`]" color="success" variant="soft">
                  In library
                </UBadge>
                <UButton
                  v-else
                  size="md"
                  color="neutral"
                  variant="outline"
                  :loading="adding[`alb:${alb.rg_id}`]"
                  @click="addAlbum(alb)"
                >
                  Add
                </UButton>
              </div>
            </div>

            <p
              v-if="!loading && catalogArtists.length === 0 && catalogSongs.length === 0 && catalogAlbums.length === 0"
              class="text-xs text-muted px-1"
            >
              No matching catalog results.
            </p>

            <div
              v-else-if="catalogSongs.length > 0"
              class="divide-y divide-default rounded border border-default bg-default"
            >
              <div
                v-for="song in catalogSongs"
                :key="songKey(song)"
                :data-search-active="isItemActive(`cat-song:${songKey(song)}`) ? 'true' : undefined"
                class="px-3 py-2 flex items-center justify-between gap-3 transition-colors"
                :class="isItemActive(`cat-song:${songKey(song)}`) ? 'bg-primary/10 ring-1 ring-inset ring-primary/50' : ''"
                @mouseenter="setActiveById(`cat-song:${songKey(song)}`)"
              >
                <div class="flex items-center gap-3 min-w-0">
                  <img
                    v-if="song.cover_url && !brokenCovers[songKey(song)]"
                    :src="song.cover_url"
                    :alt="song.title"
                    class="size-9 rounded object-cover shrink-0 bg-elevated"
                    @error="brokenCovers[songKey(song)] = true"
                  />
                  <div
                    v-else
                    class="size-9 rounded bg-elevated flex items-center justify-center shrink-0 text-muted"
                  >
                    <UIcon name="i-material-symbols:music-note-rounded" class="size-4" />
                  </div>
                  <div class="min-w-0">
                    <p class="font-track truncate">{{ song.title }}</p>
                    <p class="text-sm text-muted truncate">
                      {{ song.artists.join(', ') || song.artist }}{{ song.album ? ` · ${song.album}` : '' }}
                    </p>
                  </div>
                </div>
                <div class="flex items-center gap-1.5 shrink-0">
                  <UBadge v-if="song.owned" color="success" variant="soft">
                    Owned
                  </UBadge>
                  <UBadge v-else-if="song.active || queued[songKey(song)]" color="warning" variant="soft">
                    Queued
                  </UBadge>
                  <template v-else>
                    <UButton
                      v-if="!song.in_library && !added[songKey(song)]"
                      size="md"
                      color="neutral"
                      variant="outline"
                      :loading="adding[songKey(song)]"
                      @click="addSong(song)"
                    >
                      Add
                    </UButton>
                    <UBadge v-else color="neutral" variant="soft">
                      In library
                    </UBadge>
                    <UButton
                      size="md"
                      color="primary"
                      variant="outline"
                      icon="i-material-symbols:download-rounded"
                      :loading="downloading[songKey(song)]"
                      @click="downloadSong(song)"
                    >
                      Download
                    </UButton>
                  </template>
                </div>
              </div>
            </div>
          </div>
        </template>
      </div>
    </template>

    <template #footer>
      <div class="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted">
        <span class="inline-flex items-center gap-1">
          <kbd class="rounded border border-default bg-elevated px-1.5 py-0.5 text-[11px] font-medium text-highlighted">↑</kbd>
          <kbd class="rounded border border-default bg-elevated px-1.5 py-0.5 text-[11px] font-medium text-highlighted">↓</kbd>
          Navigate
        </span>
        <span class="inline-flex items-center gap-1">
          <kbd class="rounded border border-default bg-elevated px-1.5 py-0.5 text-[11px] font-medium text-highlighted">Enter</kbd>
          Open
        </span>
        <span class="inline-flex items-center gap-1">
          <kbd class="rounded border border-default bg-elevated px-1.5 py-0.5 text-[11px] font-medium text-highlighted">Esc</kbd>
          Close
        </span>
      </div>
    </template>
  </UModal>
</template>
