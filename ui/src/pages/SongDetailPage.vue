<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { BreadcrumbItem, DropdownMenuItem, TableColumn, TabsItem } from '@nuxt/ui'
import { apiDelete, apiGet, apiPostJson } from '../api'
import StatusDot from '../components/StatusDot.vue'

interface SongView {
  href: string
  color: 'green' | 'red' | 'yellow' | 'blue'
  label: string
  artist: string
  album?: string
  title: string
  path: string
  size: number | null
  size_human: string
  can_delete: boolean
  ident: string
  cover: string
  kind: 'spotify' | 'video' | 'song'
  spotify_id?: string
  video_id?: string
  year?: string
  genre?: string
  quality: string
  details: [string, string][]
}

interface JobLine {
  id: number
  status: string
  error: string | null
  source?: string
  artist?: string
  time?: string
  format?: string | null
  premium?: boolean | null
  line: string
}

interface Candidate {
  video_id: string
  title: string
  artists: string[]
  album: string | null
}

interface SongDetailResponse {
  song: SongView
  jobs: JobLine[]
  candidates: Candidate[]
  lyrics?: string
  lyrics_source?: 'lrc' | 'embedded' | ''
}

const route = useRoute()
const router = useRouter()
const toast = useToast()

const kind = computed(() => String(route.params.kind ?? ''))
const ident = computed(() => String(route.params.ident ?? ''))

const data = ref<SongDetailResponse | null>(null)
const error = ref('')
const loading = ref(false)
const busy = ref('')
const retryingId = ref<number | null>(null)
const coverBroken = ref(false)
const pendingDeleteScope = ref<'file' | 'library' | null>(null)
const lyricsDraft = ref('')
const savedLyrics = ref('')
const lyricsSource = ref<'lrc' | 'embedded' | ''>('')
const lyricsDirty = computed(() => lyricsDraft.value !== savedLyrics.value)
const lyricsSourceLabel = computed(() => {
  if (lyricsSource.value === 'lrc') return 'Synced (.lrc)'
  if (lyricsSource.value === 'embedded') return 'Embedded'
  return 'None'
})

type DetailTab = 'overview' | 'lyrics' | 'jobs' | 'link'
const activeTab = ref<DetailTab>('overview')

const detailTabs = computed<TabsItem[]>(() => {
  const items: TabsItem[] = [{ label: 'Overview', value: 'overview' }]
  if (data.value?.song.path) {
    items.push({
      label: 'Lyrics',
      value: 'lyrics',
      badge: lyricsDirty.value
        ? 'Unsaved'
        : lyricsSource.value === 'lrc'
          ? 'LRC'
          : lyricsSource.value === 'embedded'
            ? 'Embedded'
            : undefined,
    })
  }
  const jobCount = data.value?.jobs.length ?? 0
  items.push({
    label: 'Jobs',
    value: 'jobs',
    badge: jobCount > 0 ? String(jobCount) : undefined,
  })
  if (data.value?.song.kind === 'song') {
    items.push({ label: 'Link', value: 'link' })
  }
  return items
})

const confirmDeleteOpen = computed({
  get: () => pendingDeleteScope.value !== null,
  set: (open: boolean) => {
    if (!open) pendingDeleteScope.value = null
  },
})

const radioVideoId = computed(() => {
  if (!data.value) return ''
  return data.value.song.video_id || (data.value.song.kind === 'video' ? data.value.song.ident : '')
})

const audioEl = ref<HTMLAudioElement | null>(null)
const isPlaying = ref(false)
const isMuted = ref(false)
const currentTime = ref(0)
const duration = ref(0)

const streamUrl = computed(() => {
  const s = data.value?.song
  if (!s || !s.path) return ''
  return `/api/library/${encodeURIComponent(s.kind)}/${encodeURIComponent(s.ident)}/stream`
})

const trackIdent = computed(() => {
  const s = data.value?.song
  if (!s) return ''
  return s.video_id || (s.kind === 'video' ? s.ident : '')
})

const trackIdentLabel = computed(() => {
  const id = trackIdent.value
  if (id.startsWith('dz:')) return 'Deezer ID'
  if (id.startsWith('mb:')) return 'MusicBrainz ID'
  return 'Video ID'
})

