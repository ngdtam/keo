<script lang="ts">
export interface SongItem {
  video_id?: string
  recording_id?: string
  title: string
  artists: string[]
  artist?: string
  album: string | null
  rg_id?: string
  album_type?: string
  track_number?: number
  cover_url?: string
  in_library?: boolean
  owned?: boolean
  active?: boolean
}
</script>

<script setup lang="ts">
import { reactive } from 'vue'
import { apiPostJson } from '../api'

withDefaults(
  defineProps<{
    songs: SongItem[]
    emptyText?: string
  }>(),
  { emptyText: 'No songs.' },
)

const toast = useToast()
const loading = reactive<Record<string, boolean>>({})
const queued = reactive<Record<string, boolean>>({})
const adding = reactive<Record<string, boolean>>({})
const added = reactive<Record<string, boolean>>({})

function songKey(song: SongItem): string {
  return song.video_id || song.recording_id || `${song.title}::${song.artists.join(',')}`
}

async function download(song: SongItem) {
  const key = songKey(song)
  loading[key] = true
  try {
    await apiPostJson<{ owned: boolean; job: unknown }>('/api/downloads', {
      video_id: song.video_id || undefined,
      recording_id: song.recording_id || undefined,
      title: song.title,
      artists: song.artists.length ? song.artists : song.artist ? [song.artist] : [],
      allow_missing: true,
    })
    queued[key] = true
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Download failed',
      color: 'error',
    })
  } finally {
    loading[key] = false
  }
}

async function addToLibrary(song: SongItem) {
  const key = songKey(song)
  adding[key] = true
  try {
    await apiPostJson('/api/library/tracks', {
      title: song.title,
      artists: song.artists,
      artist: song.artist ?? '',
      album: song.album,
      album_type: song.album_type ?? null,
      mb_release_group_id: song.rg_id ?? null,
      video_id: song.video_id ?? null,
      recording_id: song.recording_id ?? null,
      cover_url: song.cover_url ?? null,
      track_number: song.track_number ?? null,
    })
    added[key] = true
    toast.add({ title: `Added ${song.title} to library`, color: 'success' })
  } catch (err) {
    toast.add({
      title: err instanceof Error ? err.message : 'Failed to add to library',
      color: 'error',
    })
  } finally {
    adding[key] = false
  }
}
</script>

<template>
  <p v-if="songs.length === 0" class="text-sm text-muted">
    {{ emptyText }}
  </p>

  <div v-else class="flex flex-col gap-2">
    <UCard v-for="song in songs" :key="songKey(song)">
      <div class="flex items-center justify-between gap-4">
        <div class="min-w-0 flex-1">
          <p class="font-medium truncate">{{ song.title }}</p>
          <p class="text-sm text-muted truncate">
            {{ song.artists.length ? song.artists.join(', ') : song.artist }}
            <template v-if="song.album"> · {{ song.album }}</template>
          </p>
        </div>

        <div class="flex items-center gap-2 shrink-0">
          <UButton
            v-if="song.video_id"
            variant="ghost"
            color="neutral"
            size="sm"
            :to="`/songs/${encodeURIComponent(song.video_id)}/radio`"
          >
            Radio
          </UButton>
          <UButton
            variant="outline"
            color="neutral"
            size="sm"
            :disabled="song.in_library || song.owned || added[songKey(song)] || adding[songKey(song)]"
            :loading="adding[songKey(song)]"
            @click="addToLibrary(song)"
          >
            {{ song.in_library || song.owned || added[songKey(song)] ? 'In library' : 'Add to library' }}
          </UButton>
          <UBadge v-if="song.owned" color="success" variant="subtle" size="sm">
            Owned
          </UBadge>
          <UBadge v-else-if="song.active || queued[songKey(song)]" color="warning" variant="subtle" size="sm">
            Queued
          </UBadge>
          <UButton
            v-else
            color="primary"
            size="sm"
            :disabled="loading[songKey(song)]"
            :loading="loading[songKey(song)]"
            @click="download(song)"
          >
            Download
          </UButton>
        </div>
      </div>
      <UProgress v-if="queued[songKey(song)]" size="xs" color="primary" class="mt-2" />
    </UCard>
  </div>
</template>
