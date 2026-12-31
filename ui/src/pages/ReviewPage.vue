<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { apiDelete, apiGet, apiPostJson } from '../api'
import { useSidebarState } from '../composables/useSidebarState'

interface ReviewRow {
  video_id: string
  heard_artist: string
  heard_title: string
  candidate_artist: string | null
  candidate_title: string | null
  spotify_url: string | null
  spotify_id: string | null
  reason: string
  created_at: string
  source_type?: string | null
  source_label?: string | null
  played_label?: string | null
  thumbnail_url?: string | null
}

interface DismissedRow {
  video_id: string
  artist: string
  title: string
  created_at: string
}

interface WatchedPlaylist {
  playlist_id: string
  title: string
  auto_queue: boolean
  last_synced_at: string | null
  created_at: string
}

interface FollowedArtist {
  channel_id: string
  name: string
  auto_queue?: boolean
  last_synced_at: string | null
  created_at: string
}

interface HistoryProgress {
  active: boolean
  stage: string
  current: number
  total: number
  percent: number
}

interface LastPull {
  id: number
  started_at: string
  status: string
  error: string | null
}

interface ReviewFullResponse {
  review: ReviewRow[]
  watched_playlists: WatchedPlaylist[]
  followed_artists: FollowedArtist[]
  history_progress: HistoryProgress
  active_jobs?: Record<string, string>
  last_pull?: LastPull | null
}

interface SyncResponse {
  ok: boolean
  added: number
}

interface SongCandidate {
  video_id: string
  title: string
  artists: string[]
  album: string | null
  thumbnail_url?: string | null
  duration_seconds?: number | null
  edition_flags?: string[]
}

interface CandidatesResponse {
  item: ReviewRow
  query: string
  candidates: SongCandidate[]
  error: string
}

type SourceFilter = 'all' | 'history' | 'playlist' | 'artist' | 'queued'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const { setReviewCount, refreshSidebar, jobsVersion, sseConnected } = useSidebarState()

const videoId = computed(() =>
  typeof route.params.videoId === 'string' ? route.params.videoId : '',
)

const loading = ref(false)
const error = ref('')
const busy = ref('')
type PendingReviewAction =
  | { type: 'ignore'; item: ReviewRow }
  | { type: 'bulk-ignore'; count: number }
  | { type: 'unwatch'; playlist: WatchedPlaylist }
  | { type: 'unfollow'; artist: FollowedArtist }
const pendingAction = ref<PendingReviewAction | null>(null)
const confirmActionOpen = computed({
  get: () => pendingAction.value !== null,
  set: (open: boolean) => {
    if (!open) pendingAction.value = null
  },
})
const confirmActionTitle = computed(() => {
  const action = pendingAction.value
  if (!action) return ''
  if (action.type === 'ignore') return 'Ignore track permanently?'
  if (action.type === 'bulk-ignore') return `Ignore ${action.count} track(s) permanently?`
  if (action.type === 'unwatch') return 'Unwatch playlist?'
  return 'Unfollow artist?'
})
const confirmActionDescription = computed(() => {
  const action = pendingAction.value
  if (!action) return ''
  if (action.type === 'ignore') {
    const label = action.item.heard_title || action.item.video_id
    return `${label}${action.item.heard_artist ? ` by ${action.item.heard_artist}` : ''} will be hidden from future history and sync checks. You can restore it later from Ignored.`
  }
  if (action.type === 'bulk-ignore') {
    return `${action.count} selected track(s) will be hidden from future history and sync checks. You can restore them later from Ignored.`
  }
  if (action.type === 'unwatch') {
    return `Stop syncing playlist "${action.playlist.title}" (${action.playlist.playlist_id}). Existing songs in your library will not be deleted.`
  }
  return `Stop syncing releases from "${action.artist.name}" (${action.artist.channel_id}). Existing songs in your library will not be deleted.`
})
const confirmActionLabel = computed(() => {
  const action = pendingAction.value
  if (!action) return 'Confirm'
  if (action.type === 'ignore') return 'Ignore permanently'
  if (action.type === 'bulk-ignore') return `Ignore ${action.count} track(s)`
  if (action.type === 'unwatch') return 'Unwatch'
  return 'Unfollow'
})

// /review state
const review = ref<ReviewRow[]>([])
const watchedPlaylists = ref<WatchedPlaylist[]>([])
const followedArtists = ref<FollowedArtist[]>([])
const activeJobs = ref<Record<string, string>>({})
const lastPull = ref<LastPull | null>(null)
const progress = ref<HistoryProgress>({
  active: false,
  stage: 'idle',
  current: 0,
  total: 0,
  percent: 0,
})
const playlistInput = ref('')
const playlistAutoQueue = ref(false)
const artistInput = ref('')
const artistAutoQueue = ref(false)
const searchQuery = ref('')
const sourceFilter = ref<SourceFilter>('all')
const selectedIds = ref<Set<string>>(new Set())
const brokenThumbs = reactive<Record<string, boolean>>({})

// Ignored tracks drawer state
const ignoredOpen = ref(false)
const ignoredLoading = ref(false)
const dismissed = ref<DismissedRow[]>([])

// /review/:videoId/pick state
const pickData = ref<CandidatesResponse | null>(null)
const pickQuery = ref('')

