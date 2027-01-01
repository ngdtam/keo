<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { PlayerLyricsResponse } from '../../player/api'
import { findActiveLineIndex, formatTime, parseLrc } from '../../player/lrc'

const props = withDefaults(
  defineProps<{
    lyrics: PlayerLyricsResponse | null
    loading?: boolean
    currentTime: number
    duration?: number
    isPlaying?: boolean
    compact?: boolean
  }>(),
  {
    loading: false,
    duration: 0,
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
let scrollRafId: number | null = null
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

// Scroll 200ms ahead of playback while keeping active highlight exact
const scrollLeadIndex = computed(() => {
  if (!isSynced.value) return -1
  return findActiveLineIndex(parsedLines.value, props.currentTime + 0.2)
})

const isInstrumentalGap = computed(() => {
  if (!isSynced.value) return false
  const idx = activeIndex.value
  if (idx < 0 || idx + 1 >= parsedLines.value.length) return false
  const cur = parsedLines.value[idx]
  const nxt = parsedLines.value[idx + 1]
  if (cur.text === '♪') return false
  return nxt.time - cur.time > 8 && props.currentTime - cur.time > 4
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

function cancelScrollAnim() {
  if (scrollRafId !== null && typeof cancelAnimationFrame === 'function') {
    cancelAnimationFrame(scrollRafId)
  }
  scrollRafId = null
}

function animateScrollTo(container: HTMLElement, rawTarget: number, durationMs = 550) {
  cancelScrollAnim()
  const maxTop = Math.max(0, container.scrollHeight - container.clientHeight)
  const targetTop = Math.max(0, Math.min(rawTarget, maxTop))
  if (durationMs <= 0 || prefersReducedMotion() || typeof requestAnimationFrame !== 'function') {
    ignoreScrollUntil = Date.now() + 250
    container.scrollTop = targetTop
    return
  }
  const startTop = container.scrollTop
  const delta = targetTop - startTop
  if (Math.abs(delta) < 1) {
    ignoreScrollUntil = Date.now() + 180
    return
  }
  const startAt = performance.now()
  const step = (now: number) => {
    const t = Math.min(1, (now - startAt) / durationMs)
    const eased = 1 - Math.pow(1 - t, 3)
    ignoreScrollUntil = Date.now() + (t < 1 ? 200 : 180)
    container.scrollTop = startTop + delta * eased
    if (t < 1) {
      scrollRafId = requestAnimationFrame(step)
    } else {
      scrollRafId = null
    }
  }
  scrollRafId = requestAnimationFrame(step)
}

function scrollToActive(behavior: ScrollBehavior = 'smooth', targetIndex = activeIndex.value) {
  const container = containerRef.value
  if (!container) return
  const durationMs = behavior === 'auto' || prefersReducedMotion() ? 0 : 550
  if (targetIndex < 0) {
    animateScrollTo(container, 0, durationMs)
    return
  }
  const targetEl = lineRefs.value[targetIndex]
  if (!targetEl) return
  const containerRect = container.getBoundingClientRect()
  const targetRect = targetEl.getBoundingClientRect()
  const currentOffset = targetRect.top - containerRect.top + container.scrollTop
  const anchor = container.clientHeight * 0.4
  const targetTop = currentOffset - anchor + targetRect.height / 2
  animateScrollTo(container, targetTop, durationMs)
}

function handleUserScroll() {
  if (Date.now() < ignoreScrollUntil) return
  cancelScrollAnim()
  browsing.value = true
  if (browseTimer) clearTimeout(browseTimer)
  browseTimer = setTimeout(() => {
    browsing.value = false
    if (isSynced.value) scrollToActive('smooth', activeIndex.value)
  }, 6000)
}

function resumeSync(behavior: ScrollBehavior = 'smooth') {
  browsing.value = false
  ignoreScrollUntil = Date.now() + 180
  if (browseTimer) {
    clearTimeout(browseTimer)
    browseTimer = null
  }
  scrollToActive(behavior, activeIndex.value)
}

function syncToActive(behavior: ScrollBehavior = 'auto') {
  resumeSync(behavior)
}

defineExpose({ syncToActive })

function lineStyle(index: number): Record<string, string> {
  if (!isSynced.value) return {}
  const active = activeIndex.value
  if (browsing.value) {
    return {
      opacity: index === active ? '1' : '0.85',
      transform: index === active ? 'scale(1)' : 'scale(0.99)',
      filter: 'none',
    }
  }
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
  const opacityStops = delta < 0 ? [1, 0.48, 0.28, 0.16] : [1, 0.72, 0.48, 0.26]
  const blurStops = [0, 0, 0.5, 1.1]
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

watch(
  () => props.lyrics?.track_uuid,
  async () => {
    cancelScrollAnim()
    lineRefs.value = []
    browsing.value = false
    await nextTick()
    if (isSynced.value && activeIndex.value >= 0) {
      scrollToActive('auto', activeIndex.value)
    } else if (containerRef.value) {
      ignoreScrollUntil = Date.now() + 200
      containerRef.value.scrollTop = 0
    }
  },
)

onMounted(async () => {
  await nextTick()
  if (isSynced.value && activeIndex.value >= 0) {
    scrollToActive('auto', activeIndex.value)
  }
})

watch(scrollLeadIndex, async (idx) => {
  if (!isSynced.value || idx < 0 || browsing.value) return
  await nextTick()
  scrollToActive('smooth', idx)
})

watch(
  () => [props.currentTime, props.duration, props.isPlaying, isSynced.value, plainLines.value.length],
  () => {
    if (isSynced.value || !props.isPlaying || browsing.value || prefersReducedMotion()) return
    if (plainLines.value.length === 0 || props.duration <= 12) return
    const el = containerRef.value
    if (!el) return
    const maxScroll = el.scrollHeight - el.clientHeight
    if (maxScroll <= 0) return
    const progress = Math.max(0, Math.min(1, (props.currentTime - 5) / (props.duration - 10)))
    ignoreScrollUntil = Date.now() + 250
    el.scrollTop = progress * maxScroll
  },
)

onBeforeUnmount(() => {
  if (browseTimer) clearTimeout(browseTimer)
  cancelScrollAnim()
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
        :data-browsing="browsing ? 'true' : 'false'"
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
            class="keo-lyric-line relative isolate group block w-full text-start rounded-xl px-3.5 py-2.5 cursor-pointer transition-all duration-300 ease-out hover:!opacity-100 hover:!blur-none focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            :class="[
              idx === activeIndex
                ? 'keo-lyric-active text-white font-bold'
                : 'text-stone-200 font-medium hover:bg-white/6',
              compact ? 'text-lg sm:text-xl leading-snug' : 'text-2xl sm:text-3xl leading-snug',
            ]"
            :style="lineStyle(idx)"
            :data-active="idx === activeIndex ? 'true' : 'false'"
            :data-time="line.time"
            @click="handleSeek(line.time)"
          >
            <span
              v-if="line.text === '♪' && idx === activeIndex"
              class="inline-flex items-center gap-2 py-1"
              data-testid="lyrics-instrumental-dots"
              role="img"
              aria-label="Instrumental break"
            >
              <span class="keo-break-dot" />
              <span class="keo-break-dot keo-break-dot-2" />
              <span class="keo-break-dot keo-break-dot-3" />
            </span>
            <span v-else class="block">{{ line.text }}</span>
            <span
              v-if="isInstrumentalGap && idx === activeIndex"
              class="mt-2.5 inline-flex items-center gap-1.5"
              data-testid="lyrics-instrumental-gap"
              role="img"
              aria-label="Instrumental break"
            >
              <span class="keo-break-dot" />
              <span class="keo-break-dot keo-break-dot-2" />
              <span class="keo-break-dot keo-break-dot-3" />
            </span>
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

.keo-lyric-active {
  text-shadow:
    0 2px 14px rgb(0 0 0 / 0.85),
    0 0 22px rgb(249 115 22 / 0.42),
    0 0 44px rgb(251 146 60 / 0.22);
}

.keo-lyric-active::before {
  content: '';
  position: absolute;
  inset: -14px -4px;
  z-index: -1;
  pointer-events: none;
  background: radial-gradient(
    ellipse 56% 68% at 38% 50%,
    rgb(249 115 22 / 0.16) 0%,
    rgb(249 115 22 / 0.05) 45%,
    transparent 72%
  );
  filter: blur(10px);
}

.keo-break-dot {
  display: inline-block;
  width: 0.45rem;
  height: 0.45rem;
  border-radius: 9999px;
  background-color: rgb(251 146 60 / 0.85);
  animation: keo-dot-breathe 1.6s ease-in-out infinite;
}

.keo-break-dot-2 {
  animation-delay: 0.25s;
}

.keo-break-dot-3 {
  animation-delay: 0.5s;
}

@keyframes keo-dot-breathe {
  0%,
  100% {
    opacity: 0.35;
    transform: scale(0.85);
  }
  50% {
    opacity: 1;
    transform: scale(1.15);
  }
}

@media (prefers-reduced-motion: reduce) {
  .keo-lyric-line {
    transition: none !important;
    transform: none !important;
    filter: none !important;
  }
  .keo-break-dot {
    animation: none !important;
    opacity: 0.75;
    transform: none !important;
  }
}
</style>
