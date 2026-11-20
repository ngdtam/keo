<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { apiGet, apiPostJson } from '../api'
import SongList, { type SongItem } from '../components/SongList.vue'

interface SearchAlbum {
  rg_id: string
  title: string
  artist: string
  primary_type: string
  first_release_date: string
  cover_url: string
  in_library?: boolean
}

interface SearchResponse {
  source: 'musicbrainz' | 'ytm'
  songs: SongItem[]
  albums: SearchAlbum[]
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

const route = useRoute()
const router = useRouter()
const toast = useToast()

const query = ref('')
const source = ref<'musicbrainz' | 'ytm'>(
  route.query.source === 'ytm' ? 'ytm' : 'musicbrainz',
)
const searchInput = ref<{ inputRef?: HTMLInputElement | null } | null>(null)

onMounted(async () => {
  await nextTick()
  searchInput.value?.inputRef?.focus()
})

const suggestions = ref<string[]>([])
const songs = ref<SongItem[]>([])
const albums = ref<SearchAlbum[]>([])
const activeSource = ref<'musicbrainz' | 'ytm'>('musicbrainz')
const searching = ref(false)
const hasSearched = ref(false)
const error = ref('')

const brokenCovers = reactive<Record<string, boolean>>({})
const addingAlbum = reactive<Record<string, boolean>>({})
const addedAlbum = reactive<Record<string, boolean>>({})

const albumModalOpen = ref(false)
const modalAlbum = ref<SearchAlbum | null>(null)
const modalTracks = ref<ReleaseGroupTrack[]>([])
const modalLoading = ref(false)
const modalError = ref('')
const queueingTrackId = ref('')
const addingTrackId = ref('')
const addedTrackIds = reactive<Record<string, boolean>>({})

let suggestTimer: ReturnType<typeof setTimeout> | undefined

onBeforeUnmount(() => {
  if (suggestTimer) clearTimeout(suggestTimer)
})

watch(query, (val) => {
  if (suggestTimer) clearTimeout(suggestTimer)
  const trimmed = val.trim()
  if (!trimmed) {
    suggestions.value = []
    return
  }
  suggestTimer = setTimeout(async () => {
    try {
      suggestions.value = await apiGet<string[]>(
        `/api/suggestions?q=${encodeURIComponent(trimmed)}`,
      )
    } catch {
      suggestions.value = []
    }
  }, 250)
})

async function runSearch(q: string, src: 'musicbrainz' | 'ytm') {
  searching.value = true
  error.value = ''
  hasSearched.value = true
  try {
    const params = new URLSearchParams({ q, source: src })
    const res = await apiGet<SearchResponse>(`/api/search?${params}`)
    activeSource.value = res.source
    songs.value = res.songs ?? []
    albums.value = res.albums ?? []
  } catch (err) {
    songs.value = []
    albums.value = []
    error.value = err instanceof Error ? err.message : 'Search failed'
  } finally {
    searching.value = false
  }
}

watch(
  () => [route.query.q, route.query.source] as const,
  ([val, srcVal]) => {
    const q = typeof val === 'string' ? val.trim() : ''
    const nextSource: 'musicbrainz' | 'ytm' = srcVal === 'ytm' ? 'ytm' : 'musicbrainz'
    query.value = q
    source.value = nextSource
    if (q) {
      runSearch(q, nextSource)
    } else {
      songs.value = []
      albums.value = []
      error.value = ''
      hasSearched.value = false
    }
  },
  { immediate: true },
)

function submitSearch() {
  const q = query.value.trim()
  if (!q) {
    router.push({ path: '/search', query: source.value === 'ytm' ? { source: 'ytm' } : {} })
    return
  }
  const currentQ = typeof route.query.q === 'string' ? route.query.q.trim() : ''
  const currentSource = route.query.source === 'ytm' ? 'ytm' : 'musicbrainz'
  if (q === currentQ && source.value === currentSource) {
    runSearch(q, source.value)
  } else {
    router.push({
      path: '/search',
      query: source.value === 'ytm' ? { q, source: 'ytm' } : { q },
    })
  }
}

function setSource(next: 'musicbrainz' | 'ytm') {
  if (source.value === next) return
  source.value = next
  const q = query.value.trim()
  if (q) {
    router.push({
      path: '/search',
      query: next === 'ytm' ? { q, source: 'ytm' } : { q },
    })
  }
}

async function addAlbumToLibrary(album: SearchAlbum) {
  addingAlbum[album.rg_id] = true
  try {
    await apiPostJson('/api/library/albums', {
      rg_id: album.rg_id,
      album: album.title,
      artist: album.artist,
      album_type: album.primary_type,
      cover_url: album.cover_url,
    })
    addedAlbum[album.rg_id] = true
    toast.add({ title: `Added ${album.title} to library`, color: 'success' })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to add album',
      color: 'error',
    })
  } finally {
    addingAlbum[album.rg_id] = false
  }
}

