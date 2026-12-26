<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { apiDelete, apiGet } from '../api'

interface DuplicateItem {
  kind: 'spotify' | 'video' | 'song'
  ident: string
  href: string
  artist: string
  title: string
  album: string
  quality: string
  size: number | null
  size_human: string
  rel_path: string
  cover: string
  recommended: boolean
}

interface DuplicateGroup {
  key: string
  artist: string
  title: string
  count: number
  items: DuplicateItem[]
}

interface DuplicatesResponse {
  groups: DuplicateGroup[]
  group_count: number
  extra_count: number
}

const toast = useToast()

const groups = ref<DuplicateGroup[]>([])
const loading = ref(false)
const error = ref('')
const busyKey = ref('')
const pendingAction = ref<{ type: 'trash'; groupKey: string; item: DuplicateItem } | null>(null)
const confirmOpen = computed({
  get: () => pendingAction.value !== null,
  set: (open: boolean) => {
    if (!open) pendingAction.value = null
  },
})

const extraCount = computed(() =>
  groups.value.reduce((acc, g) => acc + Math.max(0, g.items.length - 1), 0),
)

async function loadDuplicates() {
  loading.value = true
  error.value = ''
  try {
    const res = await apiGet<DuplicatesResponse>('/api/library/duplicates')
    groups.value = res.groups
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to scan duplicates'
  } finally {
    loading.value = false
  }
}

async function confirmMoveToTrash() {
  const action = pendingAction.value
  if (!action) return
  const { groupKey, item } = action
  const key = `${item.kind}:${item.ident}`
  busyKey.value = key
  try {
    await apiDelete(`/api/library/${encodeURIComponent(item.kind)}/${encodeURIComponent(item.ident)}?scope=file`)
    toast.add({
      title: `Moved ${item.title} to Trash`,
      description: 'You can restore it anytime from Trash.',
      color: 'success',
    })
    groups.value = groups.value
      .map((g) => {
        if (g.key !== groupKey) return g
        const remaining = g.items.filter((i) => !(i.kind === item.kind && i.ident === item.ident))
        return { ...g, count: remaining.length, items: remaining }
      })
      .filter((g) => g.items.length >= 2)
    pendingAction.value = null
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to move file to Trash',
      color: 'error',
    })
  } finally {
    busyKey.value = ''
  }
}

onMounted(loadDuplicates)
</script>

<template>
  <UDashboardPanel id="duplicates">
    <template #header>
      <UDashboardNavbar title="Duplicates">
        <template #right>
          <div class="flex items-center gap-2">
            <UButton
              to="/library"
              variant="outline"
              color="neutral"
              size="md"
              icon="i-material-symbols:arrow-back-rounded"
            >
              Back to Library
            </UButton>
            <UButton
              variant="outline"
              color="neutral"
              size="md"
              icon="i-material-symbols:refresh-rounded"
              :loading="loading"
              @click="loadDuplicates"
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

        <p v-if="!loading && groups.length > 0" class="text-sm text-muted tabular-nums">
          {{ groups.length }} duplicate group{{ groups.length === 1 ? '' : 's' }} ·
          {{ extraCount }} extra file{{ extraCount === 1 ? '' : 's' }} on disk
        </p>

        <div v-if="loading" class="flex flex-col gap-3">
          <USkeleton v-for="n in 3" :key="n" class="h-32 w-full rounded-[4px]" />
        </div>

        <UEmpty
          v-else-if="groups.length === 0"
          icon="i-material-symbols:check-circle-outline-rounded"
          title="No duplicate tracks found"
          description="Your on-disk library has no duplicate copies across formats or folders."
        />

        <div v-else class="flex flex-col gap-4">
          <UCard v-for="group in groups" :key="group.key">
            <template #header>
              <div class="flex items-center justify-between gap-3">
                <div class="min-w-0">
                  <p class="truncate font-track text-highlighted">{{ group.title }}</p>
                  <p class="truncate text-sm text-muted">{{ group.artist }}</p>
                </div>
                <UBadge color="neutral" variant="soft">
                  {{ group.items.length }} copies
                </UBadge>
              </div>
            </template>

            <div class="divide-y divide-default">
              <div
                v-for="item in group.items"
                :key="`${item.kind}:${item.ident}`"
                class="flex flex-wrap items-center justify-between gap-3 py-2.5 first:pt-0 last:pb-0"
              >
                <div class="min-w-0 flex-1">
                  <div class="flex flex-wrap items-center gap-2">
                    <UBadge v-if="item.recommended" color="success" variant="soft">
                      Best quality
                    </UBadge>
                    <span class="text-sm font-medium text-highlighted">
                      {{ [item.quality, item.size_human].filter(Boolean).join(' · ') || 'Audio file' }}
                    </span>
                    <span v-if="item.album" class="text-xs text-muted">
                      · {{ item.album }}
                    </span>
                  </div>
                  <p class="mt-0.5 truncate text-xs text-muted">
                    {{ item.rel_path }}
                  </p>
                </div>

                <div class="flex items-center gap-2">
                  <UButton :to="item.href" size="sm" color="neutral" variant="outline">
                    Open
                  </UButton>
                  <UButton
                    size="sm"
                    color="error"
                    variant="outline"
                    icon="i-material-symbols:delete-outline-rounded"
                    :loading="busyKey === `${item.kind}:${item.ident}`"
                    :disabled="busyKey !== ''"
                    @click="pendingAction = { type: 'trash', groupKey: group.key, item }"
                  >
                    Move to trash
                  </UButton>
                </div>
              </div>
            </div>
          </UCard>
        </div>

        <UModal
          v-model:open="confirmOpen"
          title="Move duplicate file to Trash?"
          :description="
            pendingAction
              ? `Move ${pendingAction.item.title} by ${pendingAction.item.artist} (${pendingAction.item.rel_path}) to Trash. You can restore it from Trash later.`
              : ''
          "
        >
          <template #footer="{ close }">
            <div class="flex justify-end gap-2 w-full">
              <UButton color="neutral" variant="ghost" :disabled="busyKey !== ''" @click="close">
                Cancel
              </UButton>
              <UButton color="error" :loading="busyKey !== ''" @click="confirmMoveToTrash">
                Move to trash
              </UButton>
            </div>
          </template>
        </UModal>
      </div>
    </template>
  </UDashboardPanel>
</template>
