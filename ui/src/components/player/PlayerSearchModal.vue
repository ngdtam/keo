<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePlayerAudio } from '../../composables/usePlayerAudio'
import { formatTime } from '../../player/lrc'
import {
  playerGet,
  type PlayerAlbum,
  type PlayerArtist,
  type PlayerSearchResponse,
  type PlayerTrack,
} from '../../player/api'

const open = defineModel<boolean>('open', { default: false })

const router = useRouter()
const audio = usePlayerAudio()

const query = ref('')
const loading = ref(false)
const error = ref('')
const results = ref<PlayerSearchResponse | null>(null)
const activeIndex = ref(-1)
const brokenCovers = reactive<Record<string, boolean>>({})
const searchInputRef = ref<{ inputRef?: HTMLInputElement | null } | null>(null)

let timer: ReturnType<typeof setTimeout> | undefined
let abortCtrl: AbortController | undefined
let searchSeq = 0

const quickLinks = [
  { label: 'Home', to: '/player', icon: 'i-material-symbols:home-outline-rounded' },
  { label: 'Albums', to: '/player/albums', icon: 'i-material-symbols:album-outline' },
  { label: 'Artists', to: '/player/artists', icon: 'i-material-symbols:person-outline-rounded' },
  { label: 'Search', to: '/player/search', icon: 'i-material-symbols:search-rounded' },
  { label: 'Playlists', to: '/player/playlists', icon: 'i-material-symbols:queue-music-rounded' },
  { label: 'Favorites', to: '/player/favorites', icon: 'i-material-symbols:star-outline-rounded' },
  { label: 'History', to: '/player/history', icon: 'i-material-symbols:history-rounded' },
  { label: 'Now Playing', to: '/player/now-playing', icon: 'i-material-symbols:graphic-eq-rounded' },
]

const matchedArtists = computed<PlayerArtist[]>(() => (results.value?.artists ?? []).slice(0, 4))
const matchedAlbums = computed<PlayerAlbum[]>(() => (results.value?.albums ?? []).slice(0, 4))
const matchedTracks = computed<PlayerTrack[]>(() => (results.value?.tracks ?? []).slice(0, 8))

function cancelPending() {
  if (timer) {
    clearTimeout(timer)
    timer = undefined
  }
  abortCtrl?.abort()
  abortCtrl = undefined
}

onBeforeUnmount(cancelPending)

function focusInput() {
  void nextTick(() => {
    const run = () => {
      const el = searchInputRef.value?.inputRef ?? document.getElementById('player-command-search-input')
      if (el instanceof HTMLInputElement) el.focus()
    }
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(run)
    } else {
      run()
    }
  })
}

watch(open, (isOpen) => {
  if (isOpen) {
    activeIndex.value = query.value.trim() && selectableItems.value.length > 0 ? 0 : -1
    focusInput()
  } else {
    activeIndex.value = -1
    cancelPending()
  }
})

async function runSearch(raw: string) {
  const q = raw.trim()
  if (!q) {
    searchSeq += 1
    cancelPending()
    loading.value = false
    error.value = ''
    results.value = null
    return
  }
  const seq = ++searchSeq
  abortCtrl?.abort()
  const controller = new AbortController()
  abortCtrl = controller
  loading.value = true
  error.value = ''
  try {
    const res = await playerGet<PlayerSearchResponse>(
      `/api/player/search?q=${encodeURIComponent(q)}&limit=30`,
      controller.signal,
    )
    if (seq === searchSeq && !controller.signal.aborted) {
      results.value = res
    }
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    if (seq === searchSeq) {
      error.value = err instanceof Error ? err.message : 'Search failed'
    }
  } finally {
    if (seq === searchSeq) {
      loading.value = false
    }
  }
}

watch(query, (val) => {
  cancelPending()
  const trimmed = val.trim()
  if (!trimmed) {
    searchSeq += 1
    results.value = null
    error.value = ''
    loading.value = false
    return
  }
  loading.value = true
  timer = setTimeout(() => {
    void runSearch(trimmed)
  }, 180)
})

function navigateTo(path: string, queryParams?: Record<string, string>) {
  open.value = false
  void router.push(queryParams ? { path, query: queryParams } : path)
}

function playSelectedTrack(track: PlayerTrack, idx: number) {
  const list = results.value?.tracks?.length ? results.value.tracks : [track]
  audio.playTrack(track, list, idx)
  open.value = false
}

function openFullSearch() {
  const q = query.value.trim()
  navigateTo('/player/search', q ? { q } : undefined)
}

interface SelectableItem {
  id: string
  action: () => void
}

