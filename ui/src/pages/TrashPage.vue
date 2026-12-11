<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { TableColumn } from '@nuxt/ui'
import { apiDelete, apiGet, apiPostJson } from '../api'

interface TrashItem {
  name: string
  size: number
  size_label: string
  deleted_at: string
}

interface TrashResponse {
  recycle_days: number
  items: TrashItem[]
}

const toast = useToast()

const recycleDays = ref(0)
const items = ref<TrashItem[]>([])
const error = ref('')
const loading = ref(false)
const busy = ref('')
const pendingAction = ref<{ type: 'empty' } | { type: 'delete'; name: string } | null>(null)

const confirmOpen = computed({
  get: () => pendingAction.value !== null,
  set: (open: boolean) => {
    if (!open) pendingAction.value = null
  },
})

const columns: TableColumn<TrashItem>[] = [
  { accessorKey: 'name', header: 'File' },
  { accessorKey: 'size_label', header: 'Size' },
  { accessorKey: 'deleted_at', header: 'Deleted' },
  { id: 'actions', header: '' },
]

async function loadTrash() {
  loading.value = true
  error.value = ''
  try {
    const res = await apiGet<TrashResponse>('/api/library/trash')
    recycleDays.value = res.recycle_days
    items.value = res.items
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load trash'
  } finally {
    loading.value = false
  }
}

async function restoreItem(name: string) {
  busy.value = `restore:${name}`
  try {
    await apiPostJson('/api/library/trash/restore', { name })
    toast.add({ title: `Restored ${name}`, color: 'success' })
    await loadTrash()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Restore failed',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

async function confirmDestructiveAction() {
  const action = pendingAction.value
  if (!action) return
  if (action.type === 'empty') {
    busy.value = 'empty'
    try {
      await apiDelete('/api/library/trash')
      toast.add({ title: 'Trash emptied', color: 'success' })
      pendingAction.value = null
      await loadTrash()
    } catch (err) {
      toast.add({
        title: err instanceof Error ? err.message : 'Failed to empty trash',
        color: 'error',
      })
    } finally {
      busy.value = ''
    }
    return
  }

  busy.value = `delete:${action.name}`
  try {
    await apiDelete(`/api/library/trash/${encodeURIComponent(action.name)}`)
    toast.add({ title: `Deleted ${action.name}`, color: 'success' })
    pendingAction.value = null
    await loadTrash()
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Delete failed',
      color: 'error',
    })
  } finally {
    busy.value = ''
  }
}

onMounted(loadTrash)
</script>

<template>
  <UDashboardPanel id="trash">
    <template #header>
      <UDashboardNavbar title="Trash">
        <template #right>
          <div class="flex items-center gap-2">
            <UButton to="/library" variant="outline" color="neutral" size="sm" icon="i-material-symbols:arrow-back-rounded">
              Back to Library
            </UButton>
            <UButton
              v-if="items.length > 0"
              color="error"
              variant="outline"
              size="sm"
              icon="i-material-symbols:delete-outline-rounded"
              :disabled="busy === 'empty'"
              @click="pendingAction = { type: 'empty' }"
            >
              Empty trash
            </UButton>
          </div>
        </template>
      </UDashboardNavbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-4">
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />

        <p class="text-sm text-muted">
          <template v-if="recycleDays > 0">
            Deleted files are kept for {{ recycleDays }} days before automatic removal.
          </template>
          <template v-else>
            Automatic trash cleanup is disabled.
          </template>
        </p>

        <UCard>
          <UEmpty
            v-if="!loading && items.length === 0"
            icon="i-material-symbols:delete-outline-rounded"
            title="Trash is empty"
            description="Deleted audio files will appear here when recycle retention is active."
            variant="naked"
          />

          <UTable v-else :data="items" :columns="columns" :loading="loading">
            <template #size_label-cell="{ row }">
              <span class="font-mono text-xs text-muted tabular-nums">{{ row.original.size_label }}</span>
            </template>

            <template #deleted_at-cell="{ row }">
              <span class="font-mono text-xs text-muted tabular-nums">{{ row.original.deleted_at }}</span>
            </template>

            <template #actions-cell="{ row }">
              <div class="flex justify-end gap-2">
                <UButton
                  size="xs"
                  variant="outline"
                  color="neutral"
                  :loading="busy === `restore:${row.original.name}`"
                  @click="restoreItem(row.original.name)"
                >
                  Restore
                </UButton>
                <UButton
                  size="xs"
                  color="error"
                  variant="outline"
                  :disabled="busy === `delete:${row.original.name}`"
                  @click="pendingAction = { type: 'delete', name: row.original.name }"
                >
                  Delete permanently
                </UButton>
              </div>
            </template>
          </UTable>
        </UCard>

        <UModal
          v-model:open="confirmOpen"
          :title="pendingAction?.type === 'empty' ? 'Empty trash?' : 'Delete file permanently?'"
          :description="
            pendingAction?.type === 'empty'
              ? `This permanently deletes all ${items.length} file(s) in Trash. This cannot be undone.`
              : `This permanently deletes ${pendingAction?.type === 'delete' ? pendingAction.name : ''}. This cannot be undone.`
          "
        >
          <template #footer="{ close }">
            <div class="flex justify-end gap-2 w-full">
              <UButton color="neutral" variant="ghost" :disabled="busy !== ''" @click="close">
                Cancel
              </UButton>
              <UButton color="error" :loading="busy !== ''" @click="confirmDestructiveAction">
                {{ pendingAction?.type === 'empty' ? 'Empty trash' : 'Delete permanently' }}
              </UButton>
            </div>
          </template>
        </UModal>
      </div>
    </template>
  </UDashboardPanel>
</template>
