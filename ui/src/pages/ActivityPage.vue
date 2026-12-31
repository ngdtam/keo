<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { TableColumn } from '@nuxt/ui'
import { apiGet, apiPostJson } from '../api'
import { useSidebarState } from '../composables/useSidebarState'
import StatusDot from '../components/StatusDot.vue'

interface JobRow {
  id: number
  video_id: string
  spotify_id?: string | null
  artist: string
  title: string
  status: string
  source: string
  error: string | null
  created_at: string
  updated_at: string
  format: string | null
  premium: number | null
}

interface HistoryEvent {
  time: string
  song: string
  kind: string
  detail: string
}

interface ActivityResponse {
  jobs: JobRow[]
  history: HistoryEvent[]
  paused?: boolean
}

const toast = useToast()
const { jobsVersion, sseConnected } = useSidebarState()

const jobs = ref<JobRow[]>([])
const history = ref<HistoryEvent[]>([])
const paused = ref(false)
const loading = ref(false)
const error = ref('')
const retryingId = ref<number | null>(null)
const cancellingId = ref<number | null>(null)
const clearingFailed = ref(false)
const confirmClearFailed = ref(false)
const togglingPause = ref(false)
const jobFilter = ref('')
const jobStatusFilter = ref<'all' | 'active' | 'failed' | 'done'>('all')
const failedJobsCount = computed(() => jobs.value.filter((j) => j.status === 'failed').length)
const hasFailedJobs = computed(() => failedJobsCount.value > 0)

const filteredJobs = computed(() => {
  const q = jobFilter.value.trim().toLowerCase()
  return jobs.value.filter((j) => {
    if (jobStatusFilter.value === 'active' && !isPulling(j.status)) return false
    if (jobStatusFilter.value === 'failed' && j.status !== 'failed') return false
    if (jobStatusFilter.value === 'done' && j.status !== 'succeeded' && j.status !== 'done') return false
    if (!q) return true
    return (
      j.title.toLowerCase().includes(q) ||
      j.artist.toLowerCase().includes(q) ||
      j.source.toLowerCase().includes(q) ||
      (j.error ? j.error.toLowerCase().includes(q) : false)
    )
  })
})

const hasActiveJobFilter = computed(() => jobFilter.value.trim() !== '' || jobStatusFilter.value !== 'all')

function clearJobFilters() {
  jobFilter.value = ''
  jobStatusFilter.value = 'all'
}

function jobLibraryHref(job: JobRow): string {
  if (job.video_id) return `/library/video/${encodeURIComponent(job.video_id)}`
  if (job.spotify_id) return `/library/spotify/${encodeURIComponent(job.spotify_id)}`
  return ''
}

const jobColumns: TableColumn<JobRow>[] = [
  { accessorKey: 'status', header: 'Status' },
  { id: 'song', header: 'Song' },
  { accessorKey: 'source', header: 'Source' },
  { accessorKey: 'updated_at', header: 'Updated' },
  { id: 'actions', header: '' },
]

const historyColumns: TableColumn<HistoryEvent>[] = [
  { accessorKey: 'time', header: 'Time' },
  { accessorKey: 'song', header: 'Song' },
  { accessorKey: 'kind', header: 'Event' },
  { accessorKey: 'detail', header: 'Detail' },
]

function statusColor(status: string): 'success' | 'error' | 'primary' | 'neutral' {
  if (status === 'succeeded' || status === 'done') return 'success'
  if (status === 'failed') return 'error'
  if (status === 'running') return 'primary'
  return 'neutral'
}

function sentenceCase(raw: string): string {
  const clean = raw.replace(/_/g, ' ').trim()
  if (!clean) return '—'
  return clean.charAt(0).toUpperCase() + clean.slice(1)
}

