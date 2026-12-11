<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  kind: 'spotify' | 'video' | 'song'
  videoId?: string
}>()

const sourceKind = computed<'deezer' | 'youtube' | 'local'>(() => {
  const vid = (props.videoId || '').trim()
  if (vid.startsWith('mb:') || vid.startsWith('dz:')) return 'deezer'
  if (props.kind === 'video' || (vid !== '' && props.kind === 'spotify')) return 'youtube'
  return 'local'
})

const meta = computed<{ label: string; color: 'primary' | 'error' | 'neutral' }>(() => {
  if (sourceKind.value === 'deezer') return { label: 'Deezer', color: 'primary' }
  if (sourceKind.value === 'youtube') return { label: 'YouTube', color: 'error' }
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
      <UIcon v-if="sourceKind === 'deezer'" name="i-material-symbols:album-outline" class="size-3.5 shrink-0" />
      <svg v-else-if="sourceKind === 'youtube'" viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-current" aria-hidden="true">
        <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.78 12 4.78 12 4.78s-5.93 0-7.64.46A2.75 2.75 0 0 0 2.42 7.2 28.6 28.6 0 0 0 1.96 12a28.6 28.6 0 0 0 .46 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.46 7.64.46 7.64.46s5.93 0 7.64-.46a2.75 2.75 0 0 0 1.94-1.95A28.6 28.6 0 0 0 22.04 12a28.6 28.6 0 0 0-.46-4.81ZM9.98 15.02V8.98L15.22 12l-5.24 3.02Z" />
      </svg>
      <UIcon v-else name="i-material-symbols:hard-drive-outline" class="size-3.5 shrink-0" />
    </UBadge>
  </UTooltip>
</template>
