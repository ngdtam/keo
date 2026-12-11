<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { BreadcrumbItem, DropdownMenuItem, TableColumn } from '@nuxt/ui'
import { apiDelete, apiGet, apiPostJson } from '../api'

interface SongView {
  href: string
  color: 'green' | 'red' | 'yellow' | 'blue'
  label: string
  artist: string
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
  quality: string
  details: [string, string][]
}

interface JobLine {
  id: number
  status: string
  error: string | null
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

const streamUrl = computed(() => {
  const s = data.value?.song
  if (!s || !s.path) return ''
  return `/api/library/${encodeURIComponent(s.kind)}/${encodeURIComponent(s.ident)}/stream`
})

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
        icon: 'i-lucide-file-minus',
        color: 'error',
        onSelect: () => {
          pendingDeleteScope.value = 'file'
        },
      },
      {
        label: 'Remove from library',
        icon: 'i-lucide-trash-2',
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
    toast.add({ title: `Queued ${data.value.song.title}`, color: 'success' })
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

watch([kind, ident], () => {
  linkVideoId.value = ''
  linkArtist.value = ''
  linkTitle.value = ''
  candidateQuery.value = ''
  void loadDetail()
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
      <div class="flex flex-col gap-4">
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />

        <template v-if="loading && !data">
          <UCard>
            <div class="flex flex-col gap-4 sm:flex-row sm:items-center">
              <USkeleton class="size-44 sm:size-48 rounded-lg shrink-0" />
              <div class="flex-1 space-y-3">
                <USkeleton class="h-6 w-56" />
                <USkeleton class="h-4 w-36" />
                <div class="flex gap-2">
                  <USkeleton class="h-6 w-20" />
                  <USkeleton class="h-6 w-24" />
                </div>
              </div>
            </div>
          </UCard>
          <UCard>
            <USkeleton class="h-28 w-full" />
          </UCard>
        </template>

        <UCard v-else-if="data">
          <div class="flex flex-col gap-5 sm:flex-row sm:items-center">
            <div class="size-44 sm:size-48 shrink-0 overflow-hidden rounded-lg bg-muted ring-1 ring-default shadow-sm">
              <img
                v-if="data.song.cover && !coverBroken"
                :src="data.song.cover"
                :alt="data.song.title"
                class="h-full w-full object-cover"
                @error="coverBroken = true"
              />
              <div v-else class="flex h-full w-full items-center justify-center text-muted">
                <UIcon name="i-lucide-music" class="size-12" />
              </div>
            </div>

            <div class="flex flex-1 flex-col gap-2.5 min-w-0">
              <div>
                <h1 class="text-xl font-semibold tracking-tight break-words">{{ data.song.title }}</h1>
                <RouterLink
                  v-if="primaryArtist"
                  :to="`/library?artist=${encodeURIComponent(primaryArtist)}`"
                  class="text-sm text-muted hover:text-highlighted hover:underline"
                >
                  {{ data.song.artist }}
                </RouterLink>
              </div>

              <div class="flex flex-wrap items-center gap-2">
                <UBadge :color="statusColor(data.song.color)" variant="subtle">
                  {{ data.song.label }}
                </UBadge>
                <UBadge v-if="data.song.quality" color="neutral" variant="subtle" class="font-mono tabular-nums">
                  {{ data.song.quality }}
                </UBadge>
                <UBadge v-if="data.song.size_human" color="neutral" variant="subtle" class="font-mono tabular-nums">
                  {{ data.song.size_human }}
                </UBadge>
              </div>

              <audio
                v-if="streamUrl"
                :key="streamUrl"
                controls
                preload="none"
                :src="streamUrl"
                class="mt-1 h-9 w-full max-w-md"
              />

              <div class="mt-2 flex flex-wrap items-center gap-2">
                <UButton
                  v-if="data.song.label === 'Missing' || data.song.label === 'Bookmarked'"
                  size="sm"
                  color="primary"
                  icon="i-lucide-download"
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
                  size="sm"
                  icon="i-lucide-radio"
                >
                  Radio
                </UButton>
                <UDropdownMenu v-if="data.song.can_delete" :items="moreMenuItems">
                  <UButton
                    variant="outline"
                    color="neutral"
                    size="sm"
                    icon="i-lucide-ellipsis"
                    aria-label="More actions"
                  >
                    More
                  </UButton>
                </UDropdownMenu>
              </div>
            </div>
          </div>
        </UCard>

        <div v-if="data" class="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <UCard>
            <template #header>
              <h2 class="font-medium text-sm">Audio details</h2>
            </template>

            <div class="flex flex-col gap-4">
              <div
                v-if="data.song.details.length"
                class="grid grid-cols-2 sm:grid-cols-4 gap-3"
              >
                <div
                  v-for="[label, value] in data.song.details"
                  :key="label"
                  class="rounded-md border border-default bg-elevated/40 px-3 py-2 min-w-0"
                >
                  <p class="text-[11px] text-muted truncate">{{ label }}</p>
                  <p class="mt-0.5 font-mono text-xs font-medium tabular-nums truncate" :title="value">
                    {{ value }}
                  </p>
                </div>
              </div>

              <dl
                v-if="data.song.path || data.song.spotify_id || data.song.kind === 'spotify' || data.song.video_id || data.song.kind === 'video'"
                class="divide-y divide-default rounded-md border border-default text-xs"
              >
                <div v-if="data.song.path" class="flex items-center justify-between gap-2 px-3 py-2">
                  <div class="min-w-0">
                    <dt class="text-[11px] text-muted">Path</dt>
                    <dd class="font-mono break-all">{{ data.song.path }}</dd>
                  </div>
                  <UButton
                    size="xs"
                    variant="ghost"
                    color="neutral"
                    icon="i-lucide-copy"
                    aria-label="Copy path"
                    @click="copyText(data.song.path, 'Path')"
                  />
                </div>
                <div
                  v-if="data.song.spotify_id || data.song.kind === 'spotify'"
                  class="flex items-center justify-between gap-2 px-3 py-2"
                >
                  <div class="min-w-0">
                    <dt class="text-[11px] text-muted">Spotify ID</dt>
                    <dd class="font-mono truncate">{{ data.song.spotify_id || data.song.ident }}</dd>
                  </div>
                  <UButton
                    size="xs"
                    variant="ghost"
                    color="neutral"
                    icon="i-lucide-copy"
                    aria-label="Copy Spotify ID"
                    @click="copyText(data.song.spotify_id || data.song.ident, 'Spotify ID')"
                  />
                </div>
                <div
                  v-if="data.song.video_id || data.song.kind === 'video'"
                  class="flex items-center justify-between gap-2 px-3 py-2"
                >
                  <div class="min-w-0">
                    <dt class="text-[11px] text-muted">Video ID</dt>
                    <dd class="font-mono truncate">{{ data.song.video_id || data.song.ident }}</dd>
                  </div>
                  <UButton
                    size="xs"
                    variant="ghost"
                    color="neutral"
                    icon="i-lucide-copy"
                    aria-label="Copy Video ID"
                    @click="copyText(data.song.video_id || data.song.ident, 'Video ID')"
                  />
                </div>
              </dl>
            </div>
          </UCard>

          <UCard v-if="data.song.kind === 'song'">
            <template #header>
              <h2 class="font-medium text-sm">Link to YouTube Music song</h2>
            </template>

            <div class="flex flex-col gap-3">
              <form class="flex gap-2" @submit.prevent="searchCandidates">
                <UInput
                  v-model="candidateQuery"
                  placeholder="Search YouTube Music..."
                  icon="i-lucide-search"
                  size="sm"
                  class="flex-1"
                />
                <UButton type="submit" size="sm" variant="outline" color="neutral" :loading="loading">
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
                    <p class="truncate font-medium">{{ cand.title }}</p>
                    <p class="truncate text-xs text-muted">
                      {{ cand.artists.join(', ') }}<span v-if="cand.album"> · {{ cand.album }}</span>
                    </p>
                  </div>
                  <span class="ms-2 shrink-0 font-mono text-xs text-muted">{{ cand.video_id }}</span>
                </button>
              </div>

              <form class="flex flex-col gap-2.5" @submit.prevent="linkSong">
                <UFormField label="YouTube video ID" size="sm">
                  <UInput v-model="linkVideoId" placeholder="YouTube video ID" size="sm" required class="w-full" />
                </UFormField>
                <UFormField label="Artist" size="sm">
                  <UInput v-model="linkArtist" placeholder="Artist" size="sm" required class="w-full" />
                </UFormField>
                <UFormField label="Title" size="sm">
                  <UInput v-model="linkTitle" placeholder="Title" size="sm" required class="w-full" />
                </UFormField>
                <div>
                  <UButton type="submit" size="sm" :loading="busy === 'link'">
                    Link
                  </UButton>
                </div>
              </form>
            </div>
          </UCard>
        </div>

        <UCard v-if="data">
          <template #header>
            <h2 class="font-medium text-sm">Download jobs</h2>
          </template>

          <UEmpty
            v-if="data.jobs.length === 0"
            icon="i-lucide-download"
            title="No download jobs recorded"
            variant="naked"
          />

          <UTable v-else :data="data.jobs" :columns="jobColumns">
            <template #status-cell="{ row }">
              <UBadge :color="jobBadgeColor(row.original.status)" variant="subtle" size="sm">
                {{ row.original.status }}
              </UBadge>
            </template>

            <template #line-cell="{ row }">
              <div class="space-y-1">
                <p class="text-sm">{{ row.original.line }}</p>
                <UCollapsible v-if="row.original.error">
                  <UButton
                    size="xs"
                    variant="link"
                    color="neutral"
                    icon="i-lucide-terminal"
                    class="px-0"
                  >
                    spotDL output
                  </UButton>
                  <template #content>
                    <div class="relative mt-1 rounded bg-muted p-2">
                      <UButton
                        size="xs"
                        variant="ghost"
                        color="neutral"
                        icon="i-lucide-copy"
                        aria-label="Copy spotDL output"
                        class="absolute top-1 right-1"
                        @click="copyText(row.original.error || '', 'Error output')"
                      />
                      <pre class="whitespace-pre-wrap pr-8 font-mono text-[11px] text-muted">{{ row.original.error }}</pre>
                    </div>
                  </template>
                </UCollapsible>
              </div>
            </template>

            <template #actions-cell="{ row }">
              <UButton
                v-if="row.original.status === 'failed'"
                size="xs"
                variant="outline"
                color="neutral"
                :loading="retryingId === row.original.id"
                @click="retryJob(row.original.id)"
              >
                Retry
              </UButton>
            </template>
          </UTable>
        </UCard>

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
