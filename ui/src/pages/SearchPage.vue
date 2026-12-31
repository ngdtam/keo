<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { apiGet, apiPostJson } from '../api'
import SongList, { type SongItem } from '../components/SongList.vue'
import AlbumDetailSlideover, { type AlbumSlideoverTrack } from '../components/AlbumDetailSlideover.vue'

interface SearchAlbum {
  rg_id: string
  title: string
  artist: string
  primary_type: string
  first_release_date: string
  cover_url: string
  in_library?: boolean
}

interface SearchArtist {
  artist_id: string
  name: string
  picture_url: string
  nb_album: number
  nb_fan: number
  in_library?: boolean
}

interface SearchResponse {
  source: 'deezer' | 'musicbrainz' | 'ytm'
  songs: SongItem[]
  albums: SearchAlbum[]
  artists?: SearchArtist[]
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

const route = useRoute()
const router = useRouter()
const toast = useToast()

const query = ref('')
const source = ref<'deezer' | 'ytm'>(
  route.query.source === 'ytm' ? 'ytm' : 'deezer',
)
const searchInput = ref<{ inputRef?: HTMLInputElement | null } | null>(null)

onMounted(async () => {
  await nextTick()
  searchInput.value?.inputRef?.focus()
})

const suggestions = ref<string[]>([])
const songs = ref<SongItem[]>([])
const albums = ref<SearchAlbum[]>([])
const artists = ref<SearchArtist[]>([])
const activeSource = ref<'deezer' | 'musicbrainz' | 'ytm'>('deezer')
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

const slideoverTracks = computed<(AlbumSlideoverTrack & { raw: ReleaseGroupTrack })[]>(() =>
  modalTracks.value.map((track) => ({
    key: track.recording_id || `${track.track_number}-${track.title}`,
    trackNumber: track.track_number,
    title: track.title,
    artist: track.artist,
    raw: track,
  })),
)

let suggestTimer: ReturnType<typeof setTimeout> | undefined
let suggestAbort: AbortController | undefined
let searchAbort: AbortController | undefined

onBeforeUnmount(() => {
  if (suggestTimer) clearTimeout(suggestTimer)
  suggestAbort?.abort()
  searchAbort?.abort()
})

watch(query, (val) => {
  if (suggestTimer) clearTimeout(suggestTimer)
  suggestAbort?.abort()
  const trimmed = val.trim()
  if (!trimmed || source.value !== 'ytm') {
    suggestions.value = []
    return
  }
  suggestTimer = setTimeout(async () => {
    const controller = new AbortController()
    suggestAbort = controller
    try {
      suggestions.value = await apiGet<string[]>(
        `/api/suggestions?q=${encodeURIComponent(trimmed)}`,
        controller.signal,
      )
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') return
      suggestions.value = []
    }
  }, 250)
})

async function runSearch(q: string, src: 'deezer' | 'ytm') {
  searchAbort?.abort()
  const controller = new AbortController()
  searchAbort = controller
  searching.value = true
  error.value = ''
  hasSearched.value = true
  try {
    const params = new URLSearchParams({ q, source: src })
    const res = await apiGet<SearchResponse>(`/api/search?${params}`, controller.signal)
    activeSource.value = res.source
    songs.value = res.songs ?? []
    albums.value = res.albums ?? []
    artists.value = res.artists ?? []
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') return
    songs.value = []
    albums.value = []
    artists.value = []
    error.value = err instanceof Error ? err.message : 'Search failed'
  } finally {
    if (searchAbort === controller) {
      searching.value = false
    }
  }
}

watch(
  () => [route.query.q, route.query.source] as const,
  ([val, srcVal]) => {
    const q = typeof val === 'string' ? val.trim() : ''
    const nextSource: 'deezer' | 'ytm' = srcVal === 'ytm' ? 'ytm' : 'deezer'
    query.value = q
    source.value = nextSource
    if (q) {
      runSearch(q, nextSource)
    } else {
      songs.value = []
      albums.value = []
      artists.value = []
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
  const currentSource = route.query.source === 'ytm' ? 'ytm' : 'deezer'
  if (q === currentQ && source.value === currentSource) {
    runSearch(q, source.value)
  } else {
    router.push({
      path: '/search',
      query: source.value === 'ytm' ? { q, source: 'ytm' } : { q },
    })
  }
}

function setSource(next: 'deezer' | 'ytm') {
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
      deezer_album_id: track.rg_id || modalAlbum.value?.rg_id || null,
      cover_url: track.cover_url || modalAlbum.value?.cover_url || null,
      track_number: track.track_number ?? null,
      disc_number: track.disc_number ?? 1,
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
    toast.add({
      title: `Queued ${track.title}`,
      color: 'success',
      actions: [{ label: 'View activity', to: '/activity', variant: 'outline', color: 'neutral' }],
    })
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
            id="search-query"
            ref="searchInput"
            v-model="query"
            name="q"
            placeholder="Search artists, albums, or songs..."
            icon="i-material-symbols:search-rounded"
            list="search-suggestions"
            class="flex-1 min-w-48"
          />
          <datalist id="search-suggestions">
            <option v-for="item in suggestions" :key="item" :value="item" />
          </datalist>
          <UFieldGroup size="lg">
            <UButton
              type="button"
              :color="source === 'deezer' ? 'primary' : 'neutral'"
              :variant="source === 'deezer' ? 'solid' : 'outline'"
              @click="setSource('deezer')"
            >
              Deezer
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
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <div v-if="searching" class="space-y-4">
          <div class="grid gap-4 grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            <div v-for="n in 5" :key="n" class="space-y-2">
              <USkeleton class="aspect-square w-full rounded-lg" />
              <USkeleton class="h-4 w-3/4" />
              <USkeleton class="h-3 w-1/2" />
            </div>
          </div>
          <div class="space-y-2">
            <USkeleton v-for="n in 4" :key="n" class="h-14 w-full rounded-lg" />
          </div>
        </div>

        <template v-else-if="hasSearched">
          <UEmpty
            v-if="artists.length === 0 && albums.length === 0 && songs.length === 0"
            icon="i-material-symbols:search-off-rounded"
            title="No results found"
            description="Try a different search term or switch between Deezer and YouTube Music."
            variant="subtle"
          />

          <section v-if="artists.length > 0" class="flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <h2 class="text-sm font-semibold text-highlighted">Artists</h2>
              <span class="text-xs text-muted tabular-nums">{{ artists.length }} found</span>
            </div>
            <div class="grid gap-4 grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6">
              <button
                v-for="artist in artists"
                :key="artist.artist_id"
                type="button"
                class="group flex flex-col items-center gap-2 rounded-lg border border-default bg-elevated/40 p-3 text-center transition-all duration-150 hover:-translate-y-0.5 hover:border-primary/50 cursor-pointer"
                @click="router.push({ path: '/library', query: { artist: artist.name, check: '1' } })"
              >
                <div class="size-20 overflow-hidden rounded-full bg-muted shrink-0">
                  <img
                    v-if="artist.picture_url && !brokenCovers[`art:${artist.artist_id}`]"
                    :src="artist.picture_url"
                    :alt="artist.name"
                    loading="lazy"
                    class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.03]"
                    @error="brokenCovers[`art:${artist.artist_id}`] = true"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-muted">
                    <UIcon name="i-material-symbols:person-outline-rounded" class="size-8" />
                  </div>
                </div>
                <div class="w-full min-w-0 space-y-0.5">
                  <p class="truncate font-track" :title="artist.name">{{ artist.name }}</p>
                  <p class="text-xs text-muted tabular-nums">
                    {{ artist.nb_album > 0 ? `${artist.nb_album} releases` : 'Artist' }}
                  </p>
                </div>
                <UBadge v-if="artist.in_library" color="success" variant="soft">
                  In library
                </UBadge>
              </button>
            </div>
          </section>

          <section v-if="albums.length > 0" class="flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <h2 class="text-sm font-semibold text-highlighted">Albums</h2>
              <span class="text-xs text-muted tabular-nums">{{ albums.length }} found</span>
            </div>
            <div class="grid gap-4 grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
              <div
                v-for="album in albums"
                :key="album.rg_id"
                class="group flex flex-col overflow-hidden rounded-lg border border-default bg-elevated/40 transition-all duration-150 hover:-translate-y-0.5 hover:border-primary/50"
              >
                <div class="aspect-square w-full overflow-hidden bg-muted">
                  <img
                    v-if="album.cover_url && !brokenCovers[album.rg_id]"
                    :src="album.cover_url"
                    :alt="album.title"
                    loading="lazy"
                    class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.03]"
                    @error="brokenCovers[album.rg_id] = true"
                  />
                  <div v-else class="flex h-full w-full items-center justify-center text-muted">
                    <UIcon name="i-material-symbols:album-outline" class="size-10" />
                  </div>
                </div>
                <div class="flex flex-1 flex-col gap-1 p-2.5">
                  <p class="truncate font-track" :title="album.title">{{ album.title }}</p>
                  <p class="truncate text-sm text-muted" :title="album.artist">{{ album.artist }}</p>
                  <p class="text-xs text-muted tabular-nums">
                    {{ album.primary_type || 'Album' }}
                    <template v-if="album.first_release_date"> · {{ album.first_release_date.slice(0, 4) }}</template>
                  </p>
                  <div class="mt-auto flex flex-wrap items-center gap-1.5 pt-2">
                    <UButton
                      size="md"
                      color="primary"
                      variant="soft"
                      :disabled="album.in_library || addedAlbum[album.rg_id] || addingAlbum[album.rg_id]"
                      :loading="addingAlbum[album.rg_id]"
                      @click="addAlbumToLibrary(album)"
                    >
                      {{ album.in_library || addedAlbum[album.rg_id] ? 'In library' : 'Add to library' }}
                    </UButton>
                    <UButton
                      size="md"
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
              <span class="text-xs text-muted tabular-nums">{{ songs.length }} found</span>
            </div>
            <SongList :songs="songs" empty-text="No songs found." />
          </section>
        </template>

        <UEmpty
          v-else
          icon="i-material-symbols:search-rounded"
          title="Search music to add or download"
          description="Look up artists, albums, or tracks on Deezer and YouTube Music."
          variant="naked"
          class="py-12"
          :actions="[
            { label: 'Browse charts', to: '/charts', color: 'neutral', variant: 'outline' },
            { label: 'Explore moods', to: '/moods', color: 'neutral', variant: 'outline' },
          ]"
        />
      </div>