let pollTimer: ReturnType<typeof setInterval> | undefined
let jobPollTimer: ReturnType<typeof setInterval> | undefined
let statusPollInFlight = false
let jobPollInFlight = false

function stopPolling() {
  if (pollTimer !== undefined) {
    clearInterval(pollTimer)
    pollTimer = undefined
  }
}

function stopJobPolling() {
  if (jobPollTimer !== undefined) {
    clearInterval(jobPollTimer)
    jobPollTimer = undefined
  }
}

onBeforeUnmount(() => {
  stopPolling()
  stopJobPolling()
})

function formatSyncTime(iso: string | null): string {
  if (!iso) return 'never synced'
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? iso : date.toLocaleString()
}

function showError(err: unknown, fallback: string) {
  toast.add({
    title: err instanceof Error ? err.message : fallback,
    color: 'error',
  })
}

function startPolling() {
  if (pollTimer !== undefined) return
  pollTimer = setInterval(async () => {
    if (document.visibilityState !== 'visible' || statusPollInFlight) return
    statusPollInFlight = true
    try {
      const snap = await apiGet<HistoryProgress>('/api/history/status')
      progress.value = snap
      if (!snap.active) {
        stopPolling()
        await loadReview()
      }
    } catch {
      stopPolling()
    } finally {
      statusPollInFlight = false
    }
  }, 1000)
}

function hasPendingReviewJobs(): boolean {
  return review.value.some((item) => Boolean(activeJobs.value[item.video_id]))
}

function startJobPolling() {
  if (sseConnected.value || jobPollTimer !== undefined) return
  jobPollTimer = setInterval(async () => {
    if (document.visibilityState !== 'visible' || jobPollInFlight) return
    jobPollInFlight = true
    try {
      const res = await apiGet<ReviewFullResponse>('/api/review/full')
      applyReviewResponse(res)
      if (!hasPendingReviewJobs() || sseConnected.value) {
        stopJobPolling()
      }
    } catch {
      stopJobPolling()
    } finally {
      jobPollInFlight = false
    }
  }, 3000)
}

watch(jobsVersion, async () => {
  if (!videoId.value && document.visibilityState === 'visible' && hasPendingReviewJobs() && !jobPollInFlight) {
    jobPollInFlight = true
    try {
      const res = await apiGet<ReviewFullResponse>('/api/review/full')
      applyReviewResponse(res)
    } catch {
      // ignore transient SSE-triggered refresh error
    } finally {
      jobPollInFlight = false
    }
  }
})

watch(sseConnected, (connected) => {
  if (connected) {
    stopJobPolling()
  } else if (hasPendingReviewJobs()) {
    startJobPolling()
  }
})

function applyReviewResponse(res: ReviewFullResponse) {
  review.value = res.review
  watchedPlaylists.value = res.watched_playlists
  followedArtists.value = res.followed_artists
  activeJobs.value = res.active_jobs ?? {}
  lastPull.value = res.last_pull ?? null
  progress.value = res.history_progress
  const validIds = new Set(res.review.map((r) => r.video_id))
  selectedIds.value = new Set([...selectedIds.value].filter((id) => validIds.has(id)))
  setReviewCount(res.review.length)
}

async function loadReview() {
  loading.value = true
  error.value = ''
  try {
    const res = await apiGet<ReviewFullResponse>('/api/review/full')
    applyReviewResponse(res)
    if (res.history_progress.active) {
      startPolling()
    }
    if (hasPendingReviewJobs()) {
      startJobPolling()
    } else {
      stopJobPolling()
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load review'
  } finally {
    loading.value = false
  }
}

async function loadCandidates(id: string, q?: string) {
  loading.value = true
  error.value = ''
  try {
    const qs = q && q.trim() ? `?q=${encodeURIComponent(q.trim())}` : ''
    const res = await apiGet<CandidatesResponse>(
      `/api/review/${encodeURIComponent(id)}/candidates${qs}`,
    )
    pickData.value = res
    pickQuery.value = res.query
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load candidates'
  } finally {
    loading.value = false
  }
}

watch(
  videoId,
  (id) => {
    stopPolling()
    stopJobPolling()
    if (id) {
      loadCandidates(id)
    } else {
      pickData.value = null
      loadReview()
    }
  },
  { immediate: true },
)

const filteredReview = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  return review.value.filter((item) => {
    if (sourceFilter.value === 'queued' && !activeJobs.value[item.video_id]) {
      return false
    }
    if (
      sourceFilter.value !== 'all' &&
      sourceFilter.value !== 'queued' &&
      item.source_type !== sourceFilter.value
    ) {
      return false
    }
    if (!q) return true
    return (
      item.heard_artist.toLowerCase().includes(q) ||
      item.heard_title.toLowerCase().includes(q) ||
      (item.source_label ?? '').toLowerCase().includes(q)
    )
  })
})

const allFilteredSelected = computed(
  () =>
    filteredReview.value.length > 0 &&
    filteredReview.value.every((item) => selectedIds.value.has(item.video_id)),
)