const selectableItems = computed<SelectableItem[]>(() => {
  if (!query.value.trim()) {
    return quickLinks.map((item) => ({
      id: `quick:${item.to}`,
      action: () => navigateTo(item.to),
    }))
  }
  const items: SelectableItem[] = []
  for (const art of matchedArtists.value) {
    items.push({
      id: `art:${art.artist_id}`,
      action: () => navigateTo(`/player/artists/${art.artist_id}`),
    })
  }
  for (const alb of matchedAlbums.value) {
    items.push({
      id: `alb:${alb.album_id}`,
      action: () => navigateTo(`/player/albums/${alb.album_id}`),
    })
  }
  matchedTracks.value.forEach((track, idx) => {
    items.push({
      id: `trk:${track.track_uuid}`,
      action: () => playSelectedTrack(track, idx),
    })
  })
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

function pluralize(count: number, singular: string, plural = `${singular}s`): string {
  return `${count} ${count === 1 ? singular : plural}`
}

function coverUrlFor(key: string, url: string): string {
  if (!url || brokenCovers[key]) return ''
  return url
}
</script>

<template>
  <UModal
    v-model:open="open"
    title="Quick search"
    description="Search artists, albums, and tracks in your library"
    :ui="{ content: 'sm:max-w-2xl' }"
  >
    <template #header>
      <div class="flex items-center gap-2 w-full">
        <UInput
          id="player-command-search-input"
          ref="searchInputRef"
          v-model="query"
          name="player_command_search"
          variant="none"
          placeholder="Search artists, albums, or tracks…"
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
    </template>

    <template #body>
      <div
        class="flex flex-col gap-5 max-h-[65vh] overflow-y-auto pr-1"
        data-testid="player-search-modal"
        @keydown="onSearchKeydown"
      >
        <!-- Empty query: quick navigation -->
        <div v-if="!query.trim()" class="flex flex-col gap-2">
          <p class="text-[13px] font-medium text-muted px-1">Quick navigation</p>
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-1.5" @mouseleave="activeIndex = -1">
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

          <div
            v-if="loading && matchedArtists.length === 0 && matchedAlbums.length === 0 && matchedTracks.length === 0"
            role="status"
            aria-busy="true"
            class="flex items-center gap-2 text-sm text-muted py-4 px-1"
          >
            <UIcon name="i-material-symbols:progress-activity" class="size-4 animate-spin" aria-hidden="true" />
            <span>Searching…</span>
          </div>

          <template v-else-if="results">
            <!-- 1. Artists -->
            <section v-if="matchedArtists.length" class="flex flex-col gap-2" data-testid="cmd-section-artists">
              <p class="text-[13px] font-medium text-muted px-1">Artists</p>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
                <button
                  v-for="art in matchedArtists"
                  :key="art.artist_id"
                  type="button"
                  :data-search-active="isItemActive(`art:${art.artist_id}`) ? 'true' : undefined"
                  :aria-selected="isItemActive(`art:${art.artist_id}`)"
                  class="flex items-center justify-between gap-2.5 p-2 rounded-lg border text-left transition-colors cursor-pointer"
                  :class="isItemActive(`art:${art.artist_id}`) ? 'border-accented bg-elevated' : 'border-default bg-default hover:bg-elevated/60'"
                  @mouseenter="setActiveById(`art:${art.artist_id}`)"
                  @click="navigateTo(`/player/artists/${art.artist_id}`)"
                >
                  <div class="flex items-center gap-2.5 min-w-0">
                    <div class="size-9 rounded-full overflow-hidden bg-muted shrink-0 flex items-center justify-center">
                      <img
                        v-if="coverUrlFor(`art:${art.artist_id}`, art.cover_url)"
                        :src="coverUrlFor(`art:${art.artist_id}`, art.cover_url)"
                        :alt="art.artist"
                        class="size-full object-cover object-top"
                        @error="brokenCovers[`art:${art.artist_id}`] = true"
                      />
                      <span v-else class="text-sm font-semibold text-muted select-none">
                        {{ art.artist.trim().slice(0, 1).toUpperCase() || '?' }}
                      </span>
                    </div>
                    <div class="min-w-0">
                      <p class="font-track truncate">{{ art.artist }}</p>
                      <p class="text-xs text-muted tabular-nums truncate">{{ pluralize(art.track_count, 'track') }}</p>
                    </div>
                  </div>
                  <UIcon name="i-material-symbols:chevron-right-rounded" class="size-4 text-muted shrink-0" aria-hidden="true" />
                </button>
              </div>
            </section>

            <!-- 2. Albums -->
            <section v-if="matchedAlbums.length" class="flex flex-col gap-2" data-testid="cmd-section-albums">
              <p class="text-[13px] font-medium text-muted px-1">Albums</p>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
                <button
                  v-for="alb in matchedAlbums"
                  :key="alb.album_id"
                  type="button"
                  :data-search-active="isItemActive(`alb:${alb.album_id}`) ? 'true' : undefined"
                  :aria-selected="isItemActive(`alb:${alb.album_id}`)"
                  class="flex items-center justify-between gap-2.5 p-2 rounded-lg border text-left transition-colors cursor-pointer"
                  :class="isItemActive(`alb:${alb.album_id}`) ? 'border-accented bg-elevated' : 'border-default bg-default hover:bg-elevated/60'"
                  @mouseenter="setActiveById(`alb:${alb.album_id}`)"
                  @click="navigateTo(`/player/albums/${alb.album_id}`)"
                >
                  <div class="flex items-center gap-2.5 min-w-0">
                    <div class="size-10 rounded-md overflow-hidden bg-muted shrink-0 flex items-center justify-center">
                      <img
                        v-if="coverUrlFor(`alb:${alb.album_id}`, alb.cover_url)"
                        :src="coverUrlFor(`alb:${alb.album_id}`, alb.cover_url)"
                        :alt="alb.album"
                        class="size-full object-cover"
                        @error="brokenCovers[`alb:${alb.album_id}`] = true"
                      />
                      <UIcon v-else name="i-material-symbols:album-outline" class="size-5 text-muted" aria-hidden="true" />
                    </div>
                    <div class="min-w-0">
                      <p class="font-track truncate">{{ alb.album }}</p>
                      <p class="text-xs text-muted truncate">{{ alb.artist }}</p>
                    </div>
                  </div>
                  <UIcon name="i-material-symbols:chevron-right-rounded" class="size-4 text-muted shrink-0" aria-hidden="true" />
                </button>
              </div>
            </section>

            <!-- 3. Tracks -->
            <section v-if="matchedTracks.length" class="flex flex-col gap-2" data-testid="cmd-section-tracks">
              <div class="flex items-center justify-between px-1">
                <p class="text-[13px] font-medium text-muted">Tracks</p>
                <UButton
                  size="sm"
                  color="primary"
                  variant="link"
                  trailing-icon="i-material-symbols:arrow-forward-rounded"
                  @click="openFullSearch"
                >
                  Open full search
                </UButton>
              </div>
              <div class="divide-y divide-default rounded-lg border border-default overflow-hidden bg-default">
                <button
                  v-for="(track, idx) in matchedTracks"
                  :key="track.track_uuid"
                  type="button"
                  :data-search-active="isItemActive(`trk:${track.track_uuid}`) ? 'true' : undefined"
                  :aria-selected="isItemActive(`trk:${track.track_uuid}`)"
                  class="w-full px-3 py-2 flex items-center justify-between gap-3 text-left transition-colors cursor-pointer"
                  :class="isItemActive(`trk:${track.track_uuid}`) ? 'bg-primary/10 ring-1 ring-inset ring-primary/50' : 'hover:bg-elevated/60'"
                  @mouseenter="setActiveById(`trk:${track.track_uuid}`)"
                  @click="playSelectedTrack(track, idx)"
                >
                  <div class="flex items-center gap-3 min-w-0">
                    <div class="size-9 rounded-md overflow-hidden bg-muted shrink-0 flex items-center justify-center">
                      <img
                        v-if="coverUrlFor(`trk:${track.track_uuid}`, track.cover_url)"
                        :src="coverUrlFor(`trk:${track.track_uuid}`, track.cover_url)"
                        :alt="track.title"
                        class="size-full object-cover"
                        @error="brokenCovers[`trk:${track.track_uuid}`] = true"
                      />
                      <UIcon v-else name="i-material-symbols:music-note-rounded" class="size-4 text-muted" aria-hidden="true" />
                    </div>
                    <div class="min-w-0">
                      <p class="font-track truncate">{{ track.title }}</p>
                      <p class="text-sm text-muted truncate">
                        {{ track.artist }}<span v-if="track.album"> · {{ track.album }}</span>
                      </p>
                    </div>
                  </div>
                  <div class="flex items-center gap-2 shrink-0">
                    <span class="text-xs text-muted tabular-nums">{{ formatTime(track.duration) }}</span>
                    <UIcon name="i-material-symbols:play-arrow-rounded" class="size-5 text-primary" aria-hidden="true" />
                  </div>
                </button>
              </div>
            </section>

            <div
              v-if="!loading && !matchedArtists.length && !matchedAlbums.length && !matchedTracks.length"
              class="py-6 text-center text-sm text-muted"
            >
              No matches found for "{{ query.trim() }}".
            </div>
          </template>
        </template>
      </div>
    </template>

    <template #footer>
      <div class="flex flex-wrap items-center justify-between gap-3 w-full text-xs text-muted">
        <div class="flex flex-wrap items-center gap-x-4 gap-y-1">
          <span class="inline-flex items-center gap-1">
            <UKbd size="sm">↑</UKbd>
            <UKbd size="sm">↓</UKbd>
            Navigate
          </span>
          <span class="inline-flex items-center gap-1">
            <UKbd size="sm">Enter</UKbd>
            Open / Play
          </span>
          <span class="inline-flex items-center gap-1">
            <UKbd size="sm">Esc</UKbd>
            Close
          </span>
        </div>
        <UButton
          v-if="query.trim()"
          size="xs"
          color="neutral"
          variant="ghost"
          @click="openFullSearch"
        >
          View all results
        </UButton>
      </div>
    </template>
  </UModal>
</template>