const heroMeta = computed(() => {
  const s = data.value?.song
  if (!s) return ''
  return [s.year, s.genre, s.quality, s.size_human].filter(Boolean).join(' · ')
})

function formatTime(sec: number): string {
  if (!Number.isFinite(sec) || sec <= 0) return '0:00'
  const mins = Math.floor(sec / 60)
  const secs = Math.floor(sec % 60)
  return `${mins}:${String(secs).padStart(2, '0')}`
}

function togglePlay() {
  const el = audioEl.value
  if (!el) return
  if (el.paused) {
    void el.play().catch(() => {})
  } else {
    el.pause()
  }
}

function toggleMute() {
  const el = audioEl.value
  if (!el) return
  el.muted = !el.muted
  isMuted.value = el.muted
}

function seekAudio(value: number | number[] | undefined) {
  const el = audioEl.value
  const target = Array.isArray(value) ? value[0] : value
  if (!el || typeof target !== 'number') return
  el.currentTime = target
  currentTime.value = target
}

function formatJobSummary(job: JobLine): string {
  const parts: string[] = []
  if (job.source) {
    parts.push(job.source.charAt(0).toUpperCase() + job.source.slice(1))
  }
  if (job.format) {
    parts.push(job.format.toUpperCase())
    if (job.premium !== null && job.premium !== undefined) {
      parts.push(job.premium ? 'Premium' : 'Standard')
    }
  }
  if (job.artist && data.value && job.artist !== data.value.song.artist) {
    parts.push(job.artist)
  }
  return parts.length ? parts.join(' · ') : job.line
}

const primaryArtist = computed(() => {
  const artist = data.value?.song.artist ?? ''
  return artist.split(',')[0]?.trim() || artist.trim()
})

const breadcrumbs = computed<BreadcrumbItem[]>(() => {
  const items: BreadcrumbItem[] = [{ label: 'Library', to: '/library' }]
  if (primaryArtist.value) {
    items.push({
      label: primaryArtist.value,
      to: `/library?artist=${encodeURIComponent(primaryArtist.value)}`,
    })
  }
  items.push({ label: data.value?.song.title || 'Song' })
  return items
})

const moreMenuItems = computed<DropdownMenuItem[][]>(() => {
  if (!data.value?.song.can_delete) return []
  return [
    [
      {
        label: 'Remove file',
        icon: 'i-material-symbols:folder-delete-outline-rounded',
        color: 'error',
        onSelect: () => {
          pendingDeleteScope.value = 'file'
        },
      },
      {
        label: 'Remove from library',
        icon: 'i-material-symbols:delete-outline-rounded',
        color: 'error',
        onSelect: () => {
          pendingDeleteScope.value = 'library'
        },
      },
    ],
  ]
})

const candidateQuery = ref('')
const linkVideoId = ref('')
const linkArtist = ref('')
const linkTitle = ref('')

const jobColumns: TableColumn<JobLine>[] = [
  { accessorKey: 'status', header: 'Status' },
  { accessorKey: 'line', header: 'Details' },
  { accessorKey: 'time', header: 'Date' },
  { id: 'actions', header: '' },
]

function statusColor(color: SongView['color']): 'success' | 'error' | 'warning' | 'info' {
  if (color === 'green') return 'success'
  if (color === 'yellow') return 'warning'
  if (color === 'blue') return 'info'
  return 'error'
}

function jobBadgeColor(status: string): 'success' | 'error' | 'warning' | 'neutral' {
  if (status === 'done' || status === 'completed' || status === 'succeeded') return 'success'
  if (status === 'failed') return 'error'
  if (status === 'running' || status === 'queued') return 'warning'
  return 'neutral'
}

async function copyText(text: string, label: string) {
  if (!text) return
  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(text)
    } else {
      const textarea = document.createElement('textarea')
      textarea.value = text
      textarea.setAttribute('readonly', '')
      textarea.style.position = 'fixed'
      textarea.style.left = '-9999px'
      document.body.appendChild(textarea)
      textarea.select()
      document.execCommand('copy')
      document.body.removeChild(textarea)
    }
    toast.add({ title: `${label} copied`, color: 'success' })
  } catch {
    toast.add({ title: `Failed to copy ${label.toLowerCase()}`, color: 'error' })
  }
}