function formatTimestamp(iso: string | null): string {
  if (!iso) return '—'
  const dt = new Date(iso)
  if (Number.isNaN(dt.getTime())) return iso
  return dt.toLocaleString(undefined, {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function isPulling(status: string): boolean {
  return status === 'running' || status === 'queued'
}

let pollTimer: ReturnType<typeof setInterval> | undefined
let pollInFlight = false

function syncPolling() {
  const active = jobs.value.some((j) => isPulling(j.status))
  if (active && !sseConnected.value && pollTimer === undefined) {
    pollTimer = setInterval(() => {
      if (document.visibilityState !== 'visible' || pollInFlight) return
      void loadActivity(true)
    }, 3000)
  } else if ((!active || sseConnected.value) && pollTimer !== undefined) {
    clearInterval(pollTimer)
    pollTimer = undefined
  }
}

watch(jobsVersion, () => {
  if (document.visibilityState === 'visible') {
    void loadActivity(true)
  }
})

watch(sseConnected, syncPolling)

onBeforeUnmount(() => {
  if (pollTimer !== undefined) {
    clearInterval(pollTimer)
    pollTimer = undefined
  }
})

async function loadActivity(silent = false) {
  if (pollInFlight) return
  pollInFlight = true
  if (!silent) {
    loading.value = true
    error.value = ''
  }
  try {
    const res = await apiGet<ActivityResponse>('/api/activity')
    jobs.value = res.jobs
    history.value = res.history
    paused.value = Boolean(res.paused)
    syncPolling()
  } catch (err) {
    if (!silent) {
      error.value = err instanceof Error ? err.message : 'Failed to load activity'
    }
  } finally {
    pollInFlight = false
    if (!silent) {
      loading.value = false
    }
  }
}

async function retryJob(id: number) {
  retryingId.value = id
  try {
    await apiPostJson(`/api/jobs/${id}/retry`)
    toast.add({ title: 'Job re-queued', color: 'success' })
    await loadActivity()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Retry failed',
      color: 'error',
    })
  } finally {
    retryingId.value = null
  }
}

async function cancelJob(id: number) {
  cancellingId.value = id
  try {
    await apiPostJson(`/api/jobs/${id}/cancel`)
    toast.add({ title: 'Job cancelled', color: 'neutral' })
    await loadActivity()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Cancel failed',
      color: 'error',
    })
  } finally {
    cancellingId.value = null
  }
}

async function clearFailedJobs() {
  clearingFailed.value = true
  try {
    const res = await apiPostJson<{ ok: boolean; cleared: number }>('/api/jobs/clear-failed')
    toast.add({
      title: res.cleared ? `Cleared ${res.cleared} failed job(s)` : 'No failed jobs to clear',
      color: 'neutral',
    })
    confirmClearFailed.value = false
    await loadActivity()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Clear failed',
      color: 'error',
    })
  } finally {
    clearingFailed.value = false
  }
}

async function togglePause() {
  togglingPause.value = true
  const nextPaused = !paused.value
  try {
    const res = await apiPostJson<{ ok: boolean; paused: boolean }>(
      nextPaused ? '/api/worker/pause' : '/api/worker/resume',
    )
    paused.value = res.paused
    toast.add({
      title: res.paused ? 'Download queue paused' : 'Download queue resumed',
      color: res.paused ? 'warning' : 'success',
    })
    await loadActivity(true)
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to update queue state',
      color: 'error',
    })
  } finally {
    togglingPause.value = false
  }
}

onMounted(loadActivity)
</script>

