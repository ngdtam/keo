<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { usePlayerAudio } from '../../composables/usePlayerAudio'
import { formatTime } from '../../player/lrc'
import { playerPost, type PlayerPlaylist, type PlayerTrack } from '../../player/api'

withDefaults(
  defineProps<{
    tone?: 'dark' | 'surface'
  }>(),
  {
    tone: 'surface',
  },
)

const emit = defineEmits<{
  'playlist-saved': []
}>()

interface IndexedQueueItem {
  item: PlayerTrack
  idx: number
}

const audio = usePlayerAudio()
const toast = useToast()

const scrollRef = ref<HTMLElement | null>(null)
const dragFromIdx = ref<number | null>(null)
const dragOverIdx = ref<number | null>(null)
const saveModalOpen = ref(false)
const savePlaylistName = ref('')
const savingPlaylist = ref(false)

const playedItems = computed<IndexedQueueItem[]>(() => {
  const cur = audio.currentIndex.value
  if (cur <= 0) return []
  return audio.queue.value.slice(0, cur).map((item, idx) => ({ item, idx }))
})

const nowPlayingItem = computed<IndexedQueueItem | null>(() => {
  const cur = audio.currentIndex.value
  if (cur < 0 || cur >= audio.queue.value.length) return null
  return { item: audio.queue.value[cur], idx: cur }
})

const upNextItems = computed<IndexedQueueItem[]>(() => {
  const cur = audio.currentIndex.value
  const start = cur >= 0 ? cur + 1 : 0
  return audio.queue.value.slice(start).map((item, offset) => ({ item, idx: start + offset }))
})

function jumpToCurrent() {
  const container = scrollRef.value
  if (!container) return
  const target = container.querySelector('[data-section="now-playing"]')
  if (!(target instanceof HTMLElement)) return
  const reduced =
    typeof window !== 'undefined' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  target.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'center' })
}

function handleShuffleUpNext() {
  if (upNextItems.value.length < 2) return
  audio.shuffleUpNext()
  toast.add({ title: 'Shuffled upcoming tracks', color: 'success' })
}

function openSaveQueueModal() {
  if (!audio.queue.value.length) return
  savePlaylistName.value = 'Current queue'
  saveModalOpen.value = true
}

watch(saveModalOpen, (open) => {
  if (open) {
    void nextTick(() => {
      const el = document.getElementById('save-queue-playlist-name')
      if (el instanceof HTMLInputElement) {
        el.focus()
        el.select()
      }
    })
  }
})

async function submitSaveQueueAsPlaylist() {
  const name = savePlaylistName.value.trim()
  if (!name || !audio.queue.value.length || savingPlaylist.value) return
  savingPlaylist.value = true
  try {
    const res = await playerPost<{ playlist: PlayerPlaylist }>('/api/player/playlists', { name })
    const uuids = audio.queue.value.map((t) => t.track_uuid)
    await playerPost(`/api/player/playlists/${res.playlist.id}/items`, { track_uuids: uuids })
    saveModalOpen.value = false
    savePlaylistName.value = ''
    emit('playlist-saved')
    toast.add({
      title: `Saved ${uuids.length} ${uuids.length === 1 ? 'track' : 'tracks'} to "${res.playlist.name}"`,
      color: 'success',
    })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Could not save queue as playlist',
      color: 'error',
    })
  } finally {
    savingPlaylist.value = false
  }
}

function onDragStart(idx: number, e: DragEvent) {
  dragFromIdx.value = idx
  if (e.dataTransfer) {
    e.dataTransfer.effectAllowed = 'move'
    e.dataTransfer.setData('text/plain', String(idx))
  }
}

function onDragOver(idx: number) {
  if (dragFromIdx.value === null || dragFromIdx.value === idx) return
  dragOverIdx.value = idx
}

function onDragLeave(idx: number) {
  if (dragOverIdx.value === idx) dragOverIdx.value = null
}

function onDrop(idx: number, e: DragEvent) {
  const raw = e.dataTransfer?.getData('text/plain')
  const parsed = raw !== undefined && raw !== '' ? Number(raw) : dragFromIdx.value
  const from = parsed !== null && Number.isInteger(parsed) ? parsed : null
  dragFromIdx.value = null
  dragOverIdx.value = null
  if (from === null || from === idx) return
  const cur = audio.currentIndex.value
  const minUpNext = cur >= 0 ? cur + 1 : 0
  if (from < minUpNext || idx < minUpNext) return
  audio.moveQueueItem(from, idx)
}

