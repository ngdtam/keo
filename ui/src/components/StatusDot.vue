<script setup lang="ts">
import { computed } from 'vue'

export type StatusTone = 'neutral' | 'info' | 'success' | 'warning' | 'error' | 'primary'

const props = withDefaults(
  defineProps<{
    label: string
    tone?: StatusTone
  }>(),
  { tone: 'neutral' },
)

const dotClass = computed(() => {
  switch (props.tone) {
    case 'error':
      return 'bg-error'
    case 'warning':
      return 'bg-warning'
    case 'success':
      return 'bg-success'
    case 'primary':
      return 'bg-primary'
    case 'info':
      return 'bg-info'
    default:
      return 'bg-stone-400 dark:bg-stone-500'
  }
})

const textClass = computed(() => {
  switch (props.tone) {
    case 'error':
      return 'text-error'
    case 'warning':
      return 'text-warning'
    case 'primary':
      return 'text-primary'
    default:
      return 'text-default'
  }
})
</script>

<template>
  <span class="inline-flex items-center gap-1.5 text-[13px] font-medium whitespace-nowrap" :class="textClass">
    <span class="size-1.5 rounded-full shrink-0" :class="dotClass" aria-hidden="true" />
    <span>{{ label }}</span>
  </span>
</template>
