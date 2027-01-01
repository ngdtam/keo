<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { PlayerLyricsResponse } from '../../player/api'
import { findActiveLineIndex, formatTime, parseLrc } from '../../player/lrc'

const props = withDefaults(
  defineProps<{
    lyrics: PlayerLyricsResponse | null
    loading?: boolean
    currentTime: number
    isPlaying?: boolean
    compact?: boolean
  }>(),
  {
    loading: false,
    isPlaying: false,
    compact: false,
  },
)

const emit = defineEmits<{
  seek: [seconds: number]
}>()

const containerRef = ref<HTMLElement | null>(null)
const lineRefs = ref<Array<HTMLElement | null>>([])
const browsing = ref(false)
let browseTimer: ReturnType<typeof setTimeout> | null = null
let passiveTimer: ReturnType<typeof setInterval> | null = null
let ignoreScrollUntil = 0

const parsedLines = computed(() => {
  if (!props.lyrics?.lyrics || !props.lyrics.synced) return []
  return parseLrc(props.lyrics.lyrics)
})

const isSynced = computed(() => Boolean(props.lyrics?.synced && parsedLines.value.length > 0))

const plainLines = computed(() => {
  if (!props.lyrics?.lyrics || isSynced.value) return []
  return props.lyrics.lyrics.split(/\r?\n/).map((l) => l.trim())
})

const activeIndex = computed(() => {
  if (!isSynced.value) return -1
  return findActiveLineIndex(parsedLines.value, props.currentTime)
})

function setLineRef(el: unknown, index: number) {
  lineRefs.value[index] = el instanceof HTMLElement ? el : null
}

function prefersReducedMotion(): boolean {
  return (
    typeof window !== 'undefined' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  )
}

function scrollToActive(behavior: ScrollBehavior = 'smooth') {
  const container = containerRef.value
  if (!container) return
  const idx = activeIndex.value
  if (idx < 0) {
    ignoreScrollUntil = Date.now() + 700
    container.scrollTo({
      top: 0,
      behavior: prefersReducedMotion() ? 'auto' : behavior,
    })
    return
  }
  const targetEl = lineRefs.value[idx]
  if (!targetEl) return
  const containerRect = container.getBoundingClientRect()
  const targetRect = targetEl.getBoundingClientRect()
  const currentOffset = targetRect.top - containerRect.top + container.scrollTop
  const anchor = container.clientHeight * 0.4
  const targetTop = currentOffset - anchor + targetRect.height / 2
  ignoreScrollUntil = Date.now() + 700
  container.scrollTo({
    top: Math.max(0, targetTop),
    behavior: prefersReducedMotion() ? 'auto' : behavior,
  })
}

function handleUserScroll() {
  if (Date.now() < ignoreScrollUntil) return
  browsing.value = true
  if (browseTimer) clearTimeout(browseTimer)
  browseTimer = setTimeout(() => {
    browsing.value = false
    if (isSynced.value) scrollToActive('smooth')
  }, 6000)
}

function resumeSync(behavior: ScrollBehavior = 'smooth') {
  browsing.value = false
  if (browseTimer) {
    clearTimeout(browseTimer)
    browseTimer = null
  }
  scrollToActive(behavior)
}

function syncToActive(behavior: ScrollBehavior = 'auto') {
  resumeSync(behavior)
}

defineExpose({ syncToActive })

function lineStyle(index: number): Record<string, string> {
  if (!isSynced.value) return {}
  const active = activeIndex.value
  if (active < 0) {
    return { opacity: '0.68' }
  }
  const delta = index - active
  const dist = Math.abs(delta)
  if (dist === 0) {
    return {
      opacity: '1',
      transform: 'scale(1)',
      filter: 'blur(0px)',
    }
  }
  const opacityStops = delta < 0 ? [1, 0.52, 0.32, 0.18] : [1, 0.58, 0.38, 0.22]
  const blurStops = [0, 0, 0.35, 0.9]
  const clamped = Math.min(dist, 3)
  return {
    opacity: String(opacityStops[clamped]),
    transform: 'scale(0.97)',
    filter: prefersReducedMotion() ? 'none' : `blur(${blurStops[clamped]}px)`,
  }
}

function handleSeek(time: number) {
  emit('seek', time)
  resumeSync()
}

function stopPassiveScroll() {
  if (passiveTimer) {
    clearInterval(passiveTimer)
    passiveTimer = null
  }
}

function startPassiveScroll() {
  stopPassiveScroll()
  if (isSynced.value || !props.isPlaying || plainLines.value.length === 0) return
  if (prefersReducedMotion()) return
  passiveTimer = setInterval(() => {
    const el = containerRef.value
    if (!el || browsing.value) return
    if (el.scrollTop + el.clientHeight >= el.scrollHeight - 2) return
    ignoreScrollUntil = Date.now() + 200
    el.scrollTop += 0.6
  }, 50)
}

watch(
  () => props.lyrics?.track_uuid,
  async () => {
    lineRefs.value = []
    browsing.value = false
    await nextTick()
    if (isSynced.value && activeIndex.value >= 0) {
      scrollToActive('auto')
    } else if (containerRef.value) {
      ignoreScrollUntil = Date.now() + 200
      containerRef.value.scrollTop = 0
    }
    startPassiveScroll()
  },
)

