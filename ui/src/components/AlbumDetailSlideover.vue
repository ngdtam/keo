<script lang="ts">
export interface AlbumSlideoverTrack {
  key: string
  trackNumber?: number
  title: string
  artist: string
  href?: string
  meta?: string
  dotClass?: string
}
</script>

<script setup lang="ts">
import { ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    open: boolean
    title: string
    artist: string
    coverUrl?: string
    subtitle?: string
    progressPct?: number
    complete?: boolean
    loading?: boolean
    error?: string
    emptyText?: string
    tracks: AlbumSlideoverTrack[]
  }>(),
  {
    coverUrl: '',
    subtitle: '',
    loading: false,
    error: '',
    emptyText: 'No tracks found.',
  },
)

const emit = defineEmits<{
  'update:open': [value: boolean]
}>()

const coverBroken = ref(false)

watch(
  () => props.coverUrl,
  () => {
    coverBroken.value = false
  },
)
</script>

<template>
  <USlideover
    :open="open"
    side="right"
    :title="title || 'Album'"
    :description="artist"
    :ui="{ content: 'sm:max-w-xl', header: 'sr-only' }"
    @update:open="emit('update:open', $event)"
  >
    <template #body="{ close }">
      <div class="flex flex-col gap-4">
        <div class="flex items-start justify-between gap-3">
          <div class="flex items-center gap-3.5 min-w-0">
            <div class="size-20 shrink-0 overflow-hidden rounded-[4px] bg-muted ring-1 ring-default">
              <img
                v-if="coverUrl && !coverBroken"
                :src="coverUrl"
                :alt="title"
                class="h-full w-full object-cover"
                @error="coverBroken = true"
              />
              <div v-else class="flex h-full w-full items-center justify-center text-muted">
                <UIcon name="i-material-symbols:album-outline" class="size-8" />
              </div>
            </div>

            <div class="min-w-0 flex-1 space-y-1">
              <h2 class="text-base font-semibold leading-snug break-words">{{ title }}</h2>
              <div class="text-sm text-muted truncate">
                <slot name="artist">
                  <span>{{ artist }}</span>
                </slot>
              </div>
              <p v-if="subtitle" class="text-xs text-muted tabular-nums">
                {{ subtitle }}
              </p>
              <div v-if="progressPct !== undefined" class="pt-1 max-w-48">
                <div class="h-1 w-full overflow-hidden rounded-full bg-muted">
                  <div
                    class="h-full transition-[width] duration-300 ease-out"
                    :class="complete ? 'bg-success' : 'bg-primary'"
                    :style="{ width: `${Math.max(0, Math.min(100, progressPct))}%` }"
                  />
                </div>
              </div>
            </div>
          </div>

          <UButton
            icon="i-material-symbols:close-rounded"
            color="neutral"
            variant="ghost"
            size="md"
            aria-label="Close"
            class="shrink-0"
            @click="close"
          />
        </div>

        <div v-if="$slots['header-action']" class="flex flex-wrap items-center gap-2">
          <slot name="header-action" />
        </div>

        <UAlert v-if="error" color="error" variant="soft" :description="error" />

        <div v-else-if="loading" class="space-y-2 py-2">
          <USkeleton v-for="n in 6" :key="n" class="h-10 w-full rounded-md" />
        </div>

        <UEmpty
          v-else-if="tracks.length === 0"
          icon="i-material-symbols:music-note-rounded"
          :title="emptyText"
          variant="subtle"
        />

        <div v-else class="divide-y divide-default rounded-[4px] border border-default">
          <div
            v-for="(track, index) in tracks"
            :key="track.key"
            class="flex items-center justify-between gap-3 px-3 py-2.5 text-sm hover:bg-elevated/40 transition-colors"
          >
            <div class="flex items-center gap-2.5 min-w-0 flex-1">
              <span class="w-5 shrink-0 text-right text-xs text-muted tabular-nums">
                {{ track.trackNumber || index + 1 }}
              </span>
              <span
                v-if="track.dotClass"
                class="inline-block size-2 shrink-0 rounded-full"
                :class="track.dotClass"
              />
              <div class="min-w-0 flex-1">
                <RouterLink
                  v-if="track.href"
                  :to="track.href"
                  class="block truncate font-track hover:underline"
                  @click="close"
                >
                  {{ track.title }}
                </RouterLink>
                <p v-else class="truncate font-track">{{ track.title }}</p>
                <p v-if="track.artist && track.artist !== artist" class="truncate text-sm text-muted">
                  {{ track.artist }}
                </p>
              </div>
            </div>

            <div class="flex items-center gap-2 shrink-0">
              <span v-if="track.meta" class="hidden sm:inline text-xs text-muted tabular-nums">
                {{ track.meta }}
              </span>
              <slot name="track-actions" :track="track" />
            </div>
          </div>
        </div>
      </div>
    </template>
  </USlideover>
</template>
