<script setup lang="ts">
import { computed } from 'vue'
import { usePlayerAudio } from '../../composables/usePlayerAudio'
import { formatTime } from '../../player/lrc'
import type { PlayerTrack } from '../../player/api'

withDefaults(
  defineProps<{
    tone?: 'dark' | 'surface'
  }>(),
  {
    tone: 'surface',
  },
)

interface IndexedQueueItem {
  item: PlayerTrack
  idx: number
}

const audio = usePlayerAudio()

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
</script>

<template>
  <div class="flex flex-1 min-h-0 flex-col overflow-hidden" data-testid="player-queue-list">
    <div class="flex items-center justify-between px-2 py-2 shrink-0">
      <span
        class="text-xs uppercase tracking-wider tabular-nums"
        :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'"
        data-testid="queue-up-next-count"
      >
        Up next · {{ upNextItems.length }} {{ upNextItems.length === 1 ? 'track' : 'tracks' }}
      </span>
      <UButton
        v-if="audio.queue.value.length > 0"
        size="xs"
        color="neutral"
        variant="ghost"
        :class="tone === 'dark' ? 'text-stone-300 hover:bg-white/10' : ''"
        @click="audio.clearQueue()"
      >
        Clear
      </UButton>
    </div>

    <div
      v-if="audio.queue.value.length === 0"
      class="flex-1 flex flex-col items-center justify-center p-6 text-center gap-2"
      :class="tone === 'dark' ? 'text-stone-400' : 'text-muted'"
    >
      <UIcon name="i-material-symbols:queue-music-rounded" class="size-8 opacity-50" aria-hidden="true" />
      <p class="text-sm">Your queue is empty.</p>
    </div>

    <div v-else class="flex-1 overflow-y-auto space-y-4 pb-2">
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
            class="flex items-center gap-3 px-2 py-2.5 rounded-lg transition-colors"
            :class="tone === 'dark' ? 'hover:bg-white/5' : 'hover:bg-elevated/60'"
            data-testid="queue-item"
            data-section="up-next"
            data-active="false"
          >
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
  </div>
</template>