onMounted(async () => {
  await nextTick()
  if (isSynced.value && activeIndex.value >= 0) {
    scrollToActive('auto')
  }
})

watch(activeIndex, async (idx) => {
  if (!isSynced.value || idx < 0 || browsing.value) return
  await nextTick()
  scrollToActive('smooth')
})

watch(
  () => [isSynced.value, props.isPlaying, plainLines.value.length],
  () => startPassiveScroll(),
  { immediate: true },
)

onBeforeUnmount(() => {
  if (browseTimer) clearTimeout(browseTimer)
  stopPassiveScroll()
})
</script>

<template>
  <div class="relative flex flex-col h-full min-h-0">
    <div v-if="loading" class="flex-1 flex items-center justify-center p-8 text-stone-400">
      <div class="flex items-center gap-2 text-sm">
        <UIcon name="i-material-symbols:progress-activity" class="size-4 animate-spin" aria-hidden="true" />
        <span>Loading lyrics…</span>
      </div>
    </div>

    <div
      v-else-if="!lyrics?.lyrics"
      class="flex-1 flex flex-col items-center justify-center p-8 text-center text-stone-400 gap-2"
    >
      <UIcon name="i-material-symbols:lyrics-outline-rounded" class="size-9 opacity-60" aria-hidden="true" />
      <p class="text-sm">No lyrics available for this track.</p>
    </div>

    <template v-else>
      <div
        ref="containerRef"
        class="keo-lyrics-scroll flex-1 min-h-0 overflow-y-auto overscroll-contain px-4 sm:px-6 space-y-4 select-none"
        :class="isSynced ? (compact ? 'py-[18vh] sm:py-[18vh]' : 'py-[36vh] sm:py-[28vh]') : 'py-6'"
        data-testid="lyrics-container"
        @scroll.passive="handleUserScroll"
        @wheel.passive="handleUserScroll"
        @touchmove.passive="handleUserScroll"
      >
        <template v-if="isSynced">
          <button
            v-for="(line, idx) in parsedLines"
            :key="`${idx}-${line.time}`"
            :ref="(el) => setLineRef(el, idx)"
            type="button"
            class="keo-lyric-line group block w-full text-start rounded-xl px-3.5 py-2.5 cursor-pointer transition-all duration-300 ease-out hover:!opacity-100 hover:!blur-none hover:bg-white/8 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            :class="[
              idx === activeIndex
                ? 'text-white font-bold bg-white/12 ring-1 ring-inset ring-orange-400/50 shadow-sm [text-shadow:0_1px_12px_rgba(0,0,0,0.7)]'
                : 'text-stone-200 font-medium',
              compact ? 'text-lg sm:text-xl leading-snug' : 'text-2xl sm:text-3xl leading-snug',
            ]"
            :style="lineStyle(idx)"
            :data-active="idx === activeIndex ? 'true' : 'false'"
            :data-time="line.time"
            @click="handleSeek(line.time)"
          >
            <span class="block">{{ line.text }}</span>
            <span
              class="mt-0.5 block text-[11px] font-normal tabular-nums text-stone-400 opacity-0 group-hover:opacity-100 transition-opacity"
            >
              {{ formatTime(line.time) }}
            </span>
          </button>
        </template>

        <template v-else>
          <p class="text-xs uppercase tracking-wider text-stone-400 px-2 pb-2">
            Plain lyrics (unsynced)
          </p>
          <p
            v-for="(line, idx) in plainLines"
            :key="idx"
            class="px-2 text-stone-100/90 leading-relaxed"
            :class="[
              compact ? 'text-base' : 'text-lg sm:text-xl',
              line === '' ? 'h-3' : '',
            ]"
          >
            {{ line }}
          </p>
        </template>
      </div>

      <Transition
        enter-active-class="transition duration-150 ease-out"
        enter-from-class="opacity-0 translate-y-1"
        enter-to-class="opacity-100 translate-y-0"
        leave-active-class="transition duration-150 ease-in"
        leave-from-class="opacity-100 translate-y-0"
        leave-to-class="opacity-0 translate-y-1"
      >
        <div
          v-if="isSynced && browsing"
          class="absolute bottom-4 left-1/2 -translate-x-1/2 z-20"
        >
          <UButton
            size="sm"
            color="primary"
            variant="solid"
            icon="i-material-symbols:my-location-rounded"
            class="rounded-full shadow-lg"
            data-testid="lyrics-sync-btn"
            @click="resumeSync('smooth')"
          >
            Sync to active
          </UButton>
        </div>
      </Transition>
    </template>
  </div>
</template>

<style scoped>
.keo-lyrics-scroll {
  mask-image: linear-gradient(to bottom, transparent 0%, #000 10%, #000 88%, transparent 100%);
  -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 10%, #000 88%, transparent 100%);
}

.keo-lyric-line {
  transform-origin: left center;
}

@media (prefers-reduced-motion: reduce) {
  .keo-lyric-line {
    transition: none !important;
    transform: none !important;
    filter: none !important;
  }
}
</style>
