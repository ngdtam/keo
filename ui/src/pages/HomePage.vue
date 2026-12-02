<script setup lang="ts">
import { onMounted, ref } from 'vue'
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
      <div class="flex flex-col gap-4">
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />

        <UAlert
          v-if="data && (data.auth_error || data.gaps.length || data.warnings.length)"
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

        <div v-if="!data && !error" class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <UCard v-for="n in 3" :key="n">
            <template #header>
              <USkeleton class="h-5 w-24" />
            </template>
            <USkeleton class="h-8 w-32" />
            <USkeleton class="mt-2 h-4 w-40" />
          </UCard>
        </div>

        <div v-else-if="data" class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <UCard>
            <template #header>
              <div class="flex items-center justify-between">
                <span class="font-medium">Review</span>
                <UIcon name="i-lucide-inbox" class="size-4 text-muted" />
              </div>
            </template>
            <p class="text-2xl font-semibold tabular-nums">{{ data.review_count }} waiting</p>
            <p class="text-sm text-muted mt-1">Tracks queued for match check</p>
            <template #footer>
              <RouterLink to="/review" class="text-sm text-primary hover:underline">
                Open review
              </RouterLink>
            </template>
          </UCard>

          <UCard>
            <template #header>
              <div class="flex items-center justify-between">
                <span class="font-medium">Library</span>
                <UIcon name="i-lucide-library" class="size-4 text-muted" />
              </div>
            </template>
            <p class="text-2xl font-semibold tabular-nums">{{ data.library_count }} songs</p>
            <p class="text-sm text-muted mt-1 tabular-nums">
              {{ data.library_size }} · {{ data.missing_count }} missing
            </p>
            <template #footer>
              <RouterLink to="/library" class="text-sm text-primary hover:underline">
                Open library
              </RouterLink>
            </template>
          </UCard>

          <UCard>
            <template #header>
              <div class="flex items-center justify-between">
                <span class="font-medium">Jobs</span>
                <UIcon name="i-lucide-activity" class="size-4 text-muted" />
              </div>
            </template>
            <div class="flex flex-wrap gap-2 tabular-nums">
              <UBadge color="warning" variant="subtle">
                {{ data.active_count }} queued or running
              </UBadge>
              <UBadge color="error" variant="subtle">
                {{ data.failed_count }} failed
              </UBadge>
            </div>
            <ul v-if="data.attention.length" class="mt-3 space-y-1 text-sm">
              <li v-for="item in data.attention" :key="item.href">
                <RouterLink :to="item.href" class="hover:underline">
                  {{ item.artist }} — {{ item.title }}
                </RouterLink>
              </li>
            </ul>
            <template #footer>
              <RouterLink to="/activity" class="text-sm text-primary hover:underline">
                Open activity
              </RouterLink>
            </template>
          </UCard>
        </div>
      </div>
    </template>
  </UDashboardPanel>
</template>
