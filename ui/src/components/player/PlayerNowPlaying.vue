<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { usePlayerAudio } from '../../composables/usePlayerAudio'
import { formatTime } from '../../player/lrc'
import type { PlayerTrack } from '../../player/api'
import PlayerLyrics from './PlayerLyrics.vue'

withDefaults(
  defineProps<{
    fullscreen?: boolean
  }>(),
  {
    fullscreen: false,
  },
)

const emit = defineEmits<{
  close: []
  'toggle-fullscreen': []
  'toggle-star': [track: PlayerTrack]
  'add-to-playlist': [track: PlayerTrack]
}>()

const LYRICS_OFFSET_KEY = 'keo_player_lyrics_offsets_v1'
const MAX_OFFSET_ENTRIES = 200

const audio = usePlayerAudio()
const desktopPanel = ref<'lyrics' | 'queue'>('lyrics')
const mobileTab = ref<'cover' | 'lyrics' | 'queue'>('cover')
const coverFailed = ref(false)
const lyricsRef = ref<InstanceType<typeof PlayerLyrics> | null>(null)
const lyricsOffsetMs = ref(0)

function readOffsetsMap(): Record<string, number> {
  if (typeof window === 'undefined') return {}
  try {
    const raw = localStorage.getItem(LYRICS_OFFSET_KEY)
    if (!raw) return {}
    const parsed = JSON.parse(raw)
    return parsed && typeof parsed === 'object' ? (parsed as Record<string, number>) : {}
  } catch {
    return {}
  }
}

function loadTrackOffset(uuid: string | undefined) {
  if (!uuid) {
    lyricsOffsetMs.value = 0
    return
  }
  const map = readOffsetsMap()
  const val = map[uuid]
  lyricsOffsetMs.value = typeof val === 'number' && Number.isFinite(val) ? val : 0
}

function setLyricsOffset(ms: number) {
  const clamped = Math.max(-10000, Math.min(10000, Math.round(ms)))
  lyricsOffsetMs.value = clamped
  const uuid = audio.currentTrack.value?.track_uuid
  if (!uuid || typeof window === 'undefined') return
  try {
    const map = readOffsetsMap()
    if (clamped === 0) {
      delete map[uuid]
    } else {
      map[uuid] = clamped
      const keys = Object.keys(map)
      if (keys.length > MAX_OFFSET_ENTRIES) {
        delete map[keys[0]]
      }
    }
    localStorage.setItem(LYRICS_OFFSET_KEY, JSON.stringify(map))
  } catch {
    // ignore storage errors
  }
}

const adjustedLyricsTime = computed(() =>
  Math.max(0, audio.currentTime.value + lyricsOffsetMs.value / 1000),
)

const offsetLabel = computed(() => {
  if (lyricsOffsetMs.value === 0) return 'Sync'
  return `${lyricsOffsetMs.value > 0 ? '+' : ''}${lyricsOffsetMs.value}ms`
})

watch(
  () => audio.currentTrack.value?.track_uuid,
  (uuid) => {
    coverFailed.value = false
    loadTrackOffset(uuid)
  },
  { immediate: true },
)

watch([desktopPanel, mobileTab], async ([desk, mob]) => {
  if (desk === 'lyrics' || mob === 'lyrics') {
    await nextTick()
    if (typeof requestAnimationFrame === 'function') {
      requestAnimationFrame(() => lyricsRef.value?.syncToActive('auto'))
    } else {
      lyricsRef.value?.syncToActive('auto')
    }
  }
})

const effectiveDuration = computed(() => {
  const d = audio.duration.value || audio.currentTrack.value?.duration || 0
  return d > 0 ? d : 1
})

const scrubberValue = computed({
  get: () => Math.min(audio.currentTime.value, effectiveDuration.value),
  set: (val: number) => audio.seek(val),
})

const volumeValue = computed({
  get: () => (audio.muted.value ? 0 : Math.round(audio.volume.value * 100)),
  set: (val: number) => audio.setVolume(val / 100),
})