<template>
  <UDashboardPanel id="activity">
    <template #header>
      <UDashboardNavbar title="Activity">
        <template #right>
          <div class="flex items-center gap-2">
            <UButton
              :color="paused ? 'warning' : 'neutral'"
              variant="outline"
              size="lg"
              :icon="
                paused
                  ? 'i-material-symbols:play-arrow-rounded'
                  : 'i-material-symbols:pause-rounded'
              "
              :loading="togglingPause"
              @click="togglePause"
            >
              {{ paused ? 'Resume queue' : 'Pause queue' }}
            </UButton>
            <UButton
              v-if="hasFailedJobs"
              color="neutral"
              variant="outline"
              size="lg"
              icon="i-material-symbols:delete-sweep-rounded"
              :loading="clearingFailed"
              @click="confirmClearFailed = true"
            >
              Clear failed
            </UButton>
            <UButton
              color="neutral"
              variant="outline"
              size="lg"
              icon="i-material-symbols:refresh-rounded"
              :loading="loading"
              @click="loadActivity(false)"
            >
              Refresh
            </UButton>
          </div>
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-4">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />
        <UAlert
          v-if="paused"
          color="warning"
          variant="soft"
          description="Download queue is paused. Queued jobs will wait until you resume."
        />

        <UCard>
          <template #header>
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="font-medium text-sm">
                Download jobs ({{ hasActiveJobFilter ? `${filteredJobs.length} / ${jobs.length}` : jobs.length }})
              </span>
              <div v-if="jobs.length > 0" class="flex flex-wrap items-center gap-2">
                <UInput
                  id="activity-job-filter"
                  v-model="jobFilter"
                  name="job_filter"
                  size="md"
                  placeholder="Filter jobs..."
                  icon="i-material-symbols:search-rounded"
                  class="w-44 sm:w-52"
                />
                <UFieldGroup size="md">
                  <UButton
                    v-for="opt in [
                      { value: 'all', label: 'All' },
                      { value: 'active', label: 'Active' },
                      { value: 'failed', label: 'Failed' },
                      { value: 'done', label: 'Done' },
                    ]"
                    :key="opt.value"
                    :color="jobStatusFilter === opt.value ? 'primary' : 'neutral'"
                    :variant="jobStatusFilter === opt.value ? 'solid' : 'outline'"
                    @click="jobStatusFilter = opt.value as 'all' | 'active' | 'failed' | 'done'"
                  >
                    {{ opt.label }}
                  </UButton>
                </UFieldGroup>
              </div>
            </div>
          </template>

          <UEmpty
            v-if="!loading && jobs.length === 0"
            icon="i-material-symbols:download-rounded"
            title="No download jobs yet"
            description="Search for songs or check Review to queue your first download."
            variant="naked"
            :actions="[{ label: 'Search music', to: '/search', color: 'primary' }]"
          />
          <UEmpty
            v-else-if="!loading && filteredJobs.length === 0"
            icon="i-material-symbols:filter-alt-off-outline-rounded"
            title="No matching jobs"
            description="Try a different keyword or status filter."
            variant="naked"
            :actions="[{ label: 'Clear filters', color: 'neutral', variant: 'outline', onClick: clearJobFilters }]"
          />
          <UTable v-else :data="filteredJobs" :columns="jobColumns" :loading="loading">
            <template #status-cell="{ row }">
              <StatusDot :tone="statusColor(row.original.status)" :label="sentenceCase(row.original.status)" />
            </template>

            <template #song-cell="{ row }">
              <div class="flex flex-col gap-1">
                <div class="min-w-0">
                  <RouterLink
                    v-if="jobLibraryHref(row.original)"
                    :to="jobLibraryHref(row.original)"
                    class="block truncate font-track text-highlighted hover:text-primary hover:underline transition-colors"
                  >
                    {{ row.original.title }}
                  </RouterLink>
                  <p v-else class="truncate font-track">{{ row.original.title }}</p>
                  <p class="truncate text-sm text-muted">{{ row.original.artist }}</p>
                </div>
                <UProgress
                  v-if="isPulling(row.original.status)"
                  size="sm"
                  :color="row.original.status === 'running' ? 'primary' : 'neutral'"
                />
                <details v-if="row.original.error" class="text-xs text-error">
                  <summary class="cursor-pointer select-none">Error details</summary>
                  <pre class="mt-1 whitespace-pre-wrap break-all text-xs">{{
                    row.original.error
                  }}</pre>
                </details>
              </div>
            </template>

            <template #source-cell="{ row }">
              <UBadge color="neutral" variant="soft">
                {{ sentenceCase(row.original.source) }}
              </UBadge>
            </template>

            <template #updated_at-cell="{ row }">
              <span class="text-[13px] text-muted tabular-nums whitespace-nowrap">
                {{ formatTimestamp(row.original.updated_at) }}
              </span>
            </template>

            <template #actions-cell="{ row }">
              <div class="flex justify-end gap-2">
                <UButton
                  v-if="isPulling(row.original.status)"
                  size="md"
                  color="error"
                  variant="outline"
                  :loading="cancellingId === row.original.id"
                  @click="cancelJob(row.original.id)"
                >
                  Cancel
                </UButton>
                <UButton
                  v-if="row.original.status === 'failed'"
                  size="md"
                  color="primary"
                  variant="outline"
                  :loading="retryingId === row.original.id"
                  @click="retryJob(row.original.id)"
                >
                  Retry
                </UButton>
              </div>
            </template>
          </UTable>
        </UCard>

        <UCard>
          <template #header>
            <span class="font-medium text-sm">History log ({{ history.length }})</span>
          </template>

          <UEmpty
            v-if="!loading && history.length === 0"
            icon="i-material-symbols:history-rounded"
            title="No history events yet"
            description="Completed, failed, and cancelled activity will appear here."
            variant="naked"
          />
          <UTable v-else :data="history" :columns="historyColumns" :loading="loading">
            <template #time-cell="{ row }">
              <span class="text-[13px] text-muted tabular-nums whitespace-nowrap">
                {{ formatTimestamp(row.original.time) }}
              </span>
            </template>
            <template #kind-cell="{ row }">
              <span
                class="text-[13px] font-medium whitespace-nowrap"
                :class="row.original.kind === 'failed' ? 'text-error' : 'text-default'"
              >
                {{ sentenceCase(row.original.kind) }}
              </span>
            </template>
          </UTable>
        </UCard>

        <UModal
          v-model:open="confirmClearFailed"
          title="Clear failed jobs?"
          :description="`This removes ${failedJobsCount} failed job record(s) from Activity. Downloaded files in your library are not affected.`"
        >
          <template #footer="{ close }">
            <div class="flex justify-end gap-2 w-full">
              <UButton color="neutral" variant="ghost" :disabled="clearingFailed" @click="close">
                Cancel
              </UButton>
              <UButton color="error" :loading="clearingFailed" @click="clearFailedJobs">
                Clear {{ failedJobsCount }} failed job(s)
              </UButton>
            </div>
          </template>
        </UModal>
      </div>
    </template>
  </UDashboardPanel>
</template>
