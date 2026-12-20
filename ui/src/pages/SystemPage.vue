<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import type { NavigationMenuItem, TableColumn } from '@nuxt/ui'
import { apiDelete, apiGet, apiPostJson } from '../api'
import { useSidebarState } from '../composables/useSidebarState'
import StatusDot from '../components/StatusDot.vue'

type SystemSection = 'status' | 'tasks' | 'backups' | 'events' | 'logs'

interface HealthIssue {
  level: 'error' | 'warn' | 'warning' | 'info' | string
  key: string
  message: string
  action_label: string
  action_to: string
  check_action: string | null
}

interface DiskSpaceRow {
  label: string
  path: string
  free_bytes: number
  total_bytes: number
  used_bytes: number
  percent_used: number
  writable: boolean
}

interface PackageRow {
  name: string
  label: string
  installed: string
  latest: string | null
  update_available: boolean
}

interface AppUpdate {
  installed: string
  latest: string | null
  update_available: boolean
  release_url: string | null
}

interface AboutInfo {
  app: string
  version: string
  app_update: AppUpdate | null
  python_version: string
  sqlite_version: string
  schema_version: number
  docker: boolean
  data_dir: string
  music_dir: string
  uptime_seconds: number
  ffmpeg_found: boolean
  packages: PackageRow[]
}

interface DiagnosticsResponse {
  health_issues: HealthIssue[]
  disk_space: DiskSpaceRow[]
  about: AboutInfo
}

interface TaskRow {
  name: string
  label: string
  description: string
  interval_hours: number
  last_run: string | null
  last_duration_ms: number | null
  last_summary: string
  next_run: string | null
  running: boolean
}

interface BackupRow {
  name: string
  kind: 'zip' | 'folder' | string
  created_at: string
  size: number
  trigger: string
}

interface SystemEventRow {
  id: number
  time: string
  song: string
  kind: string
  detail: string
  level: string
  component: string
}

interface LogFileRow {
  name: string
  size: number
  modified_at: string
}

const route = useRoute()
const toast = useToast()
const { healthCount, healthLevel, refreshSidebar } = useSidebarState()

const activeSection = computed<SystemSection>(() => {
  const sec = route.meta.section
  if (sec === 'tasks' || sec === 'backups' || sec === 'events' || sec === 'logs') return sec
  return 'status'
})

const systemNav = computed<NavigationMenuItem[][]>(() => [
  [
    {
      label: 'Status',
      icon: 'i-material-symbols:health-and-safety-outline-rounded',
      to: '/system/status',
      active: route.path === '/system' || route.path === '/system/status',
      badge:
        healthCount.value > 0
          ? { label: String(healthCount.value), color: healthLevel.value === 'error' ? 'error' : 'warning' }
          : undefined,
    },
    { label: 'Tasks', icon: 'i-material-symbols:schedule-rounded', to: '/system/tasks' },
    { label: 'Backups', icon: 'i-material-symbols:archive-outline-rounded', to: '/system/backups' },
    { label: 'Events', icon: 'i-material-symbols:event-note-outline-rounded', to: '/system/events' },
    { label: 'Logs', icon: 'i-material-symbols:article-outline-rounded', to: '/system/logs' },
  ],
])

const loading = ref(false)
const error = ref('')
const busy = ref('')

// Status
const diagnostics = ref<DiagnosticsResponse | null>(null)
const diagnosticsFetchedAt = ref(0)
const nowMs = ref(Date.now())
let uptimeTimer: ReturnType<typeof setInterval> | undefined

const liveUptimeSeconds = computed(() => {
  if (!diagnostics.value) return 0
  const elapsed = Math.max(0, Math.floor((nowMs.value - diagnosticsFetchedAt.value) / 1000))
  return diagnostics.value.about.uptime_seconds + elapsed
})

// Tasks
const tasks = ref<TaskRow[]>([])
let taskPollTimer: ReturnType<typeof setInterval> | undefined

// Backups
const backups = ref<BackupRow[]>([])
const lastBackup = ref<string | null>(null)
const deleteBackupTarget = ref<string | null>(null)

// Events
const events = ref<SystemEventRow[]>([])
const eventsTotal = ref(0)
const eventsPage = ref(1)
const eventsPageSize = ref(50)
const eventLevel = ref('all')
const eventComponent = ref('all')
const confirmClearEvents = ref(false)

