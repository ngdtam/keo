<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { apiGet } from '../api'
import StatusDot from '../components/StatusDot.vue'

interface AttentionItem {
  href: string
  artist: string
  title: string
}

interface DailyDownloadPoint {
  date: string
  downloaded: number
  failed: number
}

interface FormatBreakdownItem {
  label: string
  count: number
  bytes: number
  size_human: string
  percent: number
}

interface DashboardData {
  review_count: number
  library_count: number
  library_size: string
  missing_count: number
  active_count: number
  failed_count: number
  attention: AttentionItem[]
  charts: {
    downloads_daily: DailyDownloadPoint[]
    formats: FormatBreakdownItem[]
  }
  auth_error: string
  gaps: string[]
  warnings: string[]
}

const dateFormatter = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short' })

const data = ref<DashboardData | null>(null)
const error = ref('')
const range = ref<14 | 30>(14)

const totalIssues = computed(() => {
  if (!data.value) return 0
  return (data.value.auth_error ? 1 : 0) + data.value.gaps.length + data.value.warnings.length
})

const visibleDays = computed<DailyDownloadPoint[]>(() => {
  const days = data.value?.charts?.downloads_daily ?? []
  return days.slice(-range.value)
})

const totalDownloaded = computed(() =>
  visibleDays.value.reduce((sum, day) => sum + day.downloaded, 0),
)

const totalFailed = computed(() =>
  visibleDays.value.reduce((sum, day) => sum + day.failed, 0),
)

const maxDayTotal = computed(() =>
  visibleDays.value.reduce((max, day) => Math.max(max, day.downloaded + day.failed), 0),
)

function formatAxisDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number)
  if (!y || !m || !d) return iso
  return dateFormatter.format(new Date(y, m - 1, d))
}

const axisTicks = computed(() => {
  const days = visibleDays.value
  if (days.length === 0) return []
  const mid = Math.floor((days.length - 1) / 2)
  return [
    formatAxisDate(days[0].date),
    formatAxisDate(days[mid].date),
    formatAxisDate(days[days.length - 1].date),
  ]
})

function formatDayTooltip(day: DailyDownloadPoint): string {
  const label = formatAxisDate(day.date)
  if (day.downloaded === 0 && day.failed === 0) return `${label}: 0 downloads`
  const parts: string[] = []
  if (day.downloaded > 0) parts.push(`${day.downloaded} downloaded`)
  if (day.failed > 0) parts.push(`${day.failed} failed`)
  return `${label}: ${parts.join(', ')}`
}

function dayBarHeights(day: DailyDownloadPoint): { downloaded: number; failed: number } {
  const max = Math.max(1, maxDayTotal.value)
  const cap = 90
  let dl = day.downloaded > 0 ? Math.max(3, Math.round((day.downloaded / max) * cap)) : 0
  let fl = day.failed > 0 ? Math.max(3, Math.round((day.failed / max) * cap)) : 0
  if (dl > 0 && fl > 0 && dl + fl > cap) {
    if (dl >= fl) dl = cap - fl
    else fl = cap - dl
  }
  return { downloaded: dl, failed: fl }
}

function formatSwatchClass(label: string, idx: number): string {
  if (label === 'Other') return 'bg-stone-300 dark:bg-stone-600'
  return ['bg-primary', 'bg-success', 'bg-stone-500 dark:bg-stone-400'][idx] ?? 'bg-stone-400'
}

onMounted(async () => {
  try {
    data.value = await apiGet<DashboardData>('/api/dashboard')
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load dashboard'
  }
})
</script>

