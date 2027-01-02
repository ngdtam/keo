<script setup lang="ts">
import type { ContextMenuItem, DropdownMenuItem } from '@nuxt/ui'
import type { PlayerTrack } from '../../player/api'

withDefaults(
  defineProps<{
    track: PlayerTrack
    active: boolean
    isPlaying: boolean
    menuItems: DropdownMenuItem[][]
    leadingMode?: 'cover' | 'number' | 'rank'
    leadingNumber?: number | string
    coverUrl?: string
    subtitle?: string
    trailingText?: string
    hideTrailingOnMobile?: boolean
    showStar?: boolean
    starAriaLabel?: string
    showAddToPlaylist?: boolean
    showReorder?: boolean
    canMoveUp?: boolean
    canMoveDown?: boolean
    rowTestId?: string
  }>(),
  {
    leadingMode: 'cover',
    leadingNumber: '',
    coverUrl: '',
    subtitle: '',
    trailingText: '',
    hideTrailingOnMobile: false,
    showStar: true,
    starAriaLabel: 'Toggle favorite',
    showAddToPlaylist: true,
    showReorder: false,
    canMoveUp: false,
    canMoveDown: false,
    rowTestId: undefined,
  },
)

const emit = defineEmits<{
  play: []
  'toggle-star': []
  'add-to-playlist': []
  'move-up': []
  'move-down': []
  remove: []
  'cover-error': [url: string]
}>()
</script>

<template>
  <UContextMenu :items="menuItems as unknown as ContextMenuItem[][]" :ui="{ content: 'z-50' }">
    <div
      class="group flex items-center px-3.5 py-2.5 hover:bg-elevated/60 transition-colors"
      :class="[
        active ? 'bg-primary/10' : '',
        showReorder ? 'gap-2' : 'gap-3',
      ]"
      :data-testid="rowTestId"
      :data-active="rowTestId ? (active ? 'true' : 'false') : undefined"
    >
      <button
        type="button"
        class="flex items-center gap-3 flex-1 min-w-0 text-start cursor-pointer"
        @click="emit('play')"
      >
        <template v-if="leadingMode === 'number'">
          <span v-if="active && isPlaying" class="w-6 flex justify-end shrink-0" role="img" aria-label="Playing">
            <span class="keo-eq"><span /><span /><span /></span>
          </span>
          <UIcon
            v-else-if="active"
            name="i-material-symbols:pause-rounded"
            class="w-6 size-4 text-primary shrink-0"
            aria-label="Paused"
          />
          <span v-else class="w-6 text-xs text-muted tabular-nums text-end shrink-0">{{ leadingNumber }}</span>
        </template>

        <template v-else>
          <span v-if="leadingMode === 'rank'" class="w-5 text-xs text-muted tabular-nums text-end shrink-0">
            {{ leadingNumber }}
          </span>
          <div class="relative size-10 rounded-md overflow-hidden bg-muted shrink-0 flex items-center justify-center">
            <img
              v-if="coverUrl"
              :src="coverUrl"
              :alt="track.title"
              loading="lazy"
              decoding="async"
              class="size-full object-cover"
              @error="emit('cover-error', track.cover_url)"
            />
            <UIcon v-else name="i-material-symbols:music-note-rounded" class="size-5 text-muted" aria-hidden="true" />
          </div>
        </template>

        <div class="min-w-0 flex-1">
          <p class="flex items-center gap-1.5 font-track min-w-0" :class="active ? 'text-primary' : 'text-highlighted'">
            <template v-if="leadingMode !== 'number'">
              <span v-if="active && isPlaying" class="keo-eq shrink-0" role="img" aria-label="Playing">
                <span /><span /><span />
              </span>
              <UIcon
                v-else-if="active"
                name="i-material-symbols:pause-rounded"
                class="size-4 text-primary shrink-0"
                aria-label="Paused"
              />
            </template>
            <span class="truncate">{{ track.title }}</span>
          </p>
          <p v-if="subtitle" class="text-sm text-muted truncate">{{ subtitle }}</p>
        </div>
      </button>

      <span
        v-if="trailingText"
        class="text-xs text-muted tabular-nums shrink-0"
        :class="hideTrailingOnMobile ? 'hidden sm:block' : ''"
      >
        {{ trailingText }}
      </span>

      <template v-if="showReorder">
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:arrow-upward-rounded"
          :disabled="!canMoveUp"
          class="min-h-9 min-w-9 justify-center"
          aria-label="Move up"
          @click="emit('move-up')"
        />
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:arrow-downward-rounded"
          :disabled="!canMoveDown"
          class="min-h-9 min-w-9 justify-center"
          aria-label="Move down"
          @click="emit('move-down')"
        />
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:delete-outline-rounded"
          class="min-h-9 min-w-9 justify-center"
          aria-label="Remove from playlist"
          @click="emit('remove')"
        />
      </template>

      <template v-else>
        <UButton
          v-if="showStar"
          size="sm"
          color="neutral"
          variant="ghost"
          :icon="track.starred ? 'i-material-symbols:star-rounded' : 'i-material-symbols:star-outline-rounded'"
          :class="track.starred ? 'min-h-9 min-w-9 justify-center text-primary' : 'min-h-9 min-w-9 justify-center text-muted'"
          :aria-label="starAriaLabel"
          @click="emit('toggle-star')"
        />
        <UButton
          v-if="showAddToPlaylist"
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:playlist-add-rounded"
          class="min-h-9 min-w-9 justify-center"
          aria-label="Add to playlist"
          @click="emit('add-to-playlist')"
        />
      </template>

      <UDropdownMenu :items="menuItems" :content="{ align: 'end' }">
        <UButton
          size="sm"
          color="neutral"
          variant="ghost"
          icon="i-material-symbols:more-horiz"
          class="min-h-9 min-w-9 justify-center opacity-100 md:opacity-0 md:group-hover:opacity-100 md:group-focus-within:opacity-100 focus-visible:opacity-100 transition-opacity"
          aria-label="Track actions"
        />
      </UDropdownMenu>
    </div>
  </UContextMenu>
</template>