// Logs
const logDir = ref('')
const logLevel = ref('INFO')
const logFiles = ref<LogFileRow[]>([])
const confirmClearLogs = ref(false)

const levelOptions = [
  { label: 'All levels', value: 'all' },
  { label: 'Info', value: 'info' },
  { label: 'Warn', value: 'warn' },
  { label: 'Error', value: 'error' },
]

const componentOptions = [
  { label: 'All sources', value: 'all' },
  { label: 'Activity', value: 'activity' },
  { label: 'Worker', value: 'worker' },
  { label: 'Scheduler', value: 'scheduler' },
  { label: 'Auth', value: 'auth' },
]

const diskColumns: TableColumn<DiskSpaceRow>[] = [
  { accessorKey: 'label', header: 'Location' },
  { accessorKey: 'path', header: 'Path' },
  { id: 'usage', header: 'Usage' },
  { id: 'free', header: 'Free' },
  { id: 'total', header: 'Total' },
]

const packageColumns: TableColumn<PackageRow>[] = [
  { accessorKey: 'label', header: 'Package' },
  { accessorKey: 'installed', header: 'Installed' },
  { id: 'latest', header: 'Latest' },
  { id: 'status', header: 'Status' },
]

const taskColumns: TableColumn<TaskRow>[] = [
  { id: 'task', header: 'Task' },
  { id: 'interval', header: 'Interval' },
  { id: 'last_run', header: 'Last run' },
  { id: 'duration', header: 'Duration' },
  { id: 'next_run', header: 'Next run' },
  { id: 'summary', header: 'Last result' },
  { id: 'actions', header: '' },
]

const backupColumns: TableColumn<BackupRow>[] = [
  { accessorKey: 'name', header: 'File' },
  { accessorKey: 'trigger', header: 'Type' },
  { id: 'created', header: 'Created' },
  { id: 'size', header: 'Size' },
  { id: 'actions', header: '' },
]

const eventColumns: TableColumn<SystemEventRow>[] = [
  { accessorKey: 'level', header: 'Level' },
  { id: 'time', header: 'Time' },
  { accessorKey: 'component', header: 'Source' },
  { accessorKey: 'song', header: 'Subject' },
  { accessorKey: 'kind', header: 'Event' },
  { accessorKey: 'detail', header: 'Detail' },
]

const logColumns: TableColumn<LogFileRow>[] = [
  { accessorKey: 'name', header: 'Filename' },
  { id: 'size', header: 'Size' },
  { id: 'modified', header: 'Last modified' },
  { id: 'actions', header: '' },
]

const totalEventPages = computed(() => Math.max(1, Math.ceil(eventsTotal.value / eventsPageSize.value)))

function formatBytes(bytes: number): string {
  if (!bytes || bytes <= 0) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  let val = bytes
  let idx = 0
  while (val >= 1024 && idx < units.length - 1) {
    val /= 1024
    idx += 1
  }
  return `${idx === 0 ? val : val.toFixed(1)} ${units[idx]}`
}

function formatDurationMs(ms: number | null): string {
  if (ms === null || ms === undefined) return '—'
  if (ms < 1000) return `${ms} ms`
  const secs = Math.floor(ms / 1000)
  const mins = Math.floor(secs / 60)
  const rem = secs % 60
  return mins > 0 ? `${mins}m ${rem}s` : `${secs}s`
}

function formatUptime(totalSeconds: number): string {
  const days = Math.floor(totalSeconds / 86400)
  const hours = Math.floor((totalSeconds % 86400) / 3600)
  const mins = Math.floor((totalSeconds % 3600) / 60)
  const secs = totalSeconds % 60
  const pad = (n: number) => String(n).padStart(2, '0')
  const hms = `${pad(hours)}:${pad(mins)}:${pad(secs)}`
  return days > 0 ? `${days}d ${hms}` : hms
}