function toggleSelectAll(checked: boolean | 'indeterminate') {
  const next = new Set(selectedIds.value)
  if (checked === true) {
    for (const item of filteredReview.value) {
      next.add(item.video_id)
    }
  } else {
    for (const item of filteredReview.value) {
      next.delete(item.video_id)
    }
  }
  selectedIds.value = next
}

function toggleSelected(id: string, checked: boolean | 'indeterminate') {
  const next = new Set(selectedIds.value)
  if (checked === true) {
    next.add(id)
  } else {
    next.delete(id)
  }
  selectedIds.value = next
}

function clearSelection() {
  selectedIds.value = new Set()
}

function formatSource(item: ReviewRow): string {
  if (item.source_type === 'history') {
    return item.source_label ? `History, ${item.source_label}` : 'History'
  }
  if (item.source_type === 'playlist') {
    return item.source_label ? `Playlist: ${item.source_label}` : 'Playlist'
  }
  if (item.source_type === 'artist') {
    return item.source_label ? `Artist: ${item.source_label}` : 'Artist'
  }
  return ''
}

function formatReason(reason: string): string {
  if (reason === 'weak_match') return 'Weak match'
  if (reason === 'no_metadata') return 'No metadata'
  if (reason === 'close_match') return 'Close match'
  return ''
}

function ytmWatchUrl(id: string): string {
  return `https://music.youtube.com/watch?v=${encodeURIComponent(id)}`
}

function formatDuration(sec?: number | null): string {
  if (!sec || sec <= 0) return ''
  const h = Math.floor(sec / 3600)
  const m = Math.floor((sec % 3600) / 60)
  const s = sec % 60
  const mm = h > 0 ? String(m).padStart(2, '0') : String(m)
  const ss = String(s).padStart(2, '0')
  return h > 0 ? `${h}:${mm}:${ss}` : `${mm}:${ss}`
}

async function checkHistoryNow() {
  busy.value = 'pull'
  try {
    await apiPostJson('/api/history/pull')
    progress.value = { ...progress.value, active: true, stage: 'fetching' }
    startPolling()
  } catch (err) {
    showError(err, 'Failed to start history check')
  } finally {
    busy.value = ''
  }
}

async function downloadReviewItem(item: ReviewRow, youtubeOnly: boolean) {
  const key = `${youtubeOnly ? 'yt' : 'dl'}:${item.video_id}`
  busy.value = key
  try {
    const suffix = youtubeOnly ? 'download-youtube' : 'download'
    const res = await apiPostJson<{ owned: boolean }>(
      `/api/review/${encodeURIComponent(item.video_id)}/${suffix}`,
    )
    toast.add({
      title: res.owned
        ? `${item.heard_title || item.video_id} already in library`
        : `Queued ${item.heard_title || item.video_id}`,
      color: res.owned ? 'neutral' : 'success',
      actions: res.owned
        ? undefined
        : [{ label: 'View activity', to: '/activity', variant: 'outline', color: 'neutral' }],
    })
    if (videoId.value) {
      await router.push('/review')
    } else {
      await loadReview()
      await refreshSidebar('/review')
    }
  } catch (err) {
    showError(err, 'Download failed')
  } finally {
    busy.value = ''
  }
}

async function dismissItem(item: ReviewRow, permanent = false) {
  busy.value = `${permanent ? 'ignore' : 'dismiss'}:${item.video_id}`
  try {
    const qs = permanent ? '?permanent=1' : ''
    await apiPostJson(`/api/review/${encodeURIComponent(item.video_id)}/dismiss${qs}`)
    toast.add({
      title: permanent ? 'Ignored permanently' : 'Hidden for now',
      color: 'neutral',
    })
    await loadReview()
    await refreshSidebar('/review')
  } catch (err) {
    showError(err, 'Dismiss failed')
  } finally {
    busy.value = ''
  }
}

async function bulkDownload(youtubeOnly: boolean) {
  const ids = [...selectedIds.value]
  if (ids.length === 0) return
  busy.value = youtubeOnly ? 'bulk-yt' : 'bulk-dl'
  try {
    const res = await apiPostJson<{ ok: boolean; queued: number; skipped: number }>(
      '/api/review/bulk-download',
      { video_ids: ids, youtube_only: youtubeOnly },
    )
    const skippedNote = res.skipped > 0 ? ` (${res.skipped} already in library)` : ''
    toast.add({
      title: `Queued ${res.queued} track${res.queued === 1 ? '' : 's'}${skippedNote}`,
      color: res.queued > 0 ? 'success' : 'neutral',
      actions:
        res.queued > 0
          ? [{ label: 'View activity', to: '/activity', variant: 'outline', color: 'neutral' }]
          : undefined,
    })
    clearSelection()
    await loadReview()
    await refreshSidebar('/review')
  } catch (err) {
    showError(err, 'Bulk download failed')
  } finally {
    busy.value = ''
  }
}

async function bulkDismiss(permanent: boolean) {
  const ids = [...selectedIds.value]
  if (ids.length === 0) return
  busy.value = permanent ? 'bulk-ignore' : 'bulk-hide'
  try {
    const res = await apiPostJson<{ ok: boolean; dismissed: number }>(
      '/api/review/bulk-dismiss',
      { video_ids: ids, permanent },
    )
    toast.add({
      title: permanent
        ? `Ignored ${res.dismissed} track${res.dismissed === 1 ? '' : 's'}`
        : `Hid ${res.dismissed} track${res.dismissed === 1 ? '' : 's'}`,
      color: 'neutral',
    })
    clearSelection()
    await loadReview()
    await refreshSidebar('/review')
  } catch (err) {
    showError(err, 'Bulk dismiss failed')
  } finally {
    busy.value = ''
  }
}