const coverUrl = computed(() => {
  if (coverFailed.value) return ''
  return audio.currentTrack.value?.cover_url || ''
})
</script>

<template>
  <div
    class="relative flex flex-col overflow-hidden bg-stone-950 text-stone-100"
    :class="fullscreen ? 'fixed inset-0 z-50 h-dvh w-screen' : 'h-full min-h-0 rounded-2xl border border-stone-800/80'"
    data-testid="now-playing-view"
  >
    <!-- Ambient blurred artwork backdrop -->
    <div class="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
      <Transition name="keo-backdrop-fade">
        <img
          v-if="coverUrl"
          :key="coverUrl"
          :src="coverUrl"
          alt=""
          class="absolute inset-0 h-full w-full scale-110 object-cover opacity-50 blur-[48px] saturate-125"
          @error="coverFailed = true"
        />
      </Transition>
    </div>
    <div
      class="pointer-events-none absolute inset-0 bg-gradient-to-b from-stone-950/70 via-stone-950/80 to-stone-950/92"
      aria-hidden="true"
    />

    <!-- Top bar -->
    <header class="relative z-10 flex items-center justify-between gap-3 px-4 sm:px-6 h-14 shrink-0 border-b border-white/10">
      <div class="flex items-center gap-2 min-w-0">
        <UButton
          v-if="fullscreen"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:keyboard-arrow-down-rounded"
          aria-label="Exit fullscreen"
          class="text-stone-200 hover:bg-white/10"
          @click="emit('close')"
        />
        <span class="text-sm font-medium text-stone-200 truncate">
          Now Playing
        </span>
      </div>

      <div class="flex items-center gap-1.5">
        <UPopover
          v-if="audio.currentTrack.value && audio.lyrics.value?.synced"
          :content="{ align: 'end' }"
          :ui="{ content: 'z-[60]' }"
        >
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:tune-rounded"
            class="min-h-9 tabular-nums hover:bg-white/10"
            :class="lyricsOffsetMs !== 0 ? 'text-orange-300' : 'text-stone-200'"
            aria-label="Lyrics sync offset"
            data-testid="lyrics-offset-btn"
          >
            {{ offsetLabel }}
          </UButton>
          <template #content>
            <div class="p-3 w-64 space-y-2.5" data-testid="lyrics-offset-popover">
              <div class="flex items-center justify-between text-xs">
                <span class="font-medium text-highlighted">Lyrics sync offset</span>
                <span class="font-semibold tabular-nums text-primary" data-testid="lyrics-offset-value">
                  {{ lyricsOffsetMs > 0 ? '+' : '' }}{{ lyricsOffsetMs }}ms
                </span>
              </div>
              <div class="flex items-center gap-1">
                <UButton
                  size="xs"
                  color="neutral"
                  variant="outline"
                  class="flex-1 min-h-9 justify-center tabular-nums"
                  @click="setLyricsOffset(lyricsOffsetMs - 250)"
                >
                  -250
                </UButton>
                <UButton
                  size="xs"
                  color="neutral"
                  variant="outline"
                  class="flex-1 min-h-9 justify-center tabular-nums"
                  @click="setLyricsOffset(lyricsOffsetMs - 50)"
                >
                  -50
                </UButton>
                <UButton
                  size="xs"
                  color="neutral"
                  variant="soft"
                  class="min-h-9 justify-center"
                  :disabled="lyricsOffsetMs === 0"
                  @click="setLyricsOffset(0)"
                >
                  Reset
                </UButton>
                <UButton
                  size="xs"
                  color="neutral"
                  variant="outline"
                  class="flex-1 min-h-9 justify-center tabular-nums"
                  @click="setLyricsOffset(lyricsOffsetMs + 50)"
                >
                  +50
                </UButton>
                <UButton
                  size="xs"
                  color="neutral"
                  variant="outline"
                  class="flex-1 min-h-9 justify-center tabular-nums"
                  @click="setLyricsOffset(lyricsOffsetMs + 250)"
                >
                  +250
                </UButton>
              </div>
              <p class="text-[11px] text-muted">Positive = earlier · Negative = later</p>
            </div>
          </template>
        </UPopover>
        <UButton
          v-if="audio.currentTrack.value && mobileTab !== 'cover'"
          color="neutral"
          variant="ghost"
          :icon="audio.currentTrack.value.starred ? 'i-material-symbols:star-rounded' : 'i-material-symbols:star-outline-rounded'"
          :class="audio.currentTrack.value.starred ? 'lg:hidden min-h-9 min-w-9 justify-center text-orange-400 hover:bg-white/10' : 'lg:hidden min-h-9 min-w-9 justify-center text-stone-200 hover:bg-white/10'"
          aria-label="Toggle favorite"
          @click="emit('toggle-star', audio.currentTrack.value)"
        />
        <UButton
          color="neutral"
          variant="ghost"
          :icon="fullscreen ? 'i-material-symbols:fullscreen-exit-rounded' : 'i-material-symbols:fullscreen-rounded'"
          :aria-label="fullscreen ? 'Exit fullscreen' : 'Enter fullscreen'"
          class="text-stone-200 hover:bg-white/10"
          @click="emit('toggle-fullscreen')"
        />
      </div>
    </header>

    <!-- Empty state -->
    <div
      v-if="!audio.currentTrack.value"
      class="relative z-10 flex-1 flex flex-col items-center justify-center p-8 text-center text-stone-400 gap-2"
    >
      <UIcon name="i-material-symbols:music-note-rounded" class="size-10 opacity-50" aria-hidden="true" />
      <p class="text-sm">Select a track to start listening.</p>
    </div>

    <!-- Active track -->
    <template v-else>
      <!-- Mobile tab switcher -->
      <div class="relative z-10 flex lg:hidden items-center justify-center gap-2 px-4 pt-3 shrink-0">
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          class="rounded-full"
          :class="mobileTab === 'cover' ? 'bg-orange-500/20 text-orange-300 hover:bg-orange-500/25' : 'text-stone-300 hover:text-white hover:bg-white/10'"
          @click="mobileTab = 'cover'"
        >
          Cover
        </UButton>
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          class="rounded-full"
          :class="mobileTab === 'lyrics' ? 'bg-orange-500/20 text-orange-300 hover:bg-orange-500/25' : 'text-stone-300 hover:text-white hover:bg-white/10'"
          @click="mobileTab = 'lyrics'"
        >
          Lyrics
        </UButton>
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          class="rounded-full"
          :class="mobileTab === 'queue' ? 'bg-orange-500/20 text-orange-300 hover:bg-orange-500/25' : 'text-stone-300 hover:text-white hover:bg-white/10'"
          @click="mobileTab = 'queue'"
        >
          Queue ({{ audio.queue.value.length }})
        </UButton>
      </div>

      <!-- Main content -->
      <div class="relative z-10 flex-1 min-h-0 grid grid-cols-1 lg:grid-cols-12 lg:grid-rows-[minmax(0,1fr)] gap-4 px-4 sm:px-6 lg:px-8 py-3 lg:py-4 overflow-hidden">
        <!-- Left column: cover + metadata + controls (always visible on desktop, 'cover' tab on mobile) -->
        <div
          class="lg:col-span-5 flex flex-col justify-center min-h-0 overflow-y-auto gap-3 lg:gap-4"
          :class="mobileTab === 'cover' ? 'flex' : 'hidden lg:flex'"
        >
          <div
            class="mx-auto w-full max-w-[min(16rem,30vh)] lg:max-w-[min(19rem,34vh)] aspect-square rounded-2xl overflow-hidden bg-stone-900/90 border border-white/10 shadow-2xl flex items-center justify-center shrink-0"
            data-testid="now-playing-cover"
          >
            <img
              v-if="coverUrl"
              :src="coverUrl"
              :alt="audio.currentTrack.value.title"
              class="h-full w-full object-cover"
              @error="coverFailed = true"
            />
            <UIcon v-else name="i-material-symbols:album-rounded" class="size-20 text-stone-600" aria-hidden="true" />
          </div>

          <div class="flex items-start justify-between gap-3 max-w-sm w-full mx-auto">
            <div class="min-w-0">
              <h2 class="text-xl sm:text-2xl font-semibold text-white truncate">
                {{ audio.currentTrack.value.title }}
              </h2>
              <p class="text-sm text-stone-300 truncate">
                {{ audio.currentTrack.value.artist }}
                <span v-if="audio.currentTrack.value.album"> · {{ audio.currentTrack.value.album }}</span>
              </p>
            </div>
            <div class="flex items-center gap-1 shrink-0">
              <UButton
                size="sm"
                color="neutral"
                variant="ghost"
                :icon="audio.currentTrack.value.starred ? 'i-material-symbols:star-rounded' : 'i-material-symbols:star-outline-rounded'"
                :class="audio.currentTrack.value.starred ? 'min-h-9 min-w-9 justify-center text-orange-400' : 'min-h-9 min-w-9 justify-center text-stone-300 hover:bg-white/10'"
                aria-label="Toggle favorite"
                @click="emit('toggle-star', audio.currentTrack.value)"
              />
              <UButton
                size="sm"
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:playlist-add-rounded"
                class="min-h-9 min-w-9 justify-center text-stone-300 hover:bg-white/10"
                aria-label="Add to playlist"
                @click="emit('add-to-playlist', audio.currentTrack.value)"
              />
            </div>
          </div>

          <!-- Desktop controls embedded in left column -->
          <div class="hidden lg:flex flex-col gap-3 max-w-sm w-full mx-auto" data-testid="now-playing-controls">
            <div class="space-y-2">
              <USlider
                v-model="scrubberValue"
                :min="0"
                :max="effectiveDuration"
                :step="0.5"
                size="xs"
                :ui="{
                  track: 'bg-white/20',
                  range: 'bg-orange-400',
                  thumb: 'size-3 bg-white ring-2 ring-orange-400',
                }"
                color="primary"
                aria-label="Seek track (Now Playing)"
              />
              <div class="flex justify-between text-xs text-stone-400 tabular-nums">
                <span>{{ formatTime(audio.currentTime.value) }}</span>
                <span>{{ formatTime(effectiveDuration) }}</span>
              </div>
            </div>

            <div class="flex items-center justify-between gap-2">
              <UButton
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:shuffle-rounded"
                :class="audio.shuffle.value ? 'text-orange-400' : 'text-stone-400 hover:bg-white/10'"
                aria-label="Toggle shuffle"
                @click="audio.toggleShuffle()"
              />
              <UButton
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:skip-previous-rounded"
                class="text-white hover:bg-white/10"
                aria-label="Previous track"
                @click="audio.prev()"
              />
              <UButton
                color="primary"
                variant="solid"
                size="xl"
                :icon="audio.isPlaying.value ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
                class="rounded-full size-12 justify-center"
                :aria-label="audio.isPlaying.value ? 'Pause' : 'Play'"
                @click="audio.togglePlay()"
              />
              <UButton
                color="neutral"
                variant="ghost"
                icon="i-material-symbols:skip-next-rounded"
                class="text-white hover:bg-white/10"
                aria-label="Next track"
                @click="audio.next()"
              />
              <UButton
                color="neutral"
                variant="ghost"
                :icon="audio.repeat.value === 'one' ? 'i-material-symbols:repeat-one-rounded' : 'i-material-symbols:repeat-rounded'"
                :class="audio.repeat.value !== 'off' ? 'text-orange-400' : 'text-stone-400 hover:bg-white/10'"
                :aria-label="`Repeat: ${audio.repeat.value}`"
                @click="audio.cycleRepeat()"
              />
            </div>

            <div class="flex items-center gap-2 pt-1">
              <UButton
                color="neutral"
                variant="ghost"
                size="sm"
                :icon="audio.muted.value || audio.volume.value === 0 ? 'i-material-symbols:volume-off-rounded' : 'i-material-symbols:volume-up-rounded'"
                class="text-stone-300 hover:bg-white/10"
                aria-label="Toggle mute"
                @click="audio.toggleMute()"
              />
              <USlider
                v-model="volumeValue"
                :min="0"
                :max="100"
                :step="1"
                size="xs"
                :ui="{
                  track: 'bg-white/20',
                  range: 'bg-stone-200',
                  thumb: 'size-3 bg-white ring-2 ring-stone-300',
                }"
                color="neutral"
                aria-label="Volume (Now Playing)"
                class="flex-1"
              />
            </div>
          </div>

          <p
            v-if="audio.audioError.value"
            role="alert"
            class="text-xs text-red-300 text-center max-w-sm w-full mx-auto"
          >
            {{ audio.audioError.value }}
          </p>
        </div>

        <!-- Right column: Lyrics / Queue -->
        <div
          class="lg:col-span-7 flex flex-col min-h-0 h-full overflow-hidden"
          :class="mobileTab !== 'cover' ? 'flex' : 'hidden lg:flex'"
        >
          <div class="hidden lg:flex items-center gap-2 pb-2 shrink-0">
            <UButton
              size="sm"
              color="neutral"
              variant="ghost"
              class="rounded-full"
              :class="desktopPanel === 'lyrics' ? 'bg-orange-500/20 text-orange-300 hover:bg-orange-500/25' : 'text-stone-300 hover:text-white hover:bg-white/10'"
              @click="desktopPanel = 'lyrics'"
            >
              Lyrics
            </UButton>
            <UButton
              size="sm"
              color="neutral"
              variant="ghost"
              class="rounded-full"
              :class="desktopPanel === 'queue' ? 'bg-orange-500/20 text-orange-300 hover:bg-orange-500/25' : 'text-stone-300 hover:text-white hover:bg-white/10'"
              @click="desktopPanel = 'queue'"
            >
              Queue ({{ audio.queue.value.length }})
            </UButton>
          </div>

          <div
            class="flex-1 min-h-0 h-full overflow-hidden"
            :class="[
              mobileTab === 'lyrics' ? 'block' : 'hidden',
              desktopPanel === 'lyrics' ? 'lg:block' : 'lg:hidden',
            ]"
          >
            <PlayerLyrics
              ref="lyricsRef"
              :lyrics="audio.lyrics.value"
              :loading="audio.lyricsLoading.value"
              :current-time="adjustedLyricsTime"
              :duration="effectiveDuration"
              :is-playing="audio.isPlaying.value"
              @seek="audio.seek"
            />
          </div>

          <div
            class="flex-1 min-h-0 h-full flex-col overflow-hidden"
            :class="[
              mobileTab === 'queue' ? 'flex' : 'hidden',
              desktopPanel === 'queue' ? 'lg:flex' : 'lg:hidden',
            ]"
          >
            <div class="flex items-center justify-between px-2 py-2 shrink-0">
              <span class="text-xs uppercase tracking-wider text-stone-400">
                Up next · {{ audio.queue.value.length }} {{ audio.queue.value.length === 1 ? 'track' : 'tracks' }}
              </span>
              <UButton
                v-if="audio.queue.value.length > 0"
                size="xs"
                color="neutral"
                variant="ghost"
                class="text-stone-300 hover:bg-white/10"
                @click="audio.clearQueue()"
              >
                Clear
              </UButton>
            </div>

            <div class="flex-1 overflow-y-auto divide-y divide-white/10">
              <div
                v-for="(item, idx) in audio.queue.value"
                :key="`${item.track_uuid}-${idx}`"
                class="flex items-center gap-3 px-2 py-2.5 hover:bg-white/5 rounded-lg"
                :class="idx === audio.currentIndex.value ? 'bg-orange-500/15' : ''"
              >
                <button
                  type="button"
                  class="flex-1 min-w-0 text-start cursor-pointer"
                  @click="audio.playTrack(item, audio.queue.value, idx)"
                >
                  <p
                    class="text-sm font-medium truncate"
                    :class="idx === audio.currentIndex.value ? 'text-orange-300' : 'text-stone-100'"
                  >
                    {{ item.title }}
                  </p>
                  <p class="text-xs text-stone-400 truncate">{{ item.artist }}</p>
                </button>
                <span class="text-xs text-stone-400 tabular-nums shrink-0">
                  {{ formatTime(item.duration) }}
                </span>
                <div class="flex items-center gap-0.5 shrink-0">
                  <UButton
                    size="xs"
                    color="neutral"
                    variant="ghost"
                    icon="i-material-symbols:arrow-upward-rounded"
                    :disabled="idx === 0"
                    class="min-h-9 min-w-9 justify-center text-stone-300"
                    aria-label="Move up"
                    @click="audio.moveQueueItem(idx, idx - 1)"
                  />
                  <UButton
                    size="xs"
                    color="neutral"
                    variant="ghost"
                    icon="i-material-symbols:arrow-downward-rounded"
                    :disabled="idx === audio.queue.value.length - 1"
                    class="min-h-9 min-w-9 justify-center text-stone-300"
                    aria-label="Move down"
                    @click="audio.moveQueueItem(idx, idx + 1)"
                  />
                  <UButton
                    size="xs"
                    color="neutral"
                    variant="ghost"
                    icon="i-material-symbols:close-rounded"
                    class="min-h-9 min-w-9 justify-center text-stone-400 hover:text-red-300"
                    aria-label="Remove from queue"
                    @click="audio.removeFromQueue(idx)"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Mobile bottom transport controls -->
      <div class="relative z-10 lg:hidden shrink-0 border-t border-white/10 px-4 py-3 space-y-2 bg-stone-950/70 backdrop-blur-md">
        <div class="space-y-2">
          <USlider
            v-model="scrubberValue"
            :min="0"
            :max="effectiveDuration"
            :step="0.5"
            size="xs"
            :ui="{
              track: 'bg-white/20',
              range: 'bg-orange-400',
              thumb: 'size-3 bg-white ring-2 ring-orange-400',
            }"
            color="primary"
            aria-label="Seek track (Mobile player)"
          />
          <div class="flex justify-between text-[11px] text-stone-400 tabular-nums">
            <span>{{ formatTime(audio.currentTime.value) }}</span>
            <span>{{ formatTime(effectiveDuration) }}</span>
          </div>
        </div>
        <div class="flex items-center justify-between gap-2">
          <UButton
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:shuffle-rounded"
            :class="audio.shuffle.value ? 'text-orange-400' : 'text-stone-400'"
            aria-label="Toggle shuffle"
            @click="audio.toggleShuffle()"
          />
          <UButton
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:skip-previous-rounded"
            class="text-white"
            aria-label="Previous track"
            @click="audio.prev()"
          />
          <UButton
            color="primary"
            variant="solid"
            :icon="audio.isPlaying.value ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
            class="rounded-full size-11 justify-center"
            :aria-label="audio.isPlaying.value ? 'Pause' : 'Play'"
            @click="audio.togglePlay()"
          />
          <UButton
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:skip-next-rounded"
            class="text-white"
            aria-label="Next track"
            @click="audio.next()"
          />
          <UButton
            color="neutral"
            variant="ghost"
            :icon="audio.repeat.value === 'one' ? 'i-material-symbols:repeat-one-rounded' : 'i-material-symbols:repeat-rounded'"
            :class="audio.repeat.value !== 'off' ? 'text-orange-400' : 'text-stone-400'"
            :aria-label="`Repeat: ${audio.repeat.value}`"
            @click="audio.cycleRepeat()"
          />
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.keo-backdrop-fade-enter-active,
.keo-backdrop-fade-leave-active {
  transition: opacity 400ms ease;
}

.keo-backdrop-fade-enter-from,
.keo-backdrop-fade-leave-to {
  opacity: 0;
}

@media (prefers-reduced-motion: reduce) {
  .keo-backdrop-fade-enter-active,
  .keo-backdrop-fade-leave-active {
    transition: none !important;
  }
}
</style>
