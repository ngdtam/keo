<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import KeoLogo from './KeoLogo.vue'

const STORAGE_KEY = 'keo-launch-seen'

function shouldPlaySplash(): boolean {
  if (typeof window === 'undefined') return false
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return false
  try {
    if (sessionStorage.getItem(STORAGE_KEY) === '1') return false
    sessionStorage.setItem(STORAGE_KEY, '1')
    return true
  } catch {
    return false
  }
}

const visible = ref(shouldPlaySplash())
const leaving = ref(false)
let leaveTimer: number | undefined
let hideTimer: number | undefined

onMounted(() => {
  if (!visible.value) return
  leaveTimer = window.setTimeout(() => {
    leaving.value = true
  }, 1280)
  hideTimer = window.setTimeout(() => {
    visible.value = false
  }, 1820)
})

onBeforeUnmount(() => {
  if (leaveTimer !== undefined) window.clearTimeout(leaveTimer)
  if (hideTimer !== undefined) window.clearTimeout(hideTimer)
})
</script>

<template>
  <div
    v-if="visible"
    aria-hidden="true"
    data-testid="launch-splash"
    class="keo-splash fixed inset-0 z-50 flex items-center justify-center bg-(--ui-bg) text-(--ui-text-highlighted) pointer-events-none select-none"
    :class="leaving ? 'keo-splash-leave' : 'opacity-100 scale-100'"
  >
    <div
      class="absolute inset-0 pointer-events-none"
      style="background: radial-gradient(circle at 50% 50%, color-mix(in srgb, var(--ui-primary) 8%, transparent) 0%, transparent 55%)"
    />
    <KeoLogo variant="lockup" :size="56" intro class="relative text-highlighted" />
  </div>
</template>