async function openIgnored() {
  ignoredOpen.value = true
  ignoredLoading.value = true
  try {
    dismissed.value = await apiGet<DismissedRow[]>('/api/review/dismissed')
  } catch (err) {
    showError(err, 'Failed to load ignored tracks')
  } finally {
    ignoredLoading.value = false
  }
}

async function restoreDismissed(id: string) {
  busy.value = `restore:${id}`
  try {
    await apiDelete(`/api/review/dismissed/${encodeURIComponent(id)}`)
    dismissed.value = dismissed.value.filter((d) => d.video_id !== id)
    toast.add({ title: 'Restored from ignored list', color: 'success' })
  } catch (err) {
    showError(err, 'Failed to restore track')
  } finally {
    busy.value = ''
  }
}

async function watchPlaylist() {
  const pid = playlistInput.value.trim()
  if (!pid) return
  busy.value = 'watch-playlist'
  try {
    await apiPostJson('/api/review/playlists', {
      playlist_id: pid,
      auto_queue: playlistAutoQueue.value,
    })
    playlistInput.value = ''
    playlistAutoQueue.value = false
    toast.add({ title: 'Playlist added', color: 'success' })
    await loadReview()
  } catch (err) {
    showError(err, 'Failed to watch playlist')
  } finally {
    busy.value = ''
  }
}

async function syncPlaylists() {
  busy.value = 'sync-playlists'
  try {
    const res = await apiPostJson<SyncResponse>('/api/review/playlists/sync')
    toast.add({
      title: `Playlists synced — ${res.added} new`,
      color: 'success',
    })
    await loadReview()
  } catch (err) {
    showError(err, 'Failed to sync playlists')
  } finally {
    busy.value = ''
  }
}

async function unwatchPlaylist(playlistId: string) {
  busy.value = `unwatch:${playlistId}`
  try {
    await apiDelete(`/api/review/playlists/${encodeURIComponent(playlistId)}`)
    await loadReview()
  } catch (err) {
    showError(err, 'Failed to unwatch playlist')
  } finally {
    busy.value = ''
  }
}

async function followArtist() {
  const artist = artistInput.value.trim()
  if (!artist) return
  busy.value = 'follow-artist'
  try {
    const res = await apiPostJson<{ ok: boolean; warning?: string | null }>('/api/review/artists', {
      artist,
      auto_queue: artistAutoQueue.value,
    })
    artistInput.value = ''
    artistAutoQueue.value = false
    toast.add({
      title: res.warning ? res.warning : 'Artist followed',
      color: res.warning ? 'warning' : 'success',
    })
    await loadReview()
  } catch (err) {
    showError(err, 'Failed to follow artist')
  } finally {
    busy.value = ''
  }
}

async function syncArtists() {
  busy.value = 'sync-artists'
  try {
    const res = await apiPostJson<SyncResponse>('/api/review/artists/sync')
    toast.add({
      title: `Artists synced — ${res.added} new`,
      color: 'success',
    })
    await loadReview()
  } catch (err) {
    showError(err, 'Failed to sync artists')
  } finally {
    busy.value = ''
  }
}

async function unfollowArtist(channelId: string) {
  busy.value = `unfollow:${channelId}`
  try {
    await apiDelete(`/api/review/artists/${encodeURIComponent(channelId)}`)
    await loadReview()
  } catch (err) {
    showError(err, 'Failed to unfollow artist')
  } finally {
    busy.value = ''
  }
}

async function pickCandidate(candidate: SongCandidate) {
  if (!videoId.value) return
  busy.value = `pick:${candidate.video_id}`
  try {
    await apiPostJson(`/api/review/${encodeURIComponent(videoId.value)}/pick`, {
      chosen_video_id: candidate.video_id,
      artist: candidate.artists.join(', '),
      title: candidate.title,
    })
    toast.add({
      title: `Queued ${candidate.title}`,
      color: 'success',
      actions: [{ label: 'View activity', to: '/activity', variant: 'outline', color: 'neutral' }],
    })
    await router.push('/review')
  } catch (err) {
    showError(err, 'Failed to pick match')
  } finally {
    busy.value = ''
  }
}

async function confirmPendingAction() {
  const action = pendingAction.value
  if (!action) return
  if (action.type === 'ignore') {
    await dismissItem(action.item, true)
  } else if (action.type === 'bulk-ignore') {
    await bulkDismiss(true)
  } else if (action.type === 'unwatch') {
    await unwatchPlaylist(action.playlist.playlist_id)
  } else if (action.type === 'unfollow') {
    await unfollowArtist(action.artist.channel_id)
  }
  pendingAction.value = null
}

const progressLabel = computed(() => {
  if (!progress.value.active) return ''
  if (progress.value.total > 0) {
    return `${progress.value.stage} ${progress.value.current}/${progress.value.total}`
  }
  return progress.value.stage === 'fetching' ? 'Fetching history…' : 'Checking…'
})

