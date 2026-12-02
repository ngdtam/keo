<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  kind: 'spotify' | 'video' | 'song'
}>()

const meta = computed<{ label: string; color: 'success' | 'error' | 'neutral' }>(() => {
  if (props.kind === 'spotify') return { label: 'Spotify', color: 'success' }
  if (props.kind === 'video') return { label: 'YouTube', color: 'error' }
  return { label: 'Local', color: 'neutral' }
})
</script>

<template>
  <UTooltip :text="meta.label">
    <UBadge
      :color="meta.color"
      variant="subtle"
      size="xs"
      :aria-label="meta.label"
      class="px-1.5 py-1"
    >
      <svg v-if="kind === 'spotify'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
        <path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm4.59 14.42a.62.62 0 0 1-.86.2c-2.35-1.44-5.31-1.76-8.8-.96a.62.62 0 1 1-.28-1.22c3.82-.87 7.1-.5 9.74 1.12.3.18.39.56.2.86Zm1.22-2.72a.78.78 0 0 1-1.07.26c-2.69-1.65-6.79-2.13-9.97-1.16a.78.78 0 1 1-.46-1.5c3.63-1.1 8.15-.57 11.24 1.33.37.22.48.7.26 1.07Zm.11-2.83c-3.22-1.91-8.54-2.09-11.62-1.15a.94.94 0 0 1-.54-1.8c3.53-1.07 9.4-.87 13.11 1.34a.94.94 0 0 1-.95 1.61Z" />
      </svg>
      <svg v-else-if="kind === 'video'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
        <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.78 12 4.78 12 4.78s-5.93 0-7.64.46A2.75 2.75 0 0 0 2.42 7.2 28.6 28.6 0 0 0 1.96 12a28.6 28.6 0 0 0 .46 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.46 7.64.46 7.64.46s5.93 0 7.64-.46a2.75 2.75 0 0 0 1.94-1.95A28.6 28.6 0 0 0 22.04 12a28.6 28.6 0 0 0-.46-4.81ZM9.98 15.02V8.98L15.22 12l-5.24 3.02Z" />
      </svg>
      <UIcon v-else name="i-lucide-hard-drive" class="size-3.5 shrink-0" />
    </UBadge>
  </UTooltip>
</template>