      <AlbumDetailSlideover
        v-model:open="albumModalOpen"
        :title="modalAlbum?.title ?? 'Album tracks'"
        :artist="modalAlbum?.artist ?? ''"
        :cover-url="modalAlbum?.cover_url ?? ''"
        :subtitle="modalAlbum ? `${modalAlbum.primary_type || 'Album'}${modalAlbum.first_release_date ? ` · ${modalAlbum.first_release_date.slice(0, 4)}` : ''}` : ''"
        :loading="modalLoading"
        :error="modalError"
        empty-text="No tracks found for this release group."
        :tracks="slideoverTracks"
      >
        <template #header-action>
          <UButton
            v-if="modalAlbum"
            size="lg"
            color="primary"
            :disabled="modalAlbum.in_library || addedAlbum[modalAlbum.rg_id] || addingAlbum[modalAlbum.rg_id]"
            :loading="addingAlbum[modalAlbum.rg_id]"
            @click="addAlbumToLibrary(modalAlbum)"
          >
            {{ modalAlbum.in_library || addedAlbum[modalAlbum.rg_id] ? 'In library' : 'Add album to library' }}
          </UButton>
        </template>

        <template #track-actions="{ track }">
          <UBadge
            v-if="(track as typeof slideoverTracks[number]).raw.owned"
            color="success"
            variant="soft"
          >
            Owned
          </UBadge>
          <UBadge
            v-else-if="(track as typeof slideoverTracks[number]).raw.active"
            color="warning"
            variant="soft"
          >
            Queued
          </UBadge>
          <template v-else>
            <UButton
              size="md"
              color="neutral"
              variant="outline"
              :disabled="
                addedTrackIds[(track as typeof slideoverTracks[number]).raw.recording_id || track.title] ||
                addingTrackId === ((track as typeof slideoverTracks[number]).raw.recording_id || track.title)
              "
              :loading="addingTrackId === ((track as typeof slideoverTracks[number]).raw.recording_id || track.title)"
              @click="addTrackToLibrary((track as typeof slideoverTracks[number]).raw)"
            >
              {{ addedTrackIds[(track as typeof slideoverTracks[number]).raw.recording_id || track.title] ? 'Added' : 'Add' }}
            </UButton>
            <UButton
              size="md"
              color="primary"
              variant="soft"
              :loading="queueingTrackId === ((track as typeof slideoverTracks[number]).raw.recording_id || track.title)"
              @click="queueTrack((track as typeof slideoverTracks[number]).raw)"
            >
              Download
            </UButton>
          </template>
        </template>
      </AlbumDetailSlideover>
    </template>
  </UDashboardPanel>
</template>