async function loadDetail(searchQ = '') {
  loading.value = true
  error.value = ''
  coverBroken.value = false
  try {
    const qs = searchQ.trim() ? `?q=${encodeURIComponent(searchQ.trim())}` : ''
    const res = await apiGet<SongDetailResponse>(
      `/api/library/${encodeURIComponent(kind.value)}/${encodeURIComponent(ident.value)}${qs}`,
    )
    data.value = res
    if (
      (activeTab.value === 'lyrics' && !res.song.path) ||
      (activeTab.value === 'link' && res.song.kind !== 'song')
    ) {
      activeTab.value = 'overview'
    }
    savedLyrics.value = res.lyrics ?? ''
    lyricsDraft.value = savedLyrics.value
    lyricsSource.value = res.lyrics_source ?? ''
    if (!linkArtist.value) linkArtist.value = res.song.artist
    if (!linkTitle.value) linkTitle.value = res.song.title
    if (!candidateQuery.value && res.song.kind === 'song') {
      candidateQuery.value = `${res.song.artist} ${res.song.title}`.trim()
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load song'
  } finally {
    loading.value = false
  }
}

async function searchCandidates() {
  await loadDetail(candidateQuery.value)
}

function selectCandidate(candidate: Candidate) {
  linkVideoId.value = candidate.video_id
  linkArtist.value = candidate.artists.join(', ') || linkArtist.value
  linkTitle.value = candidate.title || linkTitle.value
}

async function downloadSong() {
  if (!data.value) return
  busy.value = 'download'
  try {
    if (data.value.song.kind === 'song') {
      await apiPostJson('/api/downloads', {
        video_id: data.value.song.video_id || undefined,
        spotify_id: data.value.song.spotify_id || undefined,
        title: data.value.song.title,
        artists: data.value.song.artist ? [data.value.song.artist] : [],
        allow_missing: true,
      })
    } else {
      await apiPostJson(
        `/api/library/${data.value.song.kind}/${encodeURIComponent(data.value.song.ident)}/download`,
      )
    }
    toast.add({
      title: `Queued ${data.value.song.title}`,
      color: 'success',
      actions: [{ label: 'View activity', to: '/activity', variant: 'outline', color: 'neutral' }],
    })
    await loadDetail()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to queue download',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

async function confirmDeleteSong() {
  if (!data.value || !pendingDeleteScope.value) return
  const scope = pendingDeleteScope.value
  busy.value = `delete-${scope}`
  try {
    await apiDelete(
      `/api/library/${data.value.song.kind}/${encodeURIComponent(data.value.song.ident)}?scope=${encodeURIComponent(scope)}`,
    )
    toast.add({
      title: scope === 'file' ? 'File moved to trash' : 'Removed from library',
      color: 'success',
    })
    pendingDeleteScope.value = null
    await router.push('/library')
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Delete failed',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

async function linkSong() {
  if (!data.value) return
  busy.value = 'link'
  try {
    await apiPostJson(`/api/library/song/${encodeURIComponent(data.value.song.ident)}/link`, {
      video_id: linkVideoId.value.trim(),
      artist: linkArtist.value.trim(),
      title: linkTitle.value.trim(),
    })
    toast.add({ title: 'Song linked', color: 'success' })
    await router.push(`/library/video/${encodeURIComponent(linkVideoId.value.trim())}`)
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to link song',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

async function retryJob(jobId: number) {
  retryingId.value = jobId
  try {
    await apiPostJson(`/api/jobs/${jobId}/retry`)
    toast.add({ title: 'Job retried', color: 'success' })
    await loadDetail()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Retry failed',
      color: 'error',
    })
  } finally {
    retryingId.value = null
  }
}

async function saveLyrics() {
  if (!data.value) return
  busy.value = 'lyrics-save'
  try {
    const res = await apiPostJson<{ ok: boolean; lyrics: string; lyrics_source: 'lrc' | 'embedded' | '' }>(
      `/api/library/${encodeURIComponent(data.value.song.kind)}/${encodeURIComponent(data.value.song.ident)}/lyrics`,
      { text: lyricsDraft.value },
    )
    savedLyrics.value = res.lyrics ?? ''
    lyricsDraft.value = savedLyrics.value
    lyricsSource.value = res.lyrics_source ?? ''
    toast.add({
      title: savedLyrics.value ? 'Lyrics saved' : 'Lyrics cleared',
      color: 'success',
    })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to save lyrics',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

async function fetchLyrics() {
  if (!data.value) return
  busy.value = 'lyrics-fetch'
  try {
    const res = await apiPostJson<{ found: boolean; lyrics: string; lyrics_source: 'lrc' | 'embedded' | '' }>(
      `/api/library/${encodeURIComponent(data.value.song.kind)}/${encodeURIComponent(data.value.song.ident)}/lyrics/fetch`,
    )
    if (!res.found) {
      toast.add({ title: 'No lyrics found on LRCLIB', color: 'neutral' })
      return
    }
    savedLyrics.value = res.lyrics ?? ''
    lyricsDraft.value = savedLyrics.value
    lyricsSource.value = res.lyrics_source ?? ''
    toast.add({ title: 'Lyrics fetched and saved', color: 'success' })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to fetch lyrics',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

watch([kind, ident], () => {
  activeTab.value = 'overview'
  linkVideoId.value = ''
  linkArtist.value = ''
  linkTitle.value = ''
  candidateQuery.value = ''
  void loadDetail()
})

watch(streamUrl, () => {
  isPlaying.value = false
  currentTime.value = 0
  duration.value = 0
})

onBeforeUnmount(() => {
  audioEl.value?.pause()
})

onMounted(() => {
  void loadDetail()
})
</script>

<template>
  <UDashboardPanel id="song-detail">
    <template #header>
      <UDashboardNavbar>
        <template #title>
          <UBreadcrumb
            :items="breadcrumbs"
            :ui="{ linkLabel: 'truncate max-w-32 sm:max-w-xs' }"
          />
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="mx-auto flex w-full max-w-4xl flex-col gap-6 py-2">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <template v-if="loading && !data">
          <div class="flex flex-col gap-5 sm:flex-row sm:items-end">
            <USkeleton class="size-36 sm:size-44 rounded-md shrink-0" />
            <div class="flex-1 space-y-3">
              <USkeleton class="h-8 w-64" />
              <USkeleton class="h-4 w-44" />
              <USkeleton class="h-4 w-36" />
              <USkeleton class="h-9 w-full max-w-md rounded-md" />
            </div>
          </div>
          <div class="flex gap-4 border-b border-default pb-2.5">
            <USkeleton class="h-5 w-16" />
            <USkeleton class="h-5 w-14" />
            <USkeleton class="h-5 w-14" />
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-6">
            <USkeleton class="h-10 w-full" />
            <USkeleton class="h-10 w-full" />
            <USkeleton class="h-10 w-full" />
            <USkeleton class="h-10 w-full" />
          </div>
        </template>

        <section v-else-if="data" class="flex flex-col gap-5 sm:flex-row sm:items-end">
          <div class="size-36 sm:size-44 shrink-0 overflow-hidden rounded-md bg-muted ring-1 ring-default shadow-sm">
            <img
              v-if="data.song.cover && !coverBroken"
              :src="data.song.cover"
              :alt="data.song.title"
              class="h-full w-full object-cover"
              @error="coverBroken = true"
            />
            <div v-else class="flex h-full w-full items-center justify-center text-muted">
              <UIcon name="i-material-symbols:music-note-rounded" class="size-12" />
            </div>
          </div>

          <div class="flex flex-1 flex-col gap-3 min-w-0">
            <div class="flex items-start justify-between gap-3">
              <div class="min-w-0">
                <h1 class="font-track-display text-2xl sm:text-3xl tracking-tight break-words leading-tight">
                  {{ data.song.title }}
                </h1>
                <div class="mt-1 flex flex-wrap items-center gap-x-1.5 text-sm text-muted">
                  <RouterLink
                    v-if="primaryArtist"
                    :to="`/library?artist=${encodeURIComponent(primaryArtist)}`"
                    class="font-medium text-toned hover:text-highlighted hover:underline"
                  >
                    {{ data.song.artist }}
                  </RouterLink>
                  <template v-if="data.song.album">
                    <span aria-hidden="true">·</span>
                    <span class="truncate">{{ data.song.album }}</span>
                  </template>
                </div>
              </div>

              <UDropdownMenu v-if="data.song.can_delete" :items="moreMenuItems">
                <UButton
                  variant="ghost"
                  color="neutral"
                  size="md"
                  icon="i-material-symbols:more-horiz"
                  aria-label="More actions"
                  class="shrink-0"
                />
              </UDropdownMenu>
            </div>

            <div class="flex flex-wrap items-center gap-x-3 gap-y-1">
              <StatusDot :tone="statusColor(data.song.color)" :label="data.song.label" />
              <span v-if="heroMeta" class="text-xs text-muted tabular-nums">
                {{ heroMeta }}
              </span>
            </div>

            <div
              v-if="streamUrl || data.song.label === 'Missing' || data.song.label === 'Bookmarked' || radioVideoId"
              class="flex flex-wrap items-center gap-2.5 pt-1"
            >
              <div
                v-if="streamUrl"
                class="flex flex-1 min-w-[240px] max-w-md items-center gap-2.5 rounded-md border bg-elevated/40 px-3 py-1.5 transition-colors"
                :class="isPlaying ? 'border-primary/50' : 'border-default'"
              >
                <audio
                  ref="audioEl"
                  :key="streamUrl"
                  preload="metadata"
                  :src="streamUrl"
                  class="hidden"
                  @loadedmetadata="duration = audioEl?.duration || 0"
                  @durationchange="duration = audioEl?.duration || 0"
                  @timeupdate="currentTime = audioEl?.currentTime || 0"
                  @play="isPlaying = true"
                  @pause="isPlaying = false"
                  @ended="isPlaying = false"
                />
                <UButton
                  size="md"
                  color="primary"
                  variant="solid"
                  :icon="isPlaying ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
                  :aria-label="isPlaying ? 'Pause' : 'Play'"
                  class="rounded-full shrink-0"
                  @click="togglePlay"
                />
                <span v-if="isPlaying" class="keo-eq shrink-0" aria-hidden="true">
                  <span /><span /><span />
                </span>
                <span class="w-10 text-right text-xs text-muted tabular-nums shrink-0">
                  {{ formatTime(currentTime) }}
                </span>
                <USlider
                  :model-value="currentTime"
                  :min="0"
                  :max="duration > 0 ? duration : 1"
                  :step="0.5"
                  :disabled="duration <= 0"
                  size="sm"
                  color="primary"
                  aria-label="Playback position"
                  class="flex-1"
                  @update:model-value="seekAudio"
                />
                <span class="w-10 text-xs text-muted tabular-nums shrink-0">
                  {{ formatTime(duration) }}
                </span>
                <UTooltip :text="isMuted ? 'Unmute' : 'Mute'">
                  <UButton
                    size="md"
                    variant="ghost"
                    color="neutral"
                    :icon="isMuted ? 'i-material-symbols:volume-off-rounded' : 'i-material-symbols:volume-up-rounded'"
                    :aria-label="isMuted ? 'Unmute' : 'Mute'"
                    class="min-h-10 min-w-10 justify-center shrink-0 sm:min-h-0 sm:min-w-0"
                    @click="toggleMute"
                  />
                </UTooltip>
              </div>

              <UButton
                v-if="data.song.label === 'Missing' || data.song.label === 'Bookmarked'"
                size="lg"
                color="primary"
                icon="i-material-symbols:download-rounded"
                :loading="busy === 'download'"
                @click="downloadSong"
              >
                Download
              </UButton>
              <UButton
                v-if="radioVideoId"
                :to="`/songs/${encodeURIComponent(radioVideoId)}/radio`"
                variant="outline"
                color="neutral"
                size="lg"
                icon="i-material-symbols:radio-rounded"
              >
                Radio
              </UButton>
            </div>
          </div>
        </section>

        <div v-if="data" class="border-b border-default">
          <UTabs
            v-model="activeTab"
            :items="detailTabs"
            :content="false"
            variant="link"
            color="primary"
            size="lg"
            :ui="{
              root: 'w-full',
              list: 'border-b-0 -mb-px gap-1',
              trigger: 'px-3 py-2.5 text-sm',
            }"
          />
        </div>

        <div v-if="data && activeTab === 'overview'" class="flex flex-col gap-6">
          <section>
            <h2 class="mb-3 text-sm font-medium text-highlighted">Audio details</h2>

            <dl
              v-if="data.song.details.length"
              class="grid grid-cols-2 gap-x-8 gap-y-4 sm:grid-cols-3 md:grid-cols-4"
            >
              <div v-for="[label, value] in data.song.details" :key="label" class="min-w-0">
                <dt class="text-xs text-muted truncate">{{ label }}</dt>
                <dd class="mt-0.5 text-sm font-medium tabular-nums truncate" :title="value">
                  {{ value }}
                </dd>
              </div>
            </dl>
            <p v-else-if="!data.song.path && !trackIdent" class="text-sm text-muted">
              No audio file details yet.
            </p>
          </section>

          <section v-if="data.song.path || trackIdent" class="border-t border-default pt-5">
            <dl class="divide-y divide-default">
              <div v-if="data.song.path" class="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0">
                <div class="min-w-0">
                  <dt class="text-xs text-muted">Path</dt>
                  <dd class="mt-0.5 font-mono text-sm font-medium text-highlighted break-all">
                    {{ data.song.path }}
                  </dd>
                </div>
                <UButton
                  size="md"
                  variant="ghost"
                  color="neutral"
                  icon="i-material-symbols:content-copy-rounded"
                  aria-label="Copy path"
                  class="shrink-0"
                  @click="copyText(data.song.path, 'Path')"
                />
              </div>
              <div v-if="trackIdent" class="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0">
                <div class="min-w-0">
                  <dt class="text-xs text-muted">{{ trackIdentLabel }}</dt>
                  <dd class="mt-0.5 font-mono text-sm font-medium text-highlighted truncate">
                    {{ trackIdent }}
                  </dd>
                </div>
                <UButton
                  size="md"
                  variant="ghost"
                  color="neutral"
                  icon="i-material-symbols:content-copy-rounded"
                  :aria-label="`Copy ${trackIdentLabel}`"
                  class="shrink-0"
                  @click="copyText(trackIdent, trackIdentLabel)"
                />
              </div>
            </dl>
          </section>
        </div>

        <div v-else-if="data && activeTab === 'lyrics' && data.song.path" class="flex flex-col gap-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-sm text-muted">
              Source: <span class="font-medium text-highlighted">{{ lyricsSourceLabel }}</span>
            </span>
            <div class="flex items-center gap-2">
              <UButton
                size="md"
                variant="outline"
                color="neutral"
                icon="i-material-symbols:lyrics-outline-rounded"
                :loading="busy === 'lyrics-fetch'"
                :disabled="busy !== ''"
                @click="fetchLyrics"
              >
                Fetch from LRCLIB
              </UButton>
              <UButton
                size="md"
                color="primary"
                icon="i-material-symbols:save-rounded"
                :loading="busy === 'lyrics-save'"
                :disabled="!lyricsDirty || busy !== ''"
                @click="saveLyrics"
              >
                Save
              </UButton>
            </div>
          </div>

          <UTextarea
            v-model="lyricsDraft"
            :rows="12"
            autoresize
            class="w-full"
            placeholder="Paste plain lyrics or synced [mm:ss.xx] LRC lines, or click Fetch from LRCLIB…"
          />
          <p class="text-xs text-muted">
            Synced <code>[mm:ss.xx]</code> lines save a <code>.lrc</code> sidecar and embed synced lyrics into the audio file. Leave empty and save to clear.
          </p>
        </div>

        <div v-else-if="data && activeTab === 'jobs'">
          <UEmpty
            v-if="data.jobs.length === 0"
            icon="i-material-symbols:download-rounded"
            title="No download jobs recorded"
            variant="naked"
          />

          <UTable v-else :data="data.jobs" :columns="jobColumns">
            <template #status-cell="{ row }">
              <StatusDot
                :tone="jobBadgeColor(row.original.status)"
                :label="row.original.status"
              />
            </template>

            <template #line-cell="{ row }">
              <div class="space-y-1">
                <p class="text-sm">{{ formatJobSummary(row.original) }}</p>
                <UCollapsible v-if="row.original.error">
                  <UButton
                    size="md"
                    variant="link"
                    color="neutral"
                    icon="i-material-symbols:terminal-rounded"
                    class="px-0"
                  >
                    Download output
                  </UButton>
                  <template #content>
                    <div class="relative mt-1 rounded bg-muted p-2">
                      <UButton
                        size="md"
                        variant="ghost"
                        color="neutral"
                        icon="i-material-symbols:content-copy-rounded"
                        aria-label="Copy download output"
                        class="absolute top-1 right-1"
                        @click="copyText(row.original.error || '', 'Error output')"
                      />
                      <pre class="whitespace-pre-wrap pr-8 text-xs text-muted">{{ row.original.error }}</pre>
                    </div>
                  </template>
                </UCollapsible>
              </div>
            </template>

            <template #time-cell="{ row }">
              <span class="text-xs text-muted tabular-nums whitespace-nowrap">
                {{ row.original.time || '' }}
              </span>
            </template>

            <template #actions-cell="{ row }">
              <UButton
                v-if="row.original.status === 'failed'"
                size="md"
                variant="outline"
                color="neutral"
                :loading="retryingId === row.original.id"
                @click="retryJob(row.original.id)"
              >
                Retry
              </UButton>
            </template>
          </UTable>
        </div>

        <div v-else-if="data && activeTab === 'link' && data.song.kind === 'song'" class="flex max-w-xl flex-col gap-4">
          <form class="flex gap-2" @submit.prevent="searchCandidates">
            <UInput
              v-model="candidateQuery"
              placeholder="Search YouTube Music..."
              icon="i-material-symbols:search-rounded"
              size="lg"
              class="flex-1"
            />
            <UButton type="submit" size="lg" variant="outline" color="neutral" :loading="loading">
              Find
            </UButton>
          </form>

          <div v-if="data.candidates.length" class="space-y-1.5">
            <button
              v-for="cand in data.candidates"
              :key="cand.video_id"
              type="button"
              class="flex w-full items-center justify-between rounded-md border px-3 py-2 text-left text-sm transition-colors hover:bg-elevated"
              :class="linkVideoId === cand.video_id ? 'border-primary bg-primary/5' : 'border-default'"
              @click="selectCandidate(cand)"
            >
              <div class="min-w-0">
                <p class="truncate font-track">{{ cand.title }}</p>
                <p class="truncate text-xs text-muted">
                  {{ cand.artists.join(', ') }}<span v-if="cand.album"> · {{ cand.album }}</span>
                </p>
              </div>
              <span class="ms-2 shrink-0 text-xs text-muted">{{ cand.video_id }}</span>
            </button>
          </div>

          <form class="flex flex-col gap-2.5" @submit.prevent="linkSong">
            <UFormField label="YouTube video ID" size="lg">
              <UInput v-model="linkVideoId" placeholder="YouTube video ID" size="lg" required class="w-full" />
            </UFormField>
            <UFormField label="Artist" size="lg">
              <UInput v-model="linkArtist" placeholder="Artist" size="lg" required class="w-full" />
            </UFormField>
            <UFormField label="Title" size="lg">
              <UInput v-model="linkTitle" placeholder="Title" size="lg" required class="w-full" />
            </UFormField>
            <div>
              <UButton type="submit" size="lg" :loading="busy === 'link'">
                Link
              </UButton>
            </div>
          </form>
        </div>

        <!-- Delete Confirmation Modal -->
        <UModal
          v-model:open="confirmDeleteOpen"
          :title="pendingDeleteScope === 'file' ? 'Remove audio file?' : 'Remove from library?'"
          :description="
            pendingDeleteScope === 'file'
              ? 'Moves the audio file to Trash while keeping the song tracked as missing.'
              : 'Deletes the audio file (moved to Trash) and removes this song from your library.'
          "
        >
          <template #footer="{ close }">
            <div class="flex justify-end gap-2 w-full">
              <UButton
                color="neutral"
                variant="ghost"
                :disabled="busy.startsWith('delete-')"
                @click="close"
              >
                Cancel
              </UButton>
              <UButton
                color="error"
                :loading="busy.startsWith('delete-')"
                @click="confirmDeleteSong"
              >
                {{ pendingDeleteScope === 'file' ? 'Remove file' : 'Remove from library' }}
              </UButton>
            </div>
          </template>
        </UModal>
      </div>
    </template>
  </UDashboardPanel>
</template>
