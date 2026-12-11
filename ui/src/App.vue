<script setup lang="ts">
import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { NavigationMenuItem } from '@nuxt/ui'
import { apiPostJson } from './api'
import { useSidebarState } from './composables/useSidebarState'

const route = useRoute()
const router = useRouter()
const { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents } = useSidebarState()

async function syncSidebar() {
  await router.isReady()
  await refreshSidebar(route.path)
}

function goSearch() {
  if (route.path !== '/search') {
    router.push('/search')
  } else {
    document.querySelector<HTMLInputElement>('#search input')?.focus()
  }
}

defineShortcuts({
  meta_k: goSearch,
})

watch(() => route.path, syncSidebar, { immediate: true })

const navItems = computed<NavigationMenuItem[]>(() => [
  { label: 'Home', icon: 'i-lucide-house', to: '/' },
  { label: 'Library', icon: 'i-lucide-library', to: '/library' },
  { label: 'Search', icon: 'i-lucide-search', to: '/search' },
  { label: 'Charts', icon: 'i-lucide-trending-up', to: '/charts' },
  { label: 'Moods', icon: 'i-lucide-sparkles', to: '/moods' },
  {
    label: 'Review',
    icon: 'i-lucide-inbox',
    to: '/review',
    badge: reviewCount.value > 0 ? String(reviewCount.value) : undefined,
  },
  {
    label: 'Activity',
    icon: 'i-lucide-activity',
    to: '/activity',
    badge:
      activeJobsCount.value > 0
        ? { label: String(activeJobsCount.value), color: 'primary' }
        : undefined,
  },
  {
    label: 'Settings',
    icon: 'i-lucide-settings',
    to: '/settings',
    badge: settingsWarn.value ? { label: '!', color: 'warning' } : undefined,
  },
])

async function signOut() {
  disconnectEvents()
  await apiPostJson('/api/auth/logout')
  await router.push('/login')
}
</script>

<template>
  <UApp>
    <RouterView v-if="route.path === '/login' || route.path === '/setup'" />

    <UDashboardGroup v-else>
      <UDashboardSidebar collapsible resizable>
        <template #header="{ collapsed }">
          <RouterLink
            to="/"
            class="flex items-center gap-2 font-semibold text-base tracking-tight px-1 min-w-0"
            aria-label="Kéo"
          >
            <span class="size-6 shrink-0 rounded-md bg-primary/15 text-primary flex items-center justify-center">
              <UIcon name="i-lucide-disc-3" class="size-4" />
            </span>
            <span v-if="!collapsed" class="truncate">Kéo</span>
          </RouterLink>
          <UDashboardSidebarCollapse class="ms-auto" />
        </template>

        <template #default="{ collapsed }">
          <UDashboardSearchButton :collapsed="collapsed" class="mb-2" @click="goSearch" />

          <UNavigationMenu
            :collapsed="collapsed"
            :items="navItems"
            orientation="vertical"
          />
        </template>

        <template #footer="{ collapsed }">
          <div class="flex flex-col gap-2 w-full">
            <div class="flex items-center justify-between gap-2">
              <UColorModeSelect size="xs" />
              <UButton
                v-if="!collapsed"
                color="neutral"
                variant="ghost"
                size="xs"
                icon="i-lucide-log-out"
                @click="signOut"
              >
                Sign out
              </UButton>
            </div>
            <p v-if="!collapsed" class="text-[11px] text-muted leading-tight">
              <a href="https://ytmusicapi.readthedocs.io/" target="_blank" rel="noreferrer" class="hover:underline">ytmusicapi</a>
              ·
              <a href="https://github.com/yt-dlp/yt-dlp" target="_blank" rel="noreferrer" class="hover:underline">yt-dlp</a>
              ·
              <a href="https://mediaarea.net/en/MediaInfo" target="_blank" rel="noreferrer" class="hover:underline">MediaInfo</a>
              ·
              <a href="https://ui.nuxt.com/" target="_blank" rel="noreferrer" class="hover:underline">Nuxt UI</a>
            </p>
          </div>
        </template>
      </UDashboardSidebar>

      <RouterView />
    </UDashboardGroup>
  </UApp>
</template>