function formatTimestamp(iso: string | null): string {
  if (!iso) return 'Never'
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

function formatRelative(iso: string | null): string {
  if (!iso) return 'Never'
  const dt = new Date(iso)
  if (Number.isNaN(dt.getTime())) return iso
  const diffSec = Math.round((dt.getTime() - Date.now()) / 1000)
  const abs = Math.abs(diffSec)
  const fmt = (val: number, unit: string) =>
    diffSec >= 0 ? `in ${val} ${unit}${val === 1 ? '' : 's'}` : `${val} ${unit}${val === 1 ? '' : 's'} ago`
  if (abs < 60) return diffSec >= 0 ? 'in a few seconds' : 'just now'
  if (abs < 3600) return fmt(Math.round(abs / 60), 'min')
  if (abs < 86400) return fmt(Math.round(abs / 3600), 'hour')
  return fmt(Math.round(abs / 86400), 'day')
}

function formatInterval(hours: number): string {
  if (hours >= 24 && hours % 24 === 0) {
    const days = hours / 24
    return days === 1 ? '1 day' : `${days} days`
  }
  return `${hours}h`
}

function levelColor(level: string): 'error' | 'warning' | 'info' | 'success' | 'neutral' {
  if (level === 'error') return 'error'
  if (level === 'warn' || level === 'warning') return 'warning'
  if (level === 'info') return 'info'
  if (level === 'ok') return 'success'
  return 'neutral'
}

function sentenceCase(raw: string): string {
  const clean = raw.replace(/_/g, ' ').trim()
  if (!clean) return '—'
  return clean.charAt(0).toUpperCase() + clean.slice(1)
}

function eventKindClass(kind: string): string {
  if (kind === 'failed' || kind === 'task_failed') return 'text-error'
  if (kind === 'backoff' || kind === 'rate_limited' || kind === 'pull_failed') return 'text-warning'
  return 'text-default'
}

function showError(err: unknown, fallback: string) {
  toast.add({
    title: err instanceof Error ? err.message : fallback,
    color: 'error',
  })
}

function stopUptimeTicker() {
  if (uptimeTimer !== undefined) {
    clearInterval(uptimeTimer)
    uptimeTimer = undefined
  }
}

function startUptimeTicker() {
  stopUptimeTicker()
  uptimeTimer = setInterval(() => {
    if (document.visibilityState === 'visible') {
      nowMs.value = Date.now()
    }
  }, 1000)
}

function stopTaskPolling() {
  if (taskPollTimer !== undefined) {
    clearInterval(taskPollTimer)
    taskPollTimer = undefined
  }
}

function syncTaskPolling() {
  const anyRunning = tasks.value.some((t) => t.running)
  if (anyRunning && activeSection.value === 'tasks' && taskPollTimer === undefined) {
    taskPollTimer = setInterval(() => {
      if (document.visibilityState === 'visible') {
        void loadTasks(true)
      }
    }, 2000)
  } else if (!anyRunning || activeSection.value !== 'tasks') {
    stopTaskPolling()
  }
}

async function loadDiagnostics() {
  loading.value = true
  error.value = ''
  try {
    diagnostics.value = await apiGet<DiagnosticsResponse>('/api/system/diagnostics')
    diagnosticsFetchedAt.value = Date.now()
    nowMs.value = diagnosticsFetchedAt.value
    if (activeSection.value === 'status') startUptimeTicker()
    void refreshSidebar(route.path)
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load system diagnostics'
  } finally {
    loading.value = false
  }
}

async function checkUpdates() {
  busy.value = 'updates'
  try {
    await apiPostJson('/api/system/check-updates')
    toast.add({ title: 'Checked for updates', color: 'success' })
    await loadDiagnostics()
  } catch (err) {
    showError(err, 'Update check failed')
  } finally {
    busy.value = ''
  }
}

async function checkCookieNow() {
  busy.value = 'cookie-check'
  try {
    await apiPostJson('/api/settings/cookie/check')
    toast.add({ title: 'Cookie checked', color: 'success' })
    await loadDiagnostics()
  } catch (err) {
    showError(err, 'Cookie check failed')
  } finally {
    busy.value = ''
  }
}

async function loadTasks(silent = false) {
  if (!silent) {
    loading.value = true
    error.value = ''
  }
  try {
    const res = await apiGet<{ tasks: TaskRow[] }>('/api/system/tasks')
    tasks.value = res.tasks
    syncTaskPolling()
  } catch (err) {
    if (!silent) {
      error.value = err instanceof Error ? err.message : 'Failed to load tasks'
    }
  } finally {
    if (!silent) loading.value = false
  }
}

async function runTask(name: string) {
  busy.value = `task:${name}`
  try {
    await apiPostJson(`/api/system/tasks/${encodeURIComponent(name)}/run`)
    toast.add({ title: `Started ${name}`, color: 'success' })
    await loadTasks(true)
  } catch (err) {
    showError(err, 'Failed to start task')
  } finally {
    busy.value = ''
  }
}

async function loadBackups() {
  loading.value = true
  error.value = ''
  try {
    const res = await apiGet<{ backups: BackupRow[]; last_backup: string | null }>('/api/system/backups')
    backups.value = res.backups
    lastBackup.value = res.last_backup
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load backups'
  } finally {
    loading.value = false
  }
}

async function createBackup() {
  busy.value = 'backup-create'
  try {
    const res = await apiPostJson<{ ok: boolean; backup: string; backups: BackupRow[]; last_backup: string | null }>(
      '/api/system/backups',
    )
    backups.value = res.backups
    lastBackup.value = res.last_backup
    toast.add({ title: `Created ${res.backup}`, color: 'success' })
  } catch (err) {
    showError(err, 'Failed to create backup')
  } finally {
    busy.value = ''
  }
}

async function confirmDeleteBackup() {
  const name = deleteBackupTarget.value
  if (!name) return
  busy.value = 'backup-delete'
  try {
    await apiDelete(`/api/system/backups/${encodeURIComponent(name)}`)
    deleteBackupTarget.value = null
    toast.add({ title: `Deleted ${name}`, color: 'neutral' })
    await loadBackups()
  } catch (err) {
    showError(err, 'Failed to delete backup')
  } finally {
    busy.value = ''
  }
}

async function loadEvents() {
  loading.value = true
  error.value = ''
  try {
    const params = new URLSearchParams({
      level: eventLevel.value,
      component: eventComponent.value,
      page: String(eventsPage.value),
      page_size: String(eventsPageSize.value),
    })
    const res = await apiGet<{
      items: SystemEventRow[]
      total: number
      page: number
      page_size: number
    }>(`/api/system/events?${params.toString()}`)
    events.value = res.items
    eventsTotal.value = res.total
    eventsPage.value = res.page
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load events'
  } finally {
    loading.value = false
  }
}

async function clearEventsNow() {
  busy.value = 'events-clear'
  try {
    const res = await apiDelete<{ ok: boolean; cleared: number }>('/api/system/events')
    confirmClearEvents.value = false
    toast.add({ title: `Cleared ${res.cleared} event(s)`, color: 'neutral' })
    eventsPage.value = 1
    await loadEvents()
  } catch (err) {
    showError(err, 'Failed to clear events')
  } finally {
    busy.value = ''
  }
}

async function loadLogs() {
  loading.value = true
  error.value = ''
  try {
    const res = await apiGet<{ log_dir: string; level: string; files: LogFileRow[] }>('/api/system/logs')
    logDir.value = res.log_dir
    logLevel.value = res.level
    logFiles.value = res.files
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load logs'
  } finally {
    loading.value = false
  }
}

async function clearLogsNow() {
  busy.value = 'logs-clear'
  try {
    await apiDelete('/api/system/logs')
    confirmClearLogs.value = false
    toast.add({ title: 'Logs cleared', color: 'neutral' })
    await loadLogs()
  } catch (err) {
    showError(err, 'Failed to clear logs')
  } finally {
    busy.value = ''
  }
}

function loadActiveSection() {
  stopTaskPolling()
  stopUptimeTicker()
  if (activeSection.value === 'status') void loadDiagnostics()
  else if (activeSection.value === 'tasks') void loadTasks()
  else if (activeSection.value === 'backups') void loadBackups()
  else if (activeSection.value === 'events') void loadEvents()
  else void loadLogs()
}

watch(activeSection, loadActiveSection)
watch([eventLevel, eventComponent], () => {
  eventsPage.value = 1
  if (activeSection.value === 'events') void loadEvents()
})

onMounted(loadActiveSection)
onBeforeUnmount(() => {
  stopTaskPolling()
  stopUptimeTicker()
})
</script>

<template>
  <UDashboardPanel id="system">
    <template #header>
      <UDashboardNavbar title="System">
        <template #right>
          <UButton
            color="neutral"
            variant="outline"
            size="md"
            icon="i-material-symbols:refresh-rounded"
            :loading="loading"
            @click="loadActiveSection"
          >
            Refresh
          </UButton>
        </template>
      </UDashboardNavbar>

      <UDashboardToolbar>
        <UNavigationMenu :items="systemNav" highlight class="-mx-1 flex-1" />
      </UDashboardToolbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-5">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <!-- Status -->
        <template v-if="activeSection === 'status'">
          <UCard>
            <template #header>
              <div class="flex items-center justify-between gap-2">
                <span class="font-medium text-sm">Health</span>
                <StatusDot
                  v-if="diagnostics"
                  :tone="diagnostics.health_issues.length > 0 ? (healthLevel === 'error' ? 'error' : 'warning') : 'success'"
                  :label="diagnostics.health_issues.length === 0 ? 'All healthy' : `${diagnostics.health_issues.length} issue(s)`"
                />
              </div>
            </template>

            <div v-if="loading && !diagnostics" class="flex flex-col gap-2">
              <USkeleton class="h-10 w-full" />
            </div>
            <UAlert
              v-else-if="diagnostics && diagnostics.health_issues.length === 0"
              color="success"
              variant="soft"
              icon="i-material-symbols:check-circle-outline-rounded"
              description="No active health issues detected."
            />
            <div v-else-if="diagnostics" class="divide-y divide-default">
              <div
                v-for="issue in diagnostics.health_issues"
                :key="issue.key"
                class="py-3 first:pt-0 last:pb-0 flex flex-wrap items-center justify-between gap-3"
              >
                <div class="flex items-center gap-2.5 min-w-0">
                  <StatusDot :tone="levelColor(issue.level)" :label="sentenceCase(issue.level)" />
                  <span class="text-sm text-highlighted">{{ issue.message }}</span>
                </div>
                <div class="flex items-center gap-2 shrink-0">
                  <UButton
                    v-if="issue.check_action === 'cookie'"
                    size="sm"
                    color="neutral"
                    variant="outline"
                    :loading="busy === 'cookie-check'"
                    @click="checkCookieNow"
                  >
                    Check cookie
                  </UButton>
                  <UButton
                    v-if="issue.action_to"
                    size="sm"
                    color="neutral"
                    variant="outline"
                    :to="issue.action_to"
                  >
                    {{ issue.action_label || 'Open' }}
                  </UButton>
                </div>
              </div>
            </div>
          </UCard>

          <UCard>
            <template #header>
              <span class="font-medium text-sm">Disk Space</span>
            </template>

            <p v-if="diagnostics && diagnostics.disk_space.length === 0" class="text-sm text-muted">
              No storage folders configured.
            </p>
            <UTable
              v-else
              :data="diagnostics?.disk_space ?? []"
              :columns="diskColumns"
              :loading="loading && !diagnostics"
            >
              <template #path-cell="{ row }">
                <span class="text-xs text-muted break-all">{{ row.original.path }}</span>
              </template>
              <template #usage-cell="{ row }">
                <div class="flex items-center gap-2 min-w-36">
                  <UProgress
                    :model-value="row.original.percent_used"
                    size="sm"
                    :color="row.original.percent_used >= 90 ? 'error' : row.original.percent_used >= 75 ? 'warning' : 'primary'"
                    class="flex-1"
                  />
                  <span class="text-xs text-muted tabular-nums w-11 text-right">
                    {{ row.original.percent_used }}%
                  </span>
                </div>
              </template>
              <template #free-cell="{ row }">
                <span class="tabular-nums text-sm">{{ formatBytes(row.original.free_bytes) }}</span>
              </template>
              <template #total-cell="{ row }">
                <span class="tabular-nums text-sm text-muted">{{ formatBytes(row.original.total_bytes) }}</span>
              </template>
            </UTable>
          </UCard>

          <UCard>
            <template #header>
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="font-medium text-sm">About &amp; Updates</span>
                <UButton
                  size="sm"
                  color="neutral"
                  variant="outline"
                  icon="i-material-symbols:system-update-alt-rounded"
                  :loading="busy === 'updates'"
                  @click="checkUpdates"
                >
                  Check for updates
                </UButton>
              </div>
            </template>

            <div v-if="diagnostics" class="flex flex-col gap-5">
              <dl class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-6 gap-y-3 text-sm">
                <div>
                  <dt class="text-xs text-muted">Version</dt>
                  <dd class="font-medium tabular-nums flex items-center gap-2">
                    <span>{{ diagnostics.about.version }}</span>
                    <UBadge
                      v-if="diagnostics.about.app_update?.update_available"
                      color="warning"
                      variant="soft"
                    >
                      Latest {{ diagnostics.about.app_update.latest }}
                    </UBadge>
                    <a
                      v-if="diagnostics.about.app_update?.release_url"
                      :href="diagnostics.about.app_update.release_url"
                      target="_blank"
                      rel="noopener"
                      class="text-xs text-primary hover:underline"
                    >
                      Release notes
                    </a>
                  </dd>
                </div>
                <div>
                  <dt class="text-xs text-muted">Python</dt>
                  <dd class="font-medium tabular-nums">{{ diagnostics.about.python_version }}</dd>
                </div>
                <div>
                  <dt class="text-xs text-muted">Database</dt>
                  <dd class="font-medium tabular-nums">
                    SQLite {{ diagnostics.about.sqlite_version }} · Schema v{{ diagnostics.about.schema_version }}
                  </dd>
                </div>
                <div>
                  <dt class="text-xs text-muted">Runtime</dt>
                  <dd class="font-medium">{{ diagnostics.about.docker ? 'Docker' : 'Native' }}</dd>
                </div>
                <div>
                  <dt class="text-xs text-muted">Uptime</dt>
                  <dd class="font-medium font-mono tabular-nums">{{ formatUptime(liveUptimeSeconds) }}</dd>
                </div>
                <div>
                  <dt class="text-xs text-muted">FFmpeg</dt>
                  <dd>
                    <StatusDot
                      :tone="diagnostics.about.ffmpeg_found ? 'success' : 'warning'"
                      :label="diagnostics.about.ffmpeg_found ? 'Found' : 'Missing'"
                    />
                  </dd>
                </div>
                <div class="sm:col-span-2 lg:col-span-3">
                  <dt class="text-xs text-muted">Directories</dt>
                  <dd class="font-medium break-all">
                    <span class="text-muted font-normal">Music:</span>
                    <span class="font-mono ml-1">{{ diagnostics.about.music_dir || '—' }}</span>
                    <span class="text-muted font-normal mx-1.5">·</span>
                    <span class="text-muted font-normal">Data:</span>
                    <span class="font-mono ml-1">{{ diagnostics.about.data_dir || '—' }}</span>
                  </dd>
                </div>
              </dl>

              <UTable :data="diagnostics.about.packages" :columns="packageColumns">
                <template #installed-cell="{ row }">
                  <span class="tabular-nums text-sm">{{ row.original.installed }}</span>
                </template>
                <template #latest-cell="{ row }">
                  <span class="tabular-nums text-sm text-muted">{{ row.original.latest ?? '—' }}</span>
                </template>
                <template #status-cell="{ row }">
                  <StatusDot
                    v-if="row.original.update_available"
                    tone="warning"
                    label="Update available"
                  />
                  <StatusDot
                    v-else-if="row.original.latest"
                    tone="success"
                    label="Up to date"
                  />
                  <span v-else class="text-[13px] text-muted">Not checked</span>
                </template>
              </UTable>
            </div>
          </UCard>
        </template>

        <!-- Tasks -->
        <template v-else-if="activeSection === 'tasks'">
          <UCard>
            <template #header>
              <span class="font-medium text-sm">Scheduled tasks</span>
            </template>

            <UTable :data="tasks" :columns="taskColumns" :loading="loading && tasks.length === 0">
              <template #task-cell="{ row }">
                <div>
                  <p class="font-medium text-sm">{{ row.original.label }}</p>
                  <p v-if="row.original.description" class="text-xs text-muted">{{ row.original.description }}</p>
                </div>
              </template>
              <template #interval-cell="{ row }">
                <span class="text-sm tabular-nums whitespace-nowrap">{{ formatInterval(row.original.interval_hours) }}</span>
              </template>
              <template #last_run-cell="{ row }">
                <UTooltip :text="formatTimestamp(row.original.last_run)">
                  <span class="text-sm tabular-nums whitespace-nowrap">{{ formatRelative(row.original.last_run) }}</span>
                </UTooltip>
              </template>
              <template #duration-cell="{ row }">
                <span class="text-sm tabular-nums text-muted whitespace-nowrap">
                  {{ formatDurationMs(row.original.last_duration_ms) }}
                </span>
              </template>
              <template #next_run-cell="{ row }">
                <UTooltip :text="formatTimestamp(row.original.next_run)">
                  <span class="text-sm tabular-nums text-muted whitespace-nowrap">
                    {{ row.original.next_run ? formatRelative(row.original.next_run) : '—' }}
                  </span>
                </UTooltip>
              </template>
              <template #summary-cell="{ row }">
                <span class="text-xs text-muted">{{ row.original.last_summary || '—' }}</span>
              </template>
              <template #actions-cell="{ row }">
                <div class="flex justify-end">
                  <UButton
                    size="sm"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:play-arrow-rounded"
                    :loading="row.original.running || busy === `task:${row.original.name}`"
                    @click="runTask(row.original.name)"
                  >
                    {{ row.original.running ? 'Running' : 'Run now' }}
                  </UButton>
                </div>
              </template>
            </UTable>
          </UCard>
        </template>

        <!-- Backups -->
        <template v-else-if="activeSection === 'backups'">
          <UCard>
            <template #header>
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span class="font-medium text-sm">Backups</span>
                  <p class="text-xs text-muted tabular-nums">
                    Last backup: {{ lastBackup ?? 'Never' }}
                  </p>
                </div>
                <UButton
                  size="sm"
                  color="primary"
                  variant="solid"
                  icon="i-material-symbols:archive-outline-rounded"
                  :loading="busy === 'backup-create'"
                  @click="createBackup"
                >
                  Backup now
                </UButton>
              </div>
            </template>

            <UEmpty
              v-if="!loading && backups.length === 0"
              icon="i-material-symbols:archive-outline-rounded"
              title="No backups yet"
              description="Create a backup snapshot of keo.db and keo.toml."
            />
            <UTable v-else :data="backups" :columns="backupColumns" :loading="loading && backups.length === 0">
              <template #trigger-cell="{ row }">
                <span class="text-[13px] text-muted whitespace-nowrap">{{ sentenceCase(row.original.trigger) }}</span>
              </template>
              <template #created-cell="{ row }">
                <span class="text-sm tabular-nums whitespace-nowrap">{{ formatTimestamp(row.original.created_at) }}</span>
              </template>
              <template #size-cell="{ row }">
                <span class="text-sm tabular-nums text-muted whitespace-nowrap">{{ formatBytes(row.original.size) }}</span>
              </template>
              <template #actions-cell="{ row }">
                <div class="flex justify-end gap-2">
                  <UButton
                    size="sm"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:download-rounded"
                    :href="`/api/system/backups/${encodeURIComponent(row.original.name)}/download`"
                    download
                  >
                    Download
                  </UButton>
                  <UButton
                    size="sm"
                    color="error"
                    variant="outline"
                    icon="i-material-symbols:delete-outline-rounded"
                    @click="deleteBackupTarget = row.original.name"
                  >
                    Delete
                  </UButton>
                </div>
              </template>
            </UTable>
          </UCard>

          <UModal
            :open="Boolean(deleteBackupTarget)"
            title="Delete backup?"
            :description="`Permanently delete ${deleteBackupTarget}?`"
            @update:open="(v) => { if (!v) deleteBackupTarget = null }"
          >
            <template #footer>
              <div class="flex justify-end gap-2">
                <UButton color="neutral" variant="outline" @click="deleteBackupTarget = null">Cancel</UButton>
                <UButton color="error" variant="solid" :loading="busy === 'backup-delete'" @click="confirmDeleteBackup">
                  Delete
                </UButton>
              </div>
            </template>
          </UModal>
        </template>

        <!-- Events -->
        <template v-else-if="activeSection === 'events'">
          <UCard>
            <template #header>
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="font-medium text-sm">Events ({{ eventsTotal }})</span>
                <div class="flex flex-wrap items-center gap-2">
                  <USelect
                    v-model="eventLevel"
                    :items="levelOptions"
                    size="sm"
                    class="w-32"
                  />
                  <USelect
                    v-model="eventComponent"
                    :items="componentOptions"
                    size="sm"
                    class="w-36"
                  />
                  <UButton
                    size="sm"
                    color="error"
                    variant="outline"
                    icon="i-material-symbols:delete-sweep-rounded"
                    :disabled="eventsTotal === 0"
                    @click="confirmClearEvents = true"
                  >
                    Clear
                  </UButton>
                </div>
              </div>
            </template>

            <UEmpty
              v-if="!loading && events.length === 0"
              icon="i-material-symbols:event-note-outline-rounded"
              title="No matching events"
              description="Try changing the level or source filter."
            />
            <UTable v-else :data="events" :columns="eventColumns" :loading="loading && events.length === 0">
              <template #level-cell="{ row }">
                <StatusDot :tone="levelColor(row.original.level)" :label="sentenceCase(row.original.level)" />
              </template>
              <template #time-cell="{ row }">
                <span class="text-[13px] tabular-nums text-muted whitespace-nowrap">{{ formatTimestamp(row.original.time) }}</span>
              </template>
              <template #component-cell="{ row }">
                <span class="text-[13px] text-muted whitespace-nowrap">{{ sentenceCase(row.original.component) }}</span>
              </template>
              <template #kind-cell="{ row }">
                <span class="text-[13px] font-medium whitespace-nowrap" :class="eventKindClass(row.original.kind)">
                  {{ sentenceCase(row.original.kind) }}
                </span>
              </template>
              <template #detail-cell="{ row }">
                <span class="text-xs text-muted break-all">{{ row.original.detail || '—' }}</span>
              </template>
            </UTable>

            <template v-if="eventsTotal > 0" #footer>
              <div class="flex items-center justify-between gap-2 text-xs text-muted">
                <span class="tabular-nums">
                  Page {{ eventsPage }} of {{ totalEventPages }} ({{ eventsTotal }} total)
                </span>
                <div class="flex items-center gap-2">
                  <UButton
                    size="xs"
                    color="neutral"
                    variant="outline"
                    :disabled="eventsPage <= 1 || loading"
                    @click="eventsPage -= 1; loadEvents()"
                  >
                    Previous
                  </UButton>
                  <UButton
                    size="xs"
                    color="neutral"
                    variant="outline"
                    :disabled="eventsPage >= totalEventPages || loading"
                    @click="eventsPage += 1; loadEvents()"
                  >
                    Next
                  </UButton>
                </div>
              </div>
            </template>
          </UCard>

          <UModal
            v-model:open="confirmClearEvents"
            title="Clear all events?"
            description="This deletes all recorded activity and system events from SQLite."
          >
            <template #footer>
              <div class="flex justify-end gap-2">
                <UButton color="neutral" variant="outline" @click="confirmClearEvents = false">Cancel</UButton>
                <UButton color="error" variant="solid" :loading="busy === 'events-clear'" @click="clearEventsNow">
                  Clear events
                </UButton>
              </div>
            </template>
          </UModal>
        </template>

        <!-- Logs -->
        <template v-else>
          <UAlert
            color="info"
            variant="soft"
            :description="`Log directory: ${logDir || 'Not configured'} · Log level: ${logLevel}`"
          />

          <UCard>
            <template #header>
              <div class="flex items-center justify-between gap-2">
                <span class="font-medium text-sm">Log files</span>
                <UButton
                  size="sm"
                  color="error"
                  variant="outline"
                  icon="i-material-symbols:delete-sweep-rounded"
                  :disabled="logFiles.length === 0"
                  @click="confirmClearLogs = true"
                >
                  Clear logs
                </UButton>
              </div>
            </template>

            <UEmpty
              v-if="!loading && logFiles.length === 0"
              icon="i-material-symbols:article-outline-rounded"
              title="No log files yet"
              description="Logs are written to data/logs/keo.log when Kéo runs."
            />
            <UTable v-else :data="logFiles" :columns="logColumns" :loading="loading && logFiles.length === 0">
              <template #size-cell="{ row }">
                <span class="text-sm tabular-nums text-muted whitespace-nowrap">{{ formatBytes(row.original.size) }}</span>
              </template>
              <template #modified-cell="{ row }">
                <span class="text-sm tabular-nums whitespace-nowrap">{{ formatTimestamp(row.original.modified_at) }}</span>
              </template>
              <template #actions-cell="{ row }">
                <div class="flex justify-end">
                  <UButton
                    size="sm"
                    color="neutral"
                    variant="outline"
                    icon="i-material-symbols:download-rounded"
                    :href="`/api/system/logs/${encodeURIComponent(row.original.name)}/download`"
                    download
                  >
                    Download
                  </UButton>
                </div>
              </template>
            </UTable>
          </UCard>

          <UModal
            v-model:open="confirmClearLogs"
            title="Clear log files?"
            description="This truncates keo.log and removes rotated log files."
          >
            <template #footer>
              <div class="flex justify-end gap-2">
                <UButton color="neutral" variant="outline" @click="confirmClearLogs = false">Cancel</UButton>
                <UButton color="error" variant="solid" :loading="busy === 'logs-clear'" @click="clearLogsNow">
                  Clear logs
                </UButton>
              </div>
            </template>
          </UModal>
        </template>
      </div>
    </template>
  </UDashboardPanel>
</template>