<template>
  <UDashboardPanel id="home">
    <template #header>
      <UDashboardNavbar title="Home" />
    </template>

    <template #body>
      <div class="flex flex-col gap-5">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <UAlert
          v-if="data && totalIssues > 0"
          color="warning"
          variant="subtle"
          title="Attention needed"
        >
          <template #description>
            <ul class="list-disc list-inside space-y-1 text-sm">
              <li v-if="data.auth_error">{{ data.auth_error }}</li>
              <li v-for="gap in data.gaps" :key="gap">{{ gap }}</li>
              <li v-for="warn in data.warnings" :key="warn">{{ warn }}</li>
            </ul>
          </template>
        </UAlert>

        <!-- Loading KPI strip -->
        <div
          v-if="!data && !error"
          class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 border border-default rounded-[4px] divide-y sm:divide-y-0 sm:divide-x divide-default bg-elevated/50 overflow-hidden"
        >
          <div v-for="n in 4" :key="n" class="p-5 flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <USkeleton class="h-3.5 w-16" />
              <USkeleton class="size-4" />
            </div>
            <div class="flex items-baseline justify-between">
              <USkeleton class="h-8 w-16" />
              <USkeleton class="h-3.5 w-14" />
            </div>
          </div>
        </div>

        <!-- Connected 4-KPI strip -->
        <div
          v-else-if="data"
          class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 border border-default rounded-[4px] divide-y sm:divide-y-0 sm:divide-x divide-default bg-elevated/50 overflow-hidden"
        >
          <RouterLink
            to="/library"
            class="p-5 flex flex-col gap-2 hover:bg-elevated transition-colors"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="text-[13px] font-medium text-muted">Library</span>
              <UIcon name="i-material-symbols:library-music-outline-rounded" class="size-4 text-muted shrink-0" />
            </div>
            <div class="flex items-baseline justify-between gap-2">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.library_count }}
              </span>
              <span class="text-[13px] text-muted tabular-nums">
                {{ data.library_size }}
              </span>
            </div>
          </RouterLink>

          <RouterLink
            to="/review"
            class="p-5 flex flex-col gap-2 hover:bg-elevated transition-colors"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="text-[13px] font-medium text-muted">Review</span>
              <UIcon name="i-material-symbols:inbox-outline-rounded" class="size-4 text-muted shrink-0" />
            </div>
            <div class="flex items-baseline justify-between gap-2">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.review_count }}
              </span>
              <StatusDot v-if="data.review_count > 0" tone="primary" label="waiting" />
              <span v-else class="text-[13px] text-muted">waiting</span>
            </div>
          </RouterLink>

          <RouterLink
            to="/activity"
            class="p-5 flex flex-col gap-2 hover:bg-elevated transition-colors"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="text-[13px] font-medium text-muted">Jobs</span>
              <UIcon name="i-material-symbols:monitoring-rounded" class="size-4 text-muted shrink-0" />
            </div>
            <div class="flex items-baseline justify-between gap-2">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.active_count }}
              </span>
              <StatusDot v-if="data.failed_count > 0" tone="error" :label="`${data.failed_count} failed`" class="tabular-nums" />
              <StatusDot v-else :tone="data.active_count > 0 ? 'primary' : 'success'" label="active" />
            </div>
          </RouterLink>

          <RouterLink
            to="/library?filter=missing"
            class="p-5 flex flex-col gap-2 hover:bg-elevated transition-colors"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="text-[13px] font-medium text-muted">Missing</span>
              <UIcon name="i-material-symbols:warning-outline-rounded" class="size-4 text-muted shrink-0" />
            </div>
            <div class="flex items-baseline justify-between gap-2">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.missing_count }}
              </span>
              <StatusDot
                :tone="data.missing_count > 0 ? 'warning' : 'success'"
                :label="data.missing_count > 0 ? 'tracks' : 'complete'"
              />
            </div>
          </RouterLink>
        </div>

        <!-- Loading 8/4 graph overview strip -->
        <div
          v-if="!data && !error"
          class="grid grid-cols-1 lg:grid-cols-12 border border-default rounded-[4px] divide-y lg:divide-y-0 lg:divide-x divide-default bg-elevated/50 overflow-hidden"
        >
          <div class="lg:col-span-8 p-5 flex flex-col justify-between gap-3 min-h-[192px]">
            <div class="flex items-center justify-between">
              <USkeleton class="h-4 w-28" />
              <USkeleton class="h-6 w-20" />
            </div>
            <USkeleton class="h-24 w-full" />
            <div class="flex items-center justify-between">
              <USkeleton class="h-3 w-12" />
              <USkeleton class="h-3 w-12" />
              <USkeleton class="h-3 w-12" />
            </div>
          </div>
          <div class="lg:col-span-4 p-5 flex flex-col justify-between gap-3 min-h-[192px]">
            <div class="flex items-center justify-between">
              <USkeleton class="h-4 w-24" />
              <USkeleton class="h-3.5 w-14" />
            </div>
            <USkeleton class="h-2.5 w-full" />
            <div class="flex flex-col gap-2">
              <USkeleton v-for="n in 3" :key="n" class="h-4 w-full" />
            </div>
          </div>
        </div>

        <!-- 8/4 analog telemetry overview strip -->
        <div
          v-else-if="data"
          class="grid grid-cols-1 lg:grid-cols-12 border border-default rounded-[4px] divide-y lg:divide-y-0 lg:divide-x divide-default bg-elevated/50 overflow-hidden"
        >
          <!-- Downloads bar chart -->
          <div class="lg:col-span-8 p-5 flex flex-col justify-between gap-3 min-h-[192px]">
            <div class="flex items-start justify-between gap-3">
              <div>
                <p class="text-sm font-semibold text-highlighted">Downloads</p>
                <p class="text-xs text-muted tabular-nums mt-0.5">
                  {{ totalDownloaded }} tracks<span v-if="totalFailed > 0" class="text-error"> · {{ totalFailed }} failed</span>
                </p>
              </div>
              <UFieldGroup size="sm">
                <UButton
                  type="button"
                  color="neutral"
                  :variant="range === 14 ? 'solid' : 'outline'"
                  @click="range = 14"
                >
                  14d
                </UButton>
                <UButton
                  type="button"
                  color="neutral"
                  :variant="range === 30 ? 'solid' : 'outline'"
                  @click="range = 30"
                >
                  30d
                </UButton>
              </UFieldGroup>
            </div>

            <div
              v-if="totalDownloaded === 0 && totalFailed === 0"
              class="h-24 flex items-center justify-center text-sm text-muted gap-1.5"
            >
              <span>No downloads in the last {{ range }} days.</span>
              <RouterLink to="/search" class="text-primary hover:underline">
                Search music
              </RouterLink>
            </div>
            <div v-else class="flex flex-col gap-1.5">
              <div
                class="relative h-24 flex items-end gap-1 pt-1"
                role="img"
                :aria-label="`Downloads over the last ${range} days: ${totalDownloaded} downloaded, ${totalFailed} failed`"
              >
                <div class="pointer-events-none absolute inset-x-0 top-1/2 border-t border-dashed border-default/60" />
                <UTooltip
                  v-for="day in visibleDays"
                  :key="day.date"
                  :text="formatDayTooltip(day)"
                >
                  <div
                    class="relative flex-1 h-full flex flex-col justify-end items-stretch gap-[1px] group cursor-default focus:outline-none focus-visible:ring-1 focus-visible:ring-primary rounded-[2px]"
                    tabindex="0"
                    :aria-label="formatDayTooltip(day)"
                  >
                    <span
                      v-if="day.failed > 0"
                      class="w-full bg-error rounded-t-[2px] transition-opacity group-hover:opacity-80"
                      :style="{ height: `${dayBarHeights(day).failed}px` }"
                    />
                    <span
                      v-if="day.downloaded > 0"
                      class="w-full bg-primary rounded-[2px] transition-opacity group-hover:opacity-80"
                      :style="{ height: `${dayBarHeights(day).downloaded}px` }"
                    />
                    <span
                      v-if="day.downloaded === 0 && day.failed === 0"
                      class="w-full h-[2px] bg-border/70 rounded-full"
                    />
                  </div>
                </UTooltip>
              </div>
              <div v-if="axisTicks.length === 3" class="flex items-center justify-between text-[11px] text-muted tabular-nums">
                <span>{{ axisTicks[0] }}</span>
                <span>{{ axisTicks[1] }}</span>
                <span>{{ axisTicks[2] }}</span>
              </div>
            </div>
          </div>

          <!-- Audio format breakdown -->
          <div class="lg:col-span-4 p-5 flex flex-col justify-between gap-3 min-h-[192px]">
            <div class="flex items-baseline justify-between gap-2">
              <p class="text-sm font-semibold text-highlighted">Audio format</p>
              <span class="text-xs font-medium text-muted tabular-nums">{{ data.library_size }}</span>
            </div>

            <div
              v-if="data.charts.formats.length === 0"
              class="flex-1 flex items-center justify-center text-sm text-muted"
            >
              No audio files on disk yet.
            </div>
            <div v-else class="flex flex-col gap-3">
              <div class="h-2.5 w-full flex gap-[2px] rounded-[2px] overflow-hidden bg-muted">
                <UTooltip
                  v-for="(seg, idx) in data.charts.formats"
                  :key="seg.label"
                  :text="`${seg.label}: ${seg.count} tracks (${seg.size_human})`"
                >
                  <span
                    class="h-full first:rounded-l-[2px] last:rounded-r-[2px]"
                    :class="formatSwatchClass(seg.label, idx)"
                    :style="{ width: `${Math.max(seg.percent, 2)}%` }"
                  />
                </UTooltip>
              </div>

              <div class="flex flex-col gap-1.5">
                <UTooltip
                  v-for="(seg, idx) in data.charts.formats"
                  :key="seg.label"
                  :text="`${seg.label}: ${seg.size_human}`"
                >
                  <div class="flex items-center justify-between gap-2 text-sm cursor-default">
                    <span class="inline-flex items-center gap-2 min-w-0">
                      <span
                        class="size-2 rounded-[2px] shrink-0"
                        :class="formatSwatchClass(seg.label, idx)"
                      />
                      <span class="truncate text-default">{{ seg.label }}</span>
                    </span>
                    <span class="inline-flex items-baseline gap-2 shrink-0 tabular-nums">
                      <span class="font-medium text-highlighted">{{ seg.count }}</span>
                      <span class="text-xs text-muted w-9 text-right">{{ seg.percent }}%</span>
                    </span>
                  </div>
                </UTooltip>
              </div>
            </div>
          </div>
        </div>

        <!-- Attention / Recent queue summary -->
        <UCard v-if="data">
          <template #header>
            <div class="flex items-center justify-between gap-2">
              <div>
                <p class="text-sm font-semibold text-highlighted">Attention &amp; Activity</p>
                <p class="text-xs text-muted">Failed or pending items needing a retry or review</p>
              </div>
              <RouterLink to="/activity" class="text-sm text-primary hover:underline">
                Open activity
              </RouterLink>
            </div>
          </template>

          <div v-if="data.attention.length > 0" class="divide-y divide-default">
            <div
              v-for="item in data.attention"
              :key="item.href"
              class="py-2.5 first:pt-0 last:pb-0 flex items-center justify-between gap-3 text-sm"
            >
              <RouterLink :to="item.href" class="group min-w-0 flex-1">
                <p class="truncate font-track group-hover:text-primary transition-colors">{{ item.title }}</p>
                <p class="truncate text-sm text-muted">{{ item.artist }}</p>
              </RouterLink>
              <StatusDot tone="warning" label="Check" class="shrink-0" />
            </div>
          </div>
          <p v-else class="text-sm text-muted">
            Everything is up to date. No failed downloads or pending errors.
          </p>
        </UCard>
      </div>
    </template>
  </UDashboardPanel>
</template>
