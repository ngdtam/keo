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
  preview_url?: string
  in_library?: boolean
  owned?: boolean
  active?: boolean
}
</script>

<script setup lang="ts">
import { onBeforeUnmount, reactive, ref } from 'vue'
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
const brokenCovers = reactive<Record<string, boolean>>({})
const playingKey = ref('')
let previewAudio: HTMLAudioElement | null = null

function stopPreview() {
  if (previewAudio) {
    previewAudio.onended = null
    previewAudio.onerror = null
    previewAudio.pause()
    previewAudio.removeAttribute('src')
    previewAudio.load()
    previewAudio = null
  }
  playingKey.value = ''
}

function togglePreview(song: SongItem) {
  if (!song.preview_url) return
  const key = songKey(song)
  if (playingKey.value === key) {
    stopPreview()
    return
  }
  stopPreview()
  const audio = new Audio(song.preview_url)
  previewAudio = audio
  playingKey.value = key
  audio.onended = () => {
    if (previewAudio === audio && playingKey.value === key) playingKey.value = ''
  }
  audio.onerror = () => {
    if (previewAudio !== audio) return
    if (playingKey.value === key) playingKey.value = ''
    toast.add({ title: `Failed to play preview for ${song.title}`, color: 'error' })
  }
  void audio.play().catch(() => {
    if (previewAudio !== audio) return
    if (playingKey.value === key) playingKey.value = ''
    toast.add({ title: `Failed to play preview for ${song.title}`, color: 'error' })
  })
}

onBeforeUnmount(stopPreview)

function songKey(song: SongItem): string {
  return song.video_id || song.recording_id || `${song.title}::${song.artists.join(',')}`
}

async function download(song: SongItem) {
  const key = songKey(song)
  loading[key] = true
  try {
    const res = await apiPostJson<{ owned: boolean; job: unknown }>('/api/downloads', {
      video_id: song.video_id || undefined,
      recording_id: song.recording_id || undefined,
      title: song.title,
      artists: song.artists.length ? song.artists : song.artist ? [song.artist] : [],
      allow_missing: true,
    })
    if (res.owned) {
      toast.add({ title: `${song.title} is already in library`, color: 'neutral' })
    } else {
      queued[key] = true
      toast.add({
        title: `Queued ${song.title}`,
        color: 'success',
        actions: [{ label: 'View activity', to: '/activity', variant: 'outline', color: 'neutral' }],
      })
    }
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
      deezer_album_id: song.rg_id ?? null,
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
  <UEmpty
    v-if="songs.length === 0"
    icon="i-material-symbols:music-note-rounded"
    :title="emptyText"
    variant="subtle"
  />

  <div v-else class="divide-y divide-default rounded-[4px] border border-default bg-default">
    <div
      v-for="song in songs"
      :key="songKey(song)"
      class="flex flex-col gap-2 px-3 py-2.5 transition-colors"
      :class="playingKey === songKey(song) ? 'bg-elevated/60' : 'hover:bg-elevated/40'"
    >
      <div class="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between sm:gap-3">
        <div class="flex items-center gap-3 min-w-0 flex-1">
          <div class="size-10 shrink-0 overflow-hidden rounded bg-muted">
            <img
              v-if="song.cover_url && !brokenCovers[song.cover_url]"
              :src="song.cover_url"
              :alt="song.title"
              loading="lazy"
              class="h-full w-full object-cover"
              @error="brokenCovers[song.cover_url] = true"
            />
            <div v-else class="flex h-full w-full items-center justify-center text-muted">
              <UIcon name="i-material-symbols:music-note-rounded" class="size-4" />
            </div>
          </div>

          <div class="min-w-0 flex-1">
            <p class="font-track truncate flex items-center gap-2">
              <span v-if="playingKey === songKey(song)" class="keo-eq shrink-0" aria-hidden="true">
                <span /><span /><span />
              </span>
              <span class="truncate">{{ song.title }}</span>
            </p>
            <p class="text-sm text-muted truncate">
              {{ song.artists.length ? song.artists.join(', ') : song.artist }}
              <template v-if="song.album"> · {{ song.album }}</template>
            </p>
          </div>
        </div>

        <div class="flex flex-wrap items-center justify-end gap-1.5 sm:shrink-0">
          <UTooltip v-if="song.preview_url" :text="playingKey === songKey(song) ? 'Stop preview' : 'Play 30s preview'">
            <UButton
              variant="ghost"
              color="neutral"
              size="md"
              class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
              :icon="playingKey === songKey(song) ? 'i-material-symbols:pause-rounded' : 'i-material-symbols:play-arrow-rounded'"
              :aria-label="playingKey === songKey(song) ? 'Stop preview' : 'Preview'"
              @click="togglePreview(song)"
            />
          </UTooltip>
          <UTooltip v-if="song.video_id" text="Radio">
            <UButton
              variant="ghost"
              color="neutral"
              size="md"
              class="min-h-10 min-w-10 justify-center sm:min-h-0 sm:min-w-0"
              icon="i-material-symbols:radio-rounded"
              aria-label="Radio"
              :to="`/songs/${encodeURIComponent(song.video_id)}/radio`"
            />
          </UTooltip>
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
          <UBadge v-if="song.owned" color="success" variant="soft">
            Owned
          </UBadge>
          <UBadge v-else-if="song.active || queued[songKey(song)]" color="warning" variant="soft">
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
    </div>
  </div>
</template>
