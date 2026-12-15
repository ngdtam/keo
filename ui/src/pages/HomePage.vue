<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { apiGet } from '../api'

interface AttentionItem {
  href: string
  artist: string
  title: string
}

interface DashboardData {
  review_count: number
  library_count: number
  library_size: string
  missing_count: number
  active_count: number
  failed_count: number
  attention: AttentionItem[]
  auth_error: string
  gaps: string[]
  warnings: string[]
}

const data = ref<DashboardData | null>(null)
const error = ref('')

const totalIssues = computed(() => {
  if (!data.value) return 0
  return (data.value.auth_error ? 1 : 0) + data.value.gaps.length + data.value.warnings.length
})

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
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />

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
          class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 border border-default rounded-md divide-y sm:divide-y-0 sm:divide-x divide-default bg-elevated/40 overflow-hidden"
        >
          <div v-for="n in 4" :key="n" class="p-5 flex flex-col gap-3">
            <USkeleton class="size-9 rounded-full" />
            <USkeleton class="h-3 w-20" />
            <USkeleton class="h-8 w-24" />
          </div>
        </div>

        <!-- Connected 4-KPI strip matching theme dashboard -->
        <div
          v-else-if="data"
          class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 border border-default rounded-md divide-y sm:divide-y-0 sm:divide-x divide-default bg-elevated/40 overflow-hidden"
        >
          <RouterLink
            to="/library"
            class="p-5 flex flex-col gap-3 hover:bg-elevated/70 transition-colors"
          >
            <span class="size-9 rounded-full bg-primary/10 ring-1 ring-inset ring-primary/25 text-primary flex items-center justify-center">
              <UIcon name="i-material-symbols:library-music-outline-rounded" class="size-5" />
            </span>
            <span class="text-xs font-medium uppercase tracking-wider text-muted">Library</span>
            <div class="flex items-center gap-2.5">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.library_count }}
              </span>
              <UBadge color="neutral" variant="subtle" class="tabular-nums">
                {{ data.library_size }}
              </UBadge>
            </div>
          </RouterLink>

          <RouterLink
            to="/review"
            class="p-5 flex flex-col gap-3 hover:bg-elevated/70 transition-colors"
          >
            <span class="size-9 rounded-full bg-primary/10 ring-1 ring-inset ring-primary/25 text-primary flex items-center justify-center">
              <UIcon name="i-material-symbols:inbox-outline-rounded" class="size-5" />
            </span>
            <span class="text-xs font-medium uppercase tracking-wider text-muted">Review</span>
            <div class="flex items-center gap-2.5">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.review_count }}
              </span>
              <UBadge :color="data.review_count > 0 ? 'primary' : 'neutral'" variant="subtle">
                waiting
              </UBadge>
            </div>
          </RouterLink>

          <RouterLink
            to="/activity"
            class="p-5 flex flex-col gap-3 hover:bg-elevated/70 transition-colors"
          >
            <span class="size-9 rounded-full bg-primary/10 ring-1 ring-inset ring-primary/25 text-primary flex items-center justify-center">
              <UIcon name="i-material-symbols:monitoring-rounded" class="size-5" />
            </span>
            <span class="text-xs font-medium uppercase tracking-wider text-muted">Jobs</span>
            <div class="flex items-center gap-2.5">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.active_count }}
              </span>
              <UBadge v-if="data.failed_count > 0" color="error" variant="subtle" class="tabular-nums">
                {{ data.failed_count }} failed
              </UBadge>
              <UBadge v-else color="success" variant="subtle">
                active
              </UBadge>
            </div>
          </RouterLink>

          <RouterLink
            to="/library?filter=missing"
            class="p-5 flex flex-col gap-3 hover:bg-elevated/70 transition-colors"
          >
            <span class="size-9 rounded-full bg-primary/10 ring-1 ring-inset ring-primary/25 text-primary flex items-center justify-center">
              <UIcon name="i-material-symbols:warning-outline-rounded" class="size-5" />
            </span>
            <span class="text-xs font-medium uppercase tracking-wider text-muted">Missing</span>
            <div class="flex items-center gap-2.5">
              <span class="text-2xl font-semibold text-highlighted tabular-nums">
                {{ data.missing_count }}
              </span>
              <UBadge :color="data.missing_count > 0 ? 'warning' : 'success'" variant="subtle">
                {{ data.missing_count > 0 ? 'tracks' : 'complete' }}
              </UBadge>
            </div>
          </RouterLink>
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
              <UBadge color="warning" variant="subtle" class="shrink-0">
                Check
              </UBadge>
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