const filterOptions: { key: SourceFilter; label: string }[] = [
  { key: 'all', label: 'All' },
  { key: 'history', label: 'History' },
  { key: 'playlist', label: 'Playlists' },
  { key: 'artist', label: 'Artists' },
  { key: 'queued', label: 'In queue' },
]
</script>

<template>
  <UDashboardPanel id="review">
    <template #header>
      <UDashboardNavbar :title="videoId ? 'Pick match' : 'Review'">
        <template #right>
          <div v-if="videoId" class="flex items-center gap-2">
            <UButton
              to="/review"
              variant="outline"
              color="neutral"
              size="lg"
              icon="i-material-symbols:arrow-back-rounded"
            >
              Back to Review
            </UButton>
            <UButton
              v-if="pickData"
              variant="outline"
              color="neutral"
              size="lg"
              :loading="busy === `yt:${videoId}`"
              @click="downloadReviewItem(pickData.item, true)"
            >
              Download from YouTube directly
            </UButton>
          </div>
          <div v-else class="flex items-center gap-2">
            <UBadge v-if="progress.active" color="primary" variant="soft">
              {{ progressLabel }}
            </UBadge>
            <UButton
              variant="outline"
              color="neutral"
              size="lg"
              icon="i-material-symbols:visibility-off-outline-rounded"
              @click="openIgnored"
            >
              Ignored
            </UButton>
            <UButton
              color="primary"
              size="lg"
              icon="i-material-symbols:refresh-rounded"
              :loading="progress.active || busy === 'pull'"
              @click="checkHistoryNow"
            >
              Check history now
            </UButton>
          </div>
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-4">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <UAlert
          v-if="!videoId && lastPull?.status === 'failed'"
          color="warning"
          variant="soft"
          :title="`Last history pull failed (${formatSyncTime(lastPull.started_at)})`"
          :description="lastPull.error || 'Unknown YouTube Music error'"
        />

        <UCard v-if="!videoId && progress.active">
          <div class="flex flex-col gap-2">
            <span class="text-xs font-medium text-muted">{{ progressLabel }}</span>
            <UProgress
              v-if="progress.total > 0"
              v-model="progress.current"
              :max="progress.total"
              status
              size="md"
            />
            <UProgress v-else size="md" />
          </div>
        </UCard>

        <!-- Pick match mode -->
        <template v-if="videoId">
          <p v-if="loading && !pickData" class="text-sm text-muted">Loading candidates…</p>
          <template v-else-if="pickData">
            <UCard>
              <div class="flex flex-col gap-3">
                <div class="flex items-center justify-between gap-2">
                  <div class="min-w-0">
                    <p class="font-track">{{ pickData.item.heard_title || pickData.item.video_id }}</p>
                    <p v-if="pickData.item.heard_artist" class="text-sm text-muted">
                      {{ pickData.item.heard_artist }}
                    </p>
                    <p v-if="formatReason(pickData.item.reason)" class="text-xs text-muted">
                      {{ formatReason(pickData.item.reason) }}
                    </p>
                  </div>
                  <UButton
                    as="a"
                    :href="ytmWatchUrl(pickData.item.video_id)"
                    target="_blank"
                    rel="noreferrer"
                    size="md"
                    color="neutral"
                    variant="ghost"
                    icon="i-material-symbols:open-in-new-rounded"
                    aria-label="Listen on YouTube Music"
                  >
                    Listen
                  </UButton>
                </div>
                <form
                  class="flex items-center gap-2"
                  @submit.prevent="loadCandidates(videoId, pickQuery)"
                >
                  <UInput
                    id="review-pick-query"
                    v-model="pickQuery"
                    name="pick_query"
                    placeholder="Search catalog..."
                    class="flex-1"
                  />
                  <UButton type="submit" color="neutral" variant="outline" :loading="loading">
                    Search
                  </UButton>
                </form>
              </div>
            </UCard>

            <UAlert
              v-if="pickData.error"
              color="error"
              variant="soft"
              :description="pickData.error"
            />

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Candidates</span>
              </template>
              <div
                v-if="pickData.candidates.length === 0"
                class="py-6 text-center text-sm text-muted"
              >
                No matching candidates found.
              </div>
              <div v-else class="divide-y divide-default">
                <div
                  v-for="c in pickData.candidates"
                  :key="c.video_id"
                  class="py-3 flex items-center justify-between gap-4"
                >
                  <div class="flex items-center gap-3 min-w-0">
                    <img
                      v-if="c.thumbnail_url && !brokenThumbs[c.video_id]"
                      :src="c.thumbnail_url"
                      alt=""
                      class="size-10 rounded object-cover shrink-0 bg-elevated"
                      @error="brokenThumbs[c.video_id] = true"
                    >
                    <div
                      v-else
                      class="size-10 rounded shrink-0 bg-elevated flex items-center justify-center text-muted"
                    >
                      <UIcon name="i-material-symbols:music-note-rounded" class="size-4" />
                    </div>
                    <div class="min-w-0">
                      <p class="font-medium text-sm truncate flex items-center gap-2">
                        <span class="truncate font-track">{{ c.title }}</span>
                        <UBadge
                          v-for="flag in c.edition_flags || []"
                          :key="flag"
                          color="warning"
                          variant="soft"
                        >
                          {{ flag }}
                        </UBadge>
                      </p>
                      <p class="text-xs text-muted truncate tabular-nums">
                        {{ c.artists.join(', ') }}
                        <template v-if="c.album"> · {{ c.album }}</template>
                        <template v-if="formatDuration(c.duration_seconds)">
                          · {{ formatDuration(c.duration_seconds) }}
                        </template>
                      </p>
                    </div>
                  </div>
                  <div class="flex items-center gap-2 shrink-0">
                    <UTooltip text="Listen on YouTube Music">
                      <UButton
                        as="a"
                        :href="ytmWatchUrl(c.video_id)"
                        target="_blank"
                        rel="noreferrer"
                        size="md"
                        color="neutral"
                        variant="ghost"
                        icon="i-material-symbols:open-in-new-rounded"
                        aria-label="Listen on YouTube Music"
                        class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
                      />
                    </UTooltip>
                    <UButton
                      size="md"
                      color="primary"
                      :loading="busy === `pick:${c.video_id}`"
                      @click="pickCandidate(c)"
                    >
                      Use this match
                    </UButton>
                  </div>
                </div>
              </div>
            </UCard>
          </template>
        </template>

        <!-- Review list mode -->
        <template v-else>
          <UCard>
            <template #header>
              <div class="flex flex-col gap-3">
                <div class="flex items-center justify-between gap-2">
                  <div class="flex items-center gap-2.5">
                    <UCheckbox
                      v-if="filteredReview.length > 0"
                      :model-value="allFilteredSelected"
                      aria-label="Select all"
                      @update:model-value="toggleSelectAll"
                    />
                    <span class="font-medium text-sm">Needs review ({{ review.length }})</span>
                  </div>
                  <span v-if="lastPull" class="text-xs text-muted">
                    Last checked {{ formatSyncTime(lastPull.started_at) }}
                  </span>
                </div>
                <p v-if="review.length > 0" class="text-xs text-muted">
                  Hide removes a track until the next sync; Ignore skips it permanently (manage in Ignored).
                </p>

                <div v-if="review.length > 0" class="flex flex-wrap items-center justify-between gap-2">
                  <div class="flex flex-wrap items-center gap-1">
                    <UButton
                      v-for="opt in filterOptions"
                      :key="opt.key"
                      size="md"
                      :color="sourceFilter === opt.key ? 'primary' : 'neutral'"
                      :variant="sourceFilter === opt.key ? 'subtle' : 'ghost'"
                      @click="sourceFilter = opt.key"
                    >
                      {{ opt.label }}
                    </UButton>
                  </div>
                  <UInput
                    id="review-search-query"
                    v-model="searchQuery"
                    name="review_filter"
                    size="md"
                    icon="i-material-symbols:search-rounded"
                    placeholder="Filter tracks..."
                    class="w-full sm:w-56"
                  />
                </div>

                <div
                  v-if="selectedIds.size > 0"
                  class="flex flex-wrap items-center justify-between gap-2 rounded-md bg-elevated px-3 py-2"
                >
                  <span class="text-xs font-medium">{{ selectedIds.size }} selected</span>
                  <div class="flex flex-wrap items-center gap-2">
                    <UButton
                      size="md"
                      color="primary"
                      :loading="busy === 'bulk-dl'"
                      @click="bulkDownload(false)"
                    >
                      Download selected
                    </UButton>
                    <UTooltip text="Hide for now; may return on future history or sync checks">
                      <UButton
                        size="md"
                        color="neutral"
                        variant="ghost"
                        :loading="busy === 'bulk-hide'"
                        @click="bulkDismiss(false)"
                      >
                        Hide selected
                      </UButton>
                    </UTooltip>
                    <UTooltip text="Ignore permanently; skipped on future syncs (restorable from Ignored)">
                      <UButton
                        size="md"
                        color="error"
                        variant="ghost"
                        :loading="busy === 'bulk-ignore'"
                        @click="pendingAction = { type: 'bulk-ignore', count: selectedIds.size }"
                      >
                        Ignore selected
                      </UButton>
                    </UTooltip>
                    <UButton size="md" color="neutral" variant="ghost" @click="clearSelection">
                      Clear
                    </UButton>
                  </div>
                </div>
              </div>
            </template>

            <div v-if="loading && review.length === 0" class="divide-y divide-default">
              <div v-for="n in 3" :key="n" class="py-3 flex items-center gap-3">
                <USkeleton class="size-4 rounded shrink-0" />
                <USkeleton class="size-10 rounded shrink-0" />
                <div class="flex-1 space-y-1.5">
                  <USkeleton class="h-4 w-48" />
                  <USkeleton class="h-3.5 w-32" />
                </div>
                <USkeleton class="h-8 w-24 shrink-0" />
              </div>
            </div>
            <UEmpty
              v-else-if="review.length === 0"
              icon="i-material-symbols:inbox-outline-rounded"
              title="Nothing to review right now"
              description="Run a history check or watch a playlist or artist to discover new tracks."
              variant="naked"
              :actions="[{ label: 'Check history now', color: 'primary', onClick: checkHistoryNow }]"
            />
            <UEmpty
              v-else-if="filteredReview.length === 0"
              icon="i-material-symbols:filter-list-off-rounded"
              title="No tracks match the current filter"
              description="Try clearing the search query or switching source filters."
              variant="naked"
              :actions="[{ label: 'Reset filters', color: 'neutral', variant: 'outline', onClick: () => { searchQuery = ''; sourceFilter = 'all' } }]"
            />
            <div v-else class="divide-y divide-default">
              <div
                v-for="item in filteredReview"
                :key="item.video_id"
                class="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div class="flex items-center gap-3 min-w-0 flex-1">
                  <UCheckbox
                    :model-value="selectedIds.has(item.video_id)"
                    :aria-label="`Select ${item.heard_title}`"
                    @update:model-value="(v) => toggleSelected(item.video_id, v)"
                  />
                  <img
                    v-if="item.thumbnail_url && !brokenThumbs[item.video_id]"
                    :src="item.thumbnail_url"
                    alt=""
                    class="size-10 rounded object-cover shrink-0 bg-elevated"
                    @error="brokenThumbs[item.video_id] = true"
                  >
                  <div
                    v-else
                    class="size-10 rounded shrink-0 bg-elevated flex items-center justify-center text-muted"
                  >
                    <UIcon name="i-material-symbols:music-note-rounded" class="size-4" />
                  </div>
                  <div class="min-w-0 flex-1">
                    <p class="truncate flex items-center gap-2">
                      <span class="truncate font-track">{{ item.heard_title || item.video_id }}</span>
                      <UBadge
                        v-if="activeJobs[item.video_id]"
                        color="warning"
                        variant="soft"
                      >
                        {{ activeJobs[item.video_id] === 'running' ? 'Downloading…' : 'Queued' }}
                      </UBadge>
                    </p>
                    <p class="text-sm text-muted truncate">
                      {{ item.heard_artist }}
                    </p>
                    <p v-if="item.candidate_artist || item.candidate_title" class="text-xs text-muted truncate">
                      Match: {{ item.candidate_artist }} — {{ item.candidate_title }}
                    </p>
                  </div>
                </div>

                <div v-if="formatSource(item) || formatReason(item.reason)" class="flex items-center gap-2 text-xs text-muted shrink-0">
                  <span v-if="formatSource(item)">{{ formatSource(item) }}</span>
                  <UBadge v-if="formatReason(item.reason)" color="neutral" variant="soft">
                    {{ formatReason(item.reason) }}
                  </UBadge>
                </div>

                <div class="flex flex-wrap items-center gap-1.5 shrink-0">
                  <UTooltip text="Listen on YouTube Music">
                    <UButton
                      as="a"
                      :href="ytmWatchUrl(item.video_id)"
                      target="_blank"
                      rel="noreferrer"
                      size="md"
                      color="neutral"
                      variant="ghost"
                      icon="i-material-symbols:open-in-new-rounded"
                      aria-label="Listen on YouTube Music"
                      class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
                    />
                  </UTooltip>
                  <UButton
                    size="md"
                    color="primary"
                    variant="solid"
                    :disabled="Boolean(activeJobs[item.video_id])"
                    :loading="busy === `dl:${item.video_id}`"
                    @click="downloadReviewItem(item, false)"
                  >
                    Download
                  </UButton>
                  <UButton
                    size="md"
                    color="neutral"
                    variant="outline"
                    :to="`/review/${encodeURIComponent(item.video_id)}/pick`"
                  >
                    Pick match
                  </UButton>
                  <UTooltip text="Hide for now; may return on future history or sync checks">
                    <UButton
                      size="md"
                      color="neutral"
                      variant="ghost"
                      :loading="busy === `dismiss:${item.video_id}`"
                      @click="dismissItem(item, false)"
                    >
                      Hide
                    </UButton>
                  </UTooltip>
                  <UTooltip text="Ignore permanently; skipped on future syncs (restorable from Ignored)">
                    <UButton
                      size="md"
                      color="error"
                      variant="ghost"
                      :loading="busy === `ignore:${item.video_id}`"
                      @click="pendingAction = { type: 'ignore', item }"
                    >
                      Ignore
                    </UButton>
                  </UTooltip>
                </div>
              </div>
            </div>
          </UCard>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <UCard>
              <template #header>
                <div class="flex items-center justify-between gap-2">
                  <span class="font-medium text-sm">Watched playlists</span>
                  <UButton
                    size="md"
                    color="neutral"
                    variant="outline"
                    :loading="busy === 'sync-playlists'"
                    @click="syncPlaylists"
                  >
                    Sync now
                  </UButton>
                </div>
              </template>

              <div class="flex flex-col gap-4">
                <form class="flex flex-col gap-2" @submit.prevent="watchPlaylist">
                  <div class="flex items-center gap-2">
                    <UInput
                      id="review-playlist-input"
                      v-model="playlistInput"
                      name="playlist_id"
                      placeholder="Playlist ID or URL"
                      class="flex-1"
                    />
                    <UButton
                      type="submit"
                      size="lg"
                      color="primary"
                      :disabled="!playlistInput.trim() || busy !== ''"
                      :loading="busy === 'watch-playlist'"
                    >
                      Watch
                    </UButton>
                  </div>
                  <UCheckbox v-model="playlistAutoQueue" label="Auto-queue new tracks" />
                </form>

                <UEmpty
                  v-if="watchedPlaylists.length === 0"
                  icon="i-material-symbols:queue-music-rounded"
                  title="No watched playlists yet"
                  description="Paste a YouTube Music playlist ID or URL above to track new additions."
                  variant="naked"
                />
                <div v-else class="divide-y divide-default">
                  <div
                    v-for="p in watchedPlaylists"
                    :key="p.playlist_id"
                    class="py-2 flex items-center justify-between gap-2"
                  >
                    <div class="min-w-0">
                      <p class="text-sm font-medium truncate">{{ p.title }}</p>
                      <p class="text-xs text-muted truncate">
                        {{ p.playlist_id }}
                        <template v-if="p.auto_queue"> · auto-queue</template>
                        · {{ formatSyncTime(p.last_synced_at) }}
                      </p>
                    </div>
                    <UButton
                      size="md"
                      color="error"
                      variant="ghost"
                      :loading="busy === `unwatch:${p.playlist_id}`"
                      @click="pendingAction = { type: 'unwatch', playlist: p }"
                    >
                      Unwatch
                    </UButton>
                  </div>
                </div>
              </div>
            </UCard>

            <UCard>
              <template #header>
                <div class="flex items-center justify-between gap-2">
                  <span class="font-medium text-sm">Followed artists</span>
                  <UButton
                    size="md"
                    color="neutral"
                    variant="outline"
                    :loading="busy === 'sync-artists'"
                    @click="syncArtists"
                  >
                    Sync now
                  </UButton>
                </div>
              </template>

              <div class="flex flex-col gap-4">
                <form class="flex flex-col gap-2" @submit.prevent="followArtist">
                  <div class="flex items-center gap-2">
                    <UInput
                      id="review-artist-input"
                      v-model="artistInput"
                      name="artist"
                      placeholder="Artist name or channel URL"
                      class="flex-1"
                    />
                    <UButton
                      type="submit"
                      size="lg"
                      color="primary"
                      :disabled="!artistInput.trim() || busy !== ''"
                      :loading="busy === 'follow-artist'"
                    >
                      Follow
                    </UButton>
                  </div>
                  <UCheckbox v-model="artistAutoQueue" label="Auto-queue new releases" />
                </form>

                <UEmpty
                  v-if="followedArtists.length === 0"
                  icon="i-material-symbols:person-outline-rounded"
                  title="No followed artists yet"
                  description="Add an artist name or channel URL above to sync new releases."
                  variant="naked"
                />
                <div v-else class="divide-y divide-default">
                  <div
                    v-for="a in followedArtists"
                    :key="a.channel_id"
                    class="py-2 flex items-center justify-between gap-2"
                  >
                    <div class="min-w-0">
                      <p class="text-sm font-medium truncate">{{ a.name }}</p>
                      <p class="text-xs text-muted truncate">
                        {{ a.channel_id }}
                        <template v-if="a.auto_queue"> · auto-queue</template>
                        · {{ formatSyncTime(a.last_synced_at) }}
                      </p>
                    </div>
                    <UButton
                      size="md"
                      color="error"
                      variant="ghost"
                      :loading="busy === `unfollow:${a.channel_id}`"
                      @click="pendingAction = { type: 'unfollow', artist: a }"
                    >
                      Unfollow
                    </UButton>
                  </div>
                </div>
              </div>
            </UCard>
          </div>
        </template>
      </div>
    </template>
  </UDashboardPanel>

  <USlideover v-model:open="ignoredOpen" title="Ignored tracks">
    <template #body>
      <p v-if="ignoredLoading" class="text-sm text-muted">Loading…</p>
      <p v-else-if="dismissed.length === 0" class="text-sm text-muted">
        No permanently ignored tracks.
      </p>
      <div v-else class="divide-y divide-default">
        <div
          v-for="d in dismissed"
          :key="d.video_id"
          class="py-3 flex items-center justify-between gap-3"
        >
          <div class="min-w-0">
            <p class="text-sm font-medium truncate">
              {{ d.artist || d.title ? `${d.artist} — ${d.title}` : d.video_id }}
            </p>
            <p class="text-xs text-muted truncate">
              {{ d.video_id }} · {{ formatSyncTime(d.created_at) }}
            </p>
          </div>
          <UButton
            size="md"
            color="neutral"
            variant="outline"
            :loading="busy === `restore:${d.video_id}`"
            @click="restoreDismissed(d.video_id)"
          >
            Restore
          </UButton>
        </div>
      </div>
    </template>
  </USlideover>

  <UModal
    v-model:open="confirmActionOpen"
    :title="confirmActionTitle"
    :description="confirmActionDescription"
  >
    <template #footer="{ close }">
      <div class="flex justify-end gap-2 w-full">
        <UButton color="neutral" variant="ghost" :disabled="busy !== ''" @click="close">
          Cancel
        </UButton>
        <UButton color="error" :loading="busy !== ''" @click="confirmPendingAction">
          {{ confirmActionLabel }}
        </UButton>
      </div>
    </template>
  </UModal>
</template>