function onDragEnd() {
  dragFromIdx.value = null
  dragOverIdx.value = null
}
</script>

<template>
  <div class="flex flex-1 min-h-0 flex-col overflow-hidden" data-testid="player-queue-list">
    <div class="flex flex-wrap items-center justify-between gap-2 px-2 py-2 shrink-0" data-testid="queue-toolbar">
      <span
        class="text-xs uppercase tracking-wider tabular-nums"
        :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'"
        data-testid="queue-up-next-count"
      >
        Up next · {{ upNextItems.length }} {{ upNextItems.length === 1 ? 'track' : 'tracks' }}
      </span>
      <div v-if="audio.queue.value.length > 0" class="flex items-center gap-0.5">
        <UButton
          size="xs"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:my-location-rounded"
          aria-label="Jump to current"
          title="Jump to current track"
          data-testid="queue-jump-current"
          :disabled="!nowPlayingItem"
          class="min-h-8 min-w-8 justify-center"
          :class="tone === 'dark' ? 'text-stone-300 hover:bg-white/10' : ''"
          @click="jumpToCurrent"
        />
        <UButton
          size="xs"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:shuffle-rounded"
          aria-label="Shuffle up next"
          title="Shuffle up next"
          data-testid="queue-shuffle-up-next"
          :disabled="upNextItems.length < 2"
          class="min-h-8 min-w-8 justify-center"
          :class="tone === 'dark' ? 'text-stone-300 hover:bg-white/10' : ''"
          @click="handleShuffleUpNext"
        />
        <UButton
          size="xs"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:playlist-add-rounded"
          aria-label="Save queue as playlist"
          title="Save queue as playlist"
          data-testid="queue-save-playlist"
          class="min-h-8 min-w-8 justify-center"
          :class="tone === 'dark' ? 'text-stone-300 hover:bg-white/10' : ''"
          @click="openSaveQueueModal"
        />
        <UButton
          size="xs"
          color="neutral"
          variant="ghost"
          :class="tone === 'dark' ? 'text-stone-300 hover:bg-white/10' : ''"
          @click="audio.clearQueue()"
        >
          Clear
        </UButton>
      </div>
    </div>

    <div
      v-if="audio.queue.value.length === 0"
      class="flex-1 flex flex-col items-center justify-center p-6 text-center gap-2"
      :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'"
    >
      <UIcon name="i-material-symbols:queue-music-rounded" class="size-8 opacity-50" aria-hidden="true" />
      <p class="text-sm">Your queue is empty.</p>
    </div>

    <div ref="scrollRef" v-else class="flex-1 overflow-y-auto space-y-4 pb-2" data-testid="queue-scroll-container">
      <!-- Played -->
      <section v-if="playedItems.length > 0" class="space-y-1">
        <p
          class="px-2 text-xs font-medium uppercase tracking-wider tabular-nums"
          :class="tone === 'dark' ? 'text-stone-500' : 'text-muted'"
          data-testid="queue-played-header"
        >
          Played · {{ playedItems.length }}
        </p>
        <div class="divide-y" :class="tone === 'dark' ? 'divide-white/10' : 'divide-default'">
          <div
            v-for="{ item, idx } in playedItems"
            :key="`${item.track_uuid}-${idx}`"
            class="flex items-center gap-3 px-2 py-2.5 rounded-lg opacity-60 hover:opacity-100 transition-opacity"
            :class="tone === 'dark' ? 'hover:bg-white/5' : 'hover:bg-elevated/60'"
            data-testid="queue-item"
            data-section="played"
            data-active="false"
          >
            <button
              type="button"
              class="flex-1 min-w-0 text-start cursor-pointer"
              @click="audio.playTrack(item, audio.queue.value, idx)"
            >
              <p
                class="truncate"
                :class="tone === 'dark' ? 'text-sm font-medium text-stone-200' : 'font-track text-highlighted'"
              >
                {{ item.title }}
              </p>
              <p class="truncate" :class="tone === 'dark' ? 'text-xs text-stone-400' : 'text-sm text-muted'">
                {{ item.artist }}
              </p>
            </button>
            <span class="text-xs tabular-nums shrink-0" :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'">
              {{ formatTime(item.duration) }}
            </span>
            <div class="flex items-center gap-0.5 shrink-0">
              <UButton
                size="xs"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:arrow-upward-rounded"
                :disabled="idx === 0"
                class="min-h-9 min-w-9 justify-center"
                :class="tone === 'dark' ? 'text-stone-300' : ''"
                aria-label="Move up"
                @click="audio.moveQueueItem(idx, idx - 1)"
              />
              <UButton
                size="xs"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:arrow-downward-rounded"
                :disabled="idx === audio.queue.value.length - 1"
                class="min-h-9 min-w-9 justify-center"
                :class="tone === 'dark' ? 'text-stone-300' : ''"
                aria-label="Move down"
                @click="audio.moveQueueItem(idx, idx + 1)"
              />
              <UButton
                size="xs"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:close-rounded"
                class="min-h-9 min-w-9 justify-center"
                :class="tone === 'dark' ? 'text-stone-400 hover:text-red-300' : 'text-muted hover:text-error'"
                aria-label="Remove from queue"
                @click="audio.removeFromQueue(idx)"
              />
            </div>
          </div>
        </div>
      </section>

      <!-- Now playing -->
      <section v-if="nowPlayingItem" class="space-y-1">
        <p
          class="px-2 text-xs font-medium uppercase tracking-wider"
          :class="tone === 'dark' ? 'text-orange-300/90' : 'text-primary'"
          data-testid="queue-now-playing-header"
        >
          Now playing
        </p>
        <div
          class="flex items-center gap-3 px-2 py-2.5 rounded-lg transition-colors"
          :class="tone === 'dark' ? 'bg-orange-500/15' : 'bg-primary/10'"
          data-testid="queue-item"
          data-section="now-playing"
          data-active="true"
        >
          <button
            type="button"
            class="flex-1 min-w-0 text-start cursor-pointer"
            @click="audio.playTrack(nowPlayingItem.item, audio.queue.value, nowPlayingItem.idx)"
          >
            <p
              class="truncate"
              :class="tone === 'dark' ? 'text-sm font-medium text-orange-300' : 'font-track text-primary'"
            >
              {{ nowPlayingItem.item.title }}
            </p>
            <p class="truncate" :class="tone === 'dark' ? 'text-xs text-stone-400' : 'text-sm text-muted'">
              {{ nowPlayingItem.item.artist }}
            </p>
          </button>
          <span class="text-xs tabular-nums shrink-0" :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'">
            {{ formatTime(nowPlayingItem.item.duration) }}
          </span>
          <div class="flex items-center gap-0.5 shrink-0">
            <UButton
              size="xs"
              color="neutral"
              variant="ghost"
              icon="i-material-symbols:arrow-upward-rounded"
              :disabled="nowPlayingItem.idx === 0"
              class="min-h-9 min-w-9 justify-center"
              :class="tone === 'dark' ? 'text-stone-300' : ''"
              aria-label="Move up"
              @click="audio.moveQueueItem(nowPlayingItem.idx, nowPlayingItem.idx - 1)"
            />
            <UButton
              size="xs"
              color="neutral"
              variant="ghost"
              icon="i-material-symbols:arrow-downward-rounded"
              :disabled="nowPlayingItem.idx === audio.queue.value.length - 1"
              class="min-h-9 min-w-9 justify-center"
              :class="tone === 'dark' ? 'text-stone-300' : ''"
              aria-label="Move down"
              @click="audio.moveQueueItem(nowPlayingItem.idx, nowPlayingItem.idx + 1)"
            />
            <UButton
              size="xs"
              color="neutral"
              variant="ghost"
              icon="i-material-symbols:close-rounded"
              class="min-h-9 min-w-9 justify-center"
              :class="tone === 'dark' ? 'text-stone-400 hover:text-red-300' : 'text-muted hover:text-error'"
              aria-label="Remove from queue"
              @click="audio.removeFromQueue(nowPlayingItem.idx)"
            />
          </div>
        </div>
      </section>

      <!-- Up next -->
      <section class="space-y-1" data-testid="queue-up-next-section">
        <p
          class="px-2 text-xs font-medium uppercase tracking-wider tabular-nums"
          :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'"
        >
          Up next · {{ upNextItems.length }}
        </p>
        <div
          v-if="upNextItems.length > 0"
          class="divide-y"
          :class="tone === 'dark' ? 'divide-white/10' : 'divide-default'"
        >
          <div
            v-for="{ item, idx } in upNextItems"
            :key="`${item.track_uuid}-${idx}`"
            draggable="true"
            :data-queue-idx="idx"
            class="flex items-center gap-2 px-2 py-2.5 rounded-lg transition-colors"
            :class="[
              tone === 'dark' ? 'hover:bg-white/5' : 'hover:bg-elevated/60',
              dragOverIdx === idx
                ? tone === 'dark'
                  ? 'ring-1 ring-orange-400/60 bg-orange-500/15'
                  : 'ring-1 ring-primary bg-primary/10'
                : '',
              dragFromIdx === idx ? 'opacity-50' : '',
            ]"
            data-testid="queue-item"
            data-section="up-next"
            data-active="false"
            @dragstart="onDragStart(idx, $event)"
            @dragover.prevent="onDragOver(idx)"
            @dragleave="onDragLeave(idx)"
            @drop.prevent="onDrop(idx, $event)"
            @dragend="onDragEnd"
          >
            <UIcon
              name="i-material-symbols:drag-indicator"
              class="size-4 shrink-0 cursor-grab opacity-40 hover:opacity-80"
              :class="tone === 'dark' ? 'text-stone-300' : 'text-muted'"
              aria-hidden="true"
            />
            <button
              type="button"
              class="flex-1 min-w-0 text-start cursor-pointer"
              @click="audio.playTrack(item, audio.queue.value, idx)"
            >
              <p
                class="truncate"
                :class="tone === 'dark' ? 'text-sm font-medium text-stone-100' : 'font-track text-highlighted'"
              >
                {{ item.title }}
              </p>
              <p class="truncate" :class="tone === 'dark' ? 'text-xs text-stone-400' : 'text-sm text-muted'">
                {{ item.artist }}
              </p>
            </button>
            <span class="text-xs tabular-nums shrink-0" :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'">
              {{ formatTime(item.duration) }}
            </span>
            <div class="flex items-center gap-0.5 shrink-0">
              <UButton
                size="xs"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:arrow-upward-rounded"
                :disabled="idx === 0"
                class="min-h-9 min-w-9 justify-center"
                :class="tone === 'dark' ? 'text-stone-300' : ''"
                aria-label="Move up"
                @click="audio.moveQueueItem(idx, idx - 1)"
              />
              <UButton
                size="xs"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:arrow-downward-rounded"
                :disabled="idx === audio.queue.value.length - 1"
                class="min-h-9 min-w-9 justify-center"
                :class="tone === 'dark' ? 'text-stone-300' : ''"
                aria-label="Move down"
                @click="audio.moveQueueItem(idx, idx + 1)"
              />
              <UButton
                size="xs"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:close-rounded"
                class="min-h-9 min-w-9 justify-center"
                :class="tone === 'dark' ? 'text-stone-400 hover:text-red-300' : 'text-muted hover:text-error'"
                aria-label="Remove from queue"
                @click="audio.removeFromQueue(idx)"
              />
            </div>
          </div>
        </div>
        <p v-else class="px-2 py-3 text-xs" :class="tone === 'dark' ? 'text-stone-500' : 'text-muted'">
          No upcoming tracks.
        </p>
      </section>
    </div>

    <UModal
      v-model:open="saveModalOpen"
      title="Save queue as playlist"
      :ui="{ overlay: 'z-[60]', content: 'z-[60]' }"
    >
      <template #body>
        <form class="space-y-4" @submit.prevent="submitSaveQueueAsPlaylist">
          <UFormField label="Playlist name" name="save-queue-playlist-name">
            <UInput
              id="save-queue-playlist-name"
              v-model="savePlaylistName"
              name="save-queue-playlist-name"
              placeholder="Current queue"
              autofocus
              class="w-full"
            />
          </UFormField>
          <p class="text-xs text-muted tabular-nums">
            Saves {{ audio.queue.value.length }} {{ audio.queue.value.length === 1 ? 'track' : 'tracks' }} in current queue order.
          </p>
          <div class="flex justify-end gap-2">
            <UButton color="neutral" variant="ghost" @click="saveModalOpen = false">Cancel</UButton>
            <UButton
              type="submit"
              color="primary"
              variant="solid"
              :loading="savingPlaylist"
              :disabled="!savePlaylistName.trim()"
            >
              Save
            </UButton>
          </div>
        </form>
      </template>
    </UModal>
  </div>
</template>
