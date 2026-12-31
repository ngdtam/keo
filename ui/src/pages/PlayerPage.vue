<script setup lang="ts">
import KeoLogo from '../components/KeoLogo.vue'
</script>

<template>
  <div class="min-h-dvh flex flex-col bg-default text-default">
    <header class="h-14 shrink-0 border-b border-default px-4 sm:px-6 flex items-center justify-between">
      <div class="flex items-center gap-2 min-w-0">
        <KeoLogo variant="lockup" :size="28" class="text-highlighted" />
      </div>
      <span class="text-sm text-muted">Player</span>
    </header>

    <main class="flex-1 flex items-center justify-center px-4 py-12">
      <div class="w-full max-w-md text-center space-y-3">
        <div class="mx-auto size-12 rounded-full bg-elevated flex items-center justify-center text-muted">
          <UIcon name="i-material-symbols:headphones-rounded" class="size-6" aria-hidden="true" />
        </div>
        <h1 class="text-2xl font-semibold tracking-tight text-highlighted">
          Kéo Player
        </h1>
        <p class="text-sm text-muted leading-6">
          Listening mode is ready as a separate shell. Playback, queue, and synced lyrics arrive in the next phase.
        </p>
      </div>
    </main>
  </div>
</template>
