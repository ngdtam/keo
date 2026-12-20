<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { apiGet } from '../api'
import SongList, { type SongItem } from '../components/SongList.vue'

interface PlaylistRef {
  playlist_id: string
  title: string
  thumbnail_url?: string | null
  subtitle?: string
}

interface ChartArtistRef {
  channel_id: string
  name: string
  thumbnail_url?: string | null
  subscribers?: string
  rank?: string
  trend?: string
}

interface MoodRef {
  params: string
  title: string
}

type Mode = 'playlists' | 'moods' | 'songs'

const route = useRoute()

const mode = ref<Mode>('playlists')
const title = ref('Browse')
const loading = ref(false)
const error = ref('')
const playlists = ref<PlaylistRef[]>([])
const artists = ref<ChartArtistRef[]>([])
const moodSections = ref<Record<string, MoodRef[]>>({})
const songs = ref<SongItem[]>([])
const brokenThumbs = ref<Record<string, boolean>>({})

const isMoodDetail = computed(() => route.path.startsWith('/moods/'))

function markThumbBroken(url: string) {
  if (url) {
    brokenThumbs.value = { ...brokenThumbs.value, [url]: true }
  }
}

function trendIcon(trend?: string): string {
  if (trend === 'up') return 'i-material-symbols:trending-up-rounded'
  if (trend === 'down') return 'i-material-symbols:trending-down-rounded'
  return 'i-material-symbols:trending-flat-rounded'
}

function trendClass(trend?: string): string {
  if (trend === 'up') return 'text-success'
  if (trend === 'down') return 'text-error'
  return 'text-muted'
}