async function openAlbumTracks(album: SearchAlbum) {
  modalAlbum.value = album
  albumModalOpen.value = true
  modalLoading.value = true
  modalError.value = ''
  modalTracks.value = []
  try {
    const res = await apiGet<{ rg_id: string; tracks: ReleaseGroupTrack[] }>(
      `/api/library/release-group/${encodeURIComponent(album.rg_id)}/tracks`,
    )
    modalTracks.value = res.tracks ?? []
  } catch (err) {
    modalError.value = err instanceof Error ? err.message : 'Failed to load album tracks'
  } finally {
    modalLoading.value = false
  }
}

async function addTrackToLibrary(track: ReleaseGroupTrack) {
  const key = track.recording_id || track.title
  addingTrackId.value = key
  try {
    await apiPostJson('/api/library/tracks', {
      title: track.title,
      artist: track.artist,
      recording_id: track.recording_id || undefined,
      album: track.album || modalAlbum.value?.title || null,
      album_type: track.album_type || modalAlbum.value?.primary_type || null,
      mb_release_group_id: track.rg_id || modalAlbum.value?.rg_id || null,
      cover_url: track.cover_url || modalAlbum.value?.cover_url || null,
    })
    addedTrackIds[key] = true
    toast.add({ title: `Added ${track.title} to library`, color: 'success' })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to add track',
      color: 'error',
    })
  } finally {
    addingTrackId.value = ''
  }
}

async function queueTrack(track: ReleaseGroupTrack) {
  const key = track.recording_id || track.title
  queueingTrackId.value = key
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
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to queue track',
      color: 'error',
    })
  } finally {
    queueingTrackId.value = ''
  }
}
</script>

