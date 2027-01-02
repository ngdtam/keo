<script setup lang="ts">
import { computed, ref } from 'vue'
import type { DropdownMenuItem } from '@nuxt/ui'
import type { PlayerAlbum } from '../../player/api'

const props = withDefaults(
  defineProps<{
    album: PlayerAlbum
    coverUrl: string
    subtitle: string
    meta?: string
    loading?: boolean
  }>(),
  {
    meta: '',
    loading: false,
  },
)

const emit = defineEmits<{
  'cover-error': [url: string]
  play: [album: PlayerAlbum]
  'play-next': [album: PlayerAlbum]
  'add-to-queue': [album: PlayerAlbum]
  shuffle: [album: PlayerAlbum]
}>()

const menuOpen = ref(false)

const menuItems = computed<DropdownMenuItem[][]>(() => [
  [
    {
      label: 'Play next',
      icon: 'i-material-symbols:playlist-play-rounded',
      onSelect: () => emit('play-next', props.album),
    },
    {
      label: 'Add to queue',
      icon: 'i-material-symbols:add-to-queue-rounded',
      onSelect: () => emit('add-to-queue', props.album),
    },
    {
      label: 'Shuffle album',
      icon: 'i-material-symbols:shuffle-rounded',
      onSelect: () => emit('shuffle', props.album),
    },
  ],
])
</script>

<template>
  <div class="group relative flex flex-col min-w-0" data-testid="player-album-card">
    <div class="relative aspect-square w-full">
      <RouterLink
        :to="`/player/albums/${album.album_id}`"
        class="size-full overflow-hidden rounded-lg bg-muted ring-1 ring-inset ring-black/10 dark:ring-white/10 transition-all duration-200 group-hover:-translate-y-0.5 group-hover:shadow-md group-hover:ring-primary/40 flex items-center justify-center"
      >
        <img
          v-if="coverUrl"
          :src="coverUrl"
          :alt="album.album"
          loading="lazy"
          decoding="async"
          class="size-full object-cover group-hover:scale-[1.03] transition-transform duration-200"
          @error="emit('cover-error', album.cover_url)"
        />
        <UIcon v-else name="i-material-symbols:album-outline" class="size-10 text-muted" aria-hidden="true" />
      </RouterLink>

      <!-- Desktop-only quick-play controls (max 2 compact corner buttons) -->
      <div
        class="hidden md:flex items-center gap-1.5 absolute bottom-2 right-2 z-10 transition-opacity duration-150"
        :class="
          menuOpen
            ? 'opacity-100'
            : 'opacity-0 group-hover:opacity-100 group-focus-within:opacity-100'
        "
      >
        <UDropdownMenu v-model:open="menuOpen" :items="menuItems" :content="{ align: 'end' }">
          <UButton
            size="sm"
            color="neutral"
            variant="ghost"
            icon="i-material-symbols:more-horiz"
            aria-label="Album actions"
            data-testid="album-card-menu"
            class="size-9 rounded-full justify-center bg-stone-900/85 text-stone-100 hover:bg-stone-900 hover:text-white shadow-md"
            @click.stop.prevent
          />
        </UDropdownMenu>
        <UButton
          size="sm"
          color="primary"
          variant="solid"
          icon="i-material-symbols:play-arrow-rounded"
          aria-label="Play album"
          data-testid="album-card-play"
          :loading="loading"
          class="size-9 rounded-full justify-center shadow-lg"
          @click.stop.prevent="emit('play', album)"
        />
      </div>
    </div>

    <RouterLink
      :to="`/player/albums/${album.album_id}`"
      class="pt-2 flex flex-col gap-0.5 min-w-0"
    >
      <p class="font-track leading-snug text-highlighted group-hover:text-primary transition-colors truncate">
        {{ album.album }}
      </p>
      <p class="text-sm text-muted truncate">{{ subtitle }}</p>
      <p v-if="meta" class="text-xs text-muted tabular-nums truncate">{{ meta }}</p>
    </RouterLink>
  </div>
</template>