async function load() {
  loading.value = true
  error.value = ''
  playlists.value = []
  artists.value = []
  moodSections.value = {}
  songs.value = []
  brokenThumbs.value = {}

  try {
    if (route.path === '/charts') {
      mode.value = 'playlists'
      title.value = 'Charts'
      const res = await apiGet<{
        country: string
        label: string
        playlists: PlaylistRef[]
        artists?: ChartArtistRef[]
      }>('/api/charts')
      title.value = res.label ? `${res.label} charts` : 'Charts'
      playlists.value = res.playlists
      artists.value = res.artists ?? []
    } else if (route.path === '/moods') {
      mode.value = 'moods'
      title.value = 'Moods & genres'
      moodSections.value = await apiGet<Record<string, MoodRef[]>>('/api/moods')
    } else if (route.path.startsWith('/moods/')) {
      mode.value = 'playlists'
      const queryTitle = typeof route.query.title === 'string' ? route.query.title.trim() : ''
      title.value = queryTitle || 'Mood playlists'
      const params = String(route.params.params ?? '')
      playlists.value = await apiGet<PlaylistRef[]>(
        `/api/moods/${encodeURIComponent(params)}`,
      )
    } else if (route.path.startsWith('/playlists/')) {
      mode.value = 'songs'
      title.value = 'Playlist'
      const id = String(route.params.id ?? '')
      const res = await apiGet<{ title: string; songs: SongItem[] }>(
        `/api/playlists/${encodeURIComponent(id)}`,
      )
      title.value = res.title || 'Playlist'
      songs.value = res.songs
    } else if (route.path.endsWith('/radio')) {
      mode.value = 'songs'
      title.value = 'Radio'
      const videoId = String(route.params.videoId ?? '')
      songs.value = await apiGet<SongItem[]>(
        `/api/songs/${encodeURIComponent(videoId)}/radio`,
      )
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load page'
  } finally {
    loading.value = false
  }
}

watch(() => route.fullPath, load, { immediate: true })
</script>

<template>
  <UDashboardPanel id="browse">
    <template #header>
      <UDashboardNavbar :title="title">
        <template v-if="isMoodDetail" #right>
          <UButton
            to="/moods"
            variant="outline"
            color="neutral"
            size="md"
            icon="i-material-symbols:arrow-back-rounded"
          >
            All moods
          </UButton>
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-6">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <div v-if="loading" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          <USkeleton v-for="n in 10" :key="n" class="aspect-square w-full rounded-[4px]" />
        </div>

        <template v-else-if="!error">
          <template v-if="mode === 'playlists'">
            <UEmpty
              v-if="playlists.length === 0 && artists.length === 0"
              icon="i-material-symbols:queue-music-rounded"
              title="No playlists found"
              variant="subtle"
            />
            <template v-else>
              <section v-if="playlists.length > 0" class="flex flex-col gap-3">
                <h2 v-if="artists.length > 0" class="text-base font-semibold">Charts & playlists</h2>
                <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
                  <RouterLink
                    v-for="p in playlists"
                    :key="p.playlist_id"
                    :to="`/playlists/${encodeURIComponent(p.playlist_id)}`"
                    class="group flex flex-col gap-2"
                  >
                    <div class="relative aspect-square w-full overflow-hidden rounded-[4px] bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:shadow-md group-hover:ring-primary/40">
                      <img
                        v-if="p.thumbnail_url && !brokenThumbs[p.thumbnail_url]"
                        :src="p.thumbnail_url"
                        :alt="p.title || p.playlist_id"
                        loading="lazy"
                        class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-[1.03]"
                        @error="markThumbBroken(p.thumbnail_url)"
                      />
                      <div v-else class="flex h-full w-full items-center justify-center text-muted">
                        <UIcon name="i-material-symbols:queue-music-rounded" class="size-10" />
                      </div>
                    </div>
                    <div class="min-w-0">
                      <p class="truncate font-track leading-snug text-highlighted group-hover:text-primary transition-colors">
                        {{ p.title || p.playlist_id }}
                      </p>
                      <p v-if="p.subtitle" class="line-clamp-2 text-xs text-muted mt-0.5">
                        {{ p.subtitle }}
                      </p>
                    </div>
                  </RouterLink>
                </div>
              </section>

              <section v-if="artists.length > 0" class="flex flex-col gap-3">
                <h2 class="text-base font-semibold">Top artists</h2>
                <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
                  <RouterLink
                    v-for="a in artists"
                    :key="a.channel_id"
                    :to="`/library?artist=${encodeURIComponent(a.name)}&check=1`"
                    class="group flex flex-col items-center gap-2 rounded-[4px] border border-default p-3 text-center transition-all duration-150 hover:-translate-y-0.5 hover:border-primary/40 hover:bg-elevated/60"
                  >
                    <div class="relative size-24 overflow-hidden rounded-full bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10">
                      <img
                        v-if="a.thumbnail_url && !brokenThumbs[a.thumbnail_url]"
                        :src="a.thumbnail_url"
                        :alt="a.name"
                        loading="lazy"
                        class="h-full w-full object-cover transition-transform duration-200 group-hover:scale-105"
                        @error="markThumbBroken(a.thumbnail_url)"
                      />
                      <div v-else class="flex h-full w-full items-center justify-center text-muted">
                        <UIcon name="i-material-symbols:person-outline-rounded" class="size-9" />
                      </div>
                    </div>
                    <div class="w-full min-w-0">
                      <div v-if="a.rank || a.trend" class="flex items-center justify-center gap-1 text-xs tabular-nums text-muted mb-0.5">
                        <span v-if="a.rank" class="font-medium text-highlighted">#{{ a.rank }}</span>
                        <UIcon v-if="a.trend" :name="trendIcon(a.trend)" class="size-3.5" :class="trendClass(a.trend)" />
                      </div>
                      <p class="truncate font-track text-sm text-highlighted group-hover:text-primary transition-colors">
                        {{ a.name }}
                      </p>
                      <p v-if="a.subscribers" class="truncate text-xs text-muted">
                        {{ a.subscribers }}
                      </p>
                    </div>
                  </RouterLink>
                </div>
              </section>
            </template>
          </template>

          <div v-else-if="mode === 'moods'" class="flex flex-col gap-6">
            <UEmpty
              v-if="Object.keys(moodSections).length === 0"
              icon="i-material-symbols:auto-awesome-outline-rounded"
              title="No moods available"
              variant="subtle"
            />
            <section v-for="(items, section) in moodSections" :key="section">
              <h2 class="text-base font-semibold mb-2">{{ section }}</h2>
              <div class="flex flex-wrap gap-2">
                <UButton
                  v-for="m in items"
                  :key="m.params"
                  variant="outline"
                  color="neutral"
                  size="md"
                  :to="`/moods/${encodeURIComponent(m.params)}?title=${encodeURIComponent(m.title)}`"
                >
                  {{ m.title }}
                </UButton>
              </div>
            </section>
          </div>

          <SongList v-else :songs="songs" />
        </template>
      </div>
    </template>
  </UDashboardPanel>
</template>