<template>
  <UDashboardPanel id="search">
    <template #header>
      <UDashboardNavbar title="Search" />
      <UDashboardToolbar>
        <form class="flex flex-wrap items-center gap-2 w-full" @submit.prevent="submitSearch">
          <UInput
            ref="searchInput"
            v-model="query"
            placeholder="Search albums or songs..."
            icon="i-lucide-search"
            list="search-suggestions"
            class="flex-1 min-w-48"
          />
          <datalist id="search-suggestions">
            <option v-for="item in suggestions" :key="item" :value="item" />
          </datalist>
          <UFieldGroup size="sm">
            <UButton
              type="button"
              :color="source === 'musicbrainz' ? 'primary' : 'neutral'"
              :variant="source === 'musicbrainz' ? 'solid' : 'outline'"
              @click="setSource('musicbrainz')"
            >
              MusicBrainz
            </UButton>
            <UButton
              type="button"
              :color="source === 'ytm' ? 'primary' : 'neutral'"
              :variant="source === 'ytm' ? 'solid' : 'outline'"
              @click="setSource('ytm')"
            >
              YouTube Music
            </UButton>
          </UFieldGroup>
          <UButton type="submit" color="primary" :loading="searching">
            Search
          </UButton>
        </form>
      </UDashboardToolbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-6">
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />
        <p v-if="searching" class="text-sm text-muted">Searching...</p>
        <template v-else-if="hasSearched">
          <p
            v-if="albums.length === 0 && songs.length === 0"
            class="text-sm text-muted"
          >
            No results found.
          </p>

          <section v-if="albums.length > 0" class="flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <h2 class="text-sm font-semibold text-highlighted">Albums</h2>
              <span class="text-xs text-muted">{{ albums.length }} found</span>
            </div>
            <div class="grid gap-4 grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
              <div
                v-for="album in albums"
                :key="album.rg_id"
                class="flex flex-col overflow-hidden rounded-lg border border-default bg-elevated/40"
              >
                <div class="aspect-square w-full overflow-hidden bg-muted">
                  <img
                    v-if="album.cover_url && !brokenCovers[album.rg_id]"
                    :src="album.cover_url"
                    :alt="album.title"
                    loading="lazy"
                    class="h-full w-full object-cover"
                    @error="brokenCovers[album.rg_id] = true"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-muted">
                    <UIcon name="i-lucide-disc-3" class="size-10" />
                  </div>
                </div>
                <div class="flex flex-1 flex-col gap-1 p-2.5">
                  <p class="truncate text-sm font-medium" :title="album.title">{{ album.title }}</p>
                  <p class="truncate text-xs text-muted" :title="album.artist">{{ album.artist }}</p>
                  <p class="text-[11px] text-muted">
                    {{ album.primary_type || 'Album' }}
                    <template v-if="album.first_release_date"> · {{ album.first_release_date.slice(0, 4) }}</template>
                  </p>
                  <div class="mt-auto flex flex-wrap items-center gap-1.5 pt-2">
                    <UButton
                      size="xs"
                      color="primary"
                      variant="soft"
                      :disabled="album.in_library || addedAlbum[album.rg_id] || addingAlbum[album.rg_id]"
                      :loading="addingAlbum[album.rg_id]"
                      @click="addAlbumToLibrary(album)"
                    >
                      {{ album.in_library || addedAlbum[album.rg_id] ? 'In library' : 'Add to library' }}
                    </UButton>
                    <UButton
                      size="xs"
                      color="neutral"
                      variant="ghost"
                      @click="openAlbumTracks(album)"
                    >
                      View tracks
                    </UButton>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section v-if="songs.length > 0" class="flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <h2 class="text-sm font-semibold text-highlighted">
                Songs
                <span v-if="activeSource === 'ytm'" class="ml-1 text-xs font-normal text-muted">(YouTube Music)</span>
              </h2>
              <span class="text-xs text-muted">{{ songs.length }} found</span>
            </div>
            <SongList :songs="songs" empty-text="No songs found." />
          </section>
        </template>
      </div>

      <UModal
        v-model:open="albumModalOpen"
        :title="modalAlbum ? `${modalAlbum.title} — ${modalAlbum.artist}` : 'Album tracks'"
        :ui="{ content: 'sm:max-w-2xl' }"
      >
        <template #body>
          <div class="flex flex-col gap-3">
            <div v-if="modalAlbum" class="flex items-center justify-between gap-3">
              <p class="text-xs text-muted">
                {{ modalAlbum.primary_type || 'Album' }}
                <template v-if="modalAlbum.first_release_date"> · {{ modalAlbum.first_release_date.slice(0, 4) }}</template>
              </p>
              <UButton
                size="xs"
                color="primary"
                :disabled="addedAlbum[modalAlbum.rg_id] || addingAlbum[modalAlbum.rg_id]"
                :loading="addingAlbum[modalAlbum.rg_id]"
                @click="addAlbumToLibrary(modalAlbum)"
              >
                {{ addedAlbum[modalAlbum.rg_id] ? 'Added to library' : 'Add album to library' }}
              </UButton>
            </div>

            <UAlert v-if="modalError" color="error" variant="subtle" :description="modalError" />
            <div v-else-if="modalLoading" class="py-8 text-center text-sm text-muted">
              Loading tracks from MusicBrainz...
            </div>
            <div v-else-if="modalTracks.length === 0" class="py-6 text-center text-sm text-muted">
              No tracks found for this release group.
            </div>
            <div v-else class="max-h-96 divide-y divide-default overflow-y-auto rounded-lg border border-default">
              <div
                v-for="track in modalTracks"
                :key="track.recording_id || `${track.track_number}-${track.title}`"
                class="flex items-center justify-between gap-3 px-3 py-2 text-sm"
              >
                <div class="min-w-0 flex-1">
                  <p class="truncate font-medium">
                    <span v-if="track.track_number" class="mr-1.5 text-xs text-muted">{{ track.track_number }}.</span>
                    {{ track.title }}
                  </p>
                  <p class="truncate text-xs text-muted">{{ track.artist }}</p>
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
                      :disabled="addedTrackIds[track.recording_id || track.title] || addingTrackId === (track.recording_id || track.title)"
                      :loading="addingTrackId === (track.recording_id || track.title)"
                      @click="addTrackToLibrary(track)"
                    >
                      {{ addedTrackIds[track.recording_id || track.title] ? 'Added' : 'Add' }}
                    </UButton>
                    <UButton
                      size="xs"
                      color="primary"
                      variant="soft"
                      :loading="queueingTrackId === (track.recording_id || track.title)"
                      @click="queueTrack(track)"
                    >
                      Download
                    </UButton>
                  </template>
                </div>
              </div>
            </div>
          </div>
        </template>
      </UModal>
    </template>
  </UDashboardPanel>
</template>
