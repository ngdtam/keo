<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { DropdownMenuItem, NavigationMenuItem } from '@nuxt/ui'
import { apiPostJson } from './api'
import { useSidebarState } from './composables/useSidebarState'
import GlobalSearchModal from './components/GlobalSearchModal.vue'
import KeoLogo from './components/KeoLogo.vue'
import LaunchSplash from './components/LaunchSplash.vue'

type AppearanceMode = 'system' | 'light' | 'dark'
const COLOR_SCHEME_KEY = 'vueuse-color-scheme'

const route = useRoute()
const router = useRouter()
const {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  healthCount,
  healthLevel,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} = useSidebarState()

const appearance = ref<AppearanceMode>('system')

function applyAppearance(mode: AppearanceMode) {
  appearance.value = mode
  if (typeof window === 'undefined') return
  localStorage.setItem(COLOR_SCHEME_KEY, mode === 'system' ? 'auto' : mode)
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
  const isDark = mode === 'dark' || (mode === 'system' && prefersDark)
  document.documentElement.classList.toggle('dark', isDark)
}

if (typeof window !== 'undefined') {
  const saved = localStorage.getItem(COLOR_SCHEME_KEY)
  if (saved === 'light' || saved === 'dark') {
    applyAppearance(saved)
  } else {
    applyAppearance('system')
  }
}

const isAuthScreen = computed(() => route.path === '/login' || route.path === '/setup')

async function syncSidebar() {
  await router.isReady()
  await refreshSidebar(route.path)
}

defineShortcuts({
  meta_k: () => {
    if (!isAuthScreen.value) openSearch()
  },
})

watch(() => route.path, syncSidebar, { immediate: true })

const navItems = computed<NavigationMenuItem[]>(() => [
  { label: 'Home', icon: 'i-material-symbols:home-outline-rounded', to: '/' },
  { label: 'Library', icon: 'i-material-symbols:library-music-outline-rounded', to: '/library' },
  { label: 'Charts', icon: 'i-material-symbols:trending-up-rounded', to: '/charts' },
  { label: 'Moods', icon: 'i-material-symbols:auto-awesome-outline-rounded', to: '/moods' },
  {
    label: 'Review',
    icon: 'i-material-symbols:inbox-outline-rounded',
    to: '/review',
    badge: reviewCount.value > 0 ? String(reviewCount.value) : undefined,
  },
  {
    label: 'Activity',
    icon: 'i-material-symbols:monitoring-rounded',
    to: '/activity',
    badge:
      activeJobsCount.value > 0
        ? { label: String(activeJobsCount.value), color: 'primary' }
        : undefined,
  },
  {
    label: 'Settings',
    icon: 'i-material-symbols:settings-outline-rounded',
    to: '/settings/general',
    active: route.path.startsWith('/settings'),
    defaultOpen: route.path.startsWith('/settings'),
    badge: settingsWarn.value ? { label: '!', color: 'warning' } : undefined,
    children: [
      { label: 'General', to: '/settings/general', active: route.path === '/settings' || route.path === '/settings/general' },
      { label: 'Connections', to: '/settings/connections' },
      { label: 'Security', to: '/settings/security' },
    ],
  },
  {
    label: 'System',
    icon: 'i-material-symbols:dns-outline-rounded',
    to: '/system/status',
    active: route.path.startsWith('/system'),
    defaultOpen: route.path.startsWith('/system'),
    badge:
      healthCount.value > 0
        ? { label: String(healthCount.value), color: healthLevel.value === 'error' ? 'error' : 'warning' }
        : undefined,
    children: [
      {
        label: 'Status',
        to: '/system/status',
        active: route.path === '/system' || route.path === '/system/status',
        badge:
          healthCount.value > 0
            ? { label: String(healthCount.value), color: healthLevel.value === 'error' ? 'error' : 'warning' }
            : undefined,
      },
      { label: 'Tasks', to: '/system/tasks' },
      { label: 'Backups', to: '/system/backups' },
      { label: 'Events', to: '/system/events' },
      { label: 'Logs', to: '/system/logs' },
    ],
  },
])

const footerNavItems: NavigationMenuItem[] = [
  { label: 'Trash', icon: 'i-material-symbols:delete-outline-rounded', to: '/library/trash' },
  { label: 'API Docs', icon: 'i-material-symbols:description-outline-rounded', to: '/docs', target: '_blank' },
]

const displayUsername = computed(() => username.value || 'Admin')
const userInitial = computed(() => displayUsername.value.slice(0, 1).toUpperCase() || 'A')

const userMenuItems = computed<DropdownMenuItem[][]>(() => [
  [
    {
      type: 'label',
      label: displayUsername.value,
      avatar: { text: userInitial.value },
    },
  ],
  [
    {
      label: 'Appearance',
      icon:
        appearance.value === 'dark'
          ? 'i-material-symbols:dark-mode-outline-rounded'
          : appearance.value === 'light'
            ? 'i-material-symbols:light-mode-outline-rounded'
            : 'i-material-symbols:computer-outline-rounded',
      children: [
        {
          label: 'System',
          icon: 'i-material-symbols:computer-outline-rounded',
          type: 'checkbox',
          checked: appearance.value === 'system',
          onSelect: () => applyAppearance('system'),
        },
        {
          label: 'Light',
          icon: 'i-material-symbols:light-mode-outline-rounded',
          type: 'checkbox',
          checked: appearance.value === 'light',
          onSelect: () => applyAppearance('light'),
        },
        {
          label: 'Dark',
          icon: 'i-material-symbols:dark-mode-outline-rounded',
          type: 'checkbox',
          checked: appearance.value === 'dark',
          onSelect: () => applyAppearance('dark'),
        },
      ],
    },
    {
      label: 'Security & API',
      icon: 'i-material-symbols:shield-lock-outline-rounded',
      to: '/settings/security',
    },
  ],
  [
    {
      label: 'Sign out',
      icon: 'i-material-symbols:logout-rounded',
      color: 'error',
      onSelect: signOut,
    },
  ],
])

async function signOut() {
  disconnectEvents()
  await apiPostJson('/api/auth/logout')
  await router.push('/login')
}
</script>

<template>
  <UApp>
    <LaunchSplash />
    <RouterView v-if="isAuthScreen" />

    <UDashboardGroup v-else>
      <UDashboardSidebar collapsible resizable :ui="{ footer: 'border-t border-default' }">
        <template #header="{ collapsed }">
          <RouterLink
            v-if="!collapsed"
            to="/"
            class="group flex items-center gap-2 font-semibold text-base tracking-tight px-1 min-w-0"
            aria-label="Kéo"
          >
            <KeoLogo variant="lockup" :size="28" :active="activeJobsCount > 0" class="text-highlighted" />
          </RouterLink>
          <UDashboardSidebarCollapse :class="collapsed ? 'mx-auto' : 'ms-auto'" />
        </template>

        <template #default="{ collapsed }">
          <UDashboardSearchButton :collapsed="collapsed" class="mb-2" @click="openSearch" />

          <UNavigationMenu
            :collapsed="collapsed"
            :items="navItems"
            orientation="vertical"
            tooltip
            popover
          />

          <UNavigationMenu
            :collapsed="collapsed"
            :items="footerNavItems"
            orientation="vertical"
            tooltip
            class="mt-auto"
          />
        </template>

        <template #footer="{ collapsed }">
          <UDropdownMenu
            :items="userMenuItems"
            :content="{ align: 'center', collisionPadding: 12 }"
            :ui="{ content: collapsed ? 'w-48' : 'w-(--reka-dropdown-menu-trigger-width)' }"
          >
            <UButton
              color="neutral"
              variant="ghost"
              block
              :square="collapsed"
              class="justify-start data-[state=open]:bg-elevated"
              :aria-label="`User menu (${displayUsername})`"
            >
              <UAvatar :text="userInitial" size="xs" class="shrink-0" />
              <span v-if="!collapsed" class="truncate text-sm font-medium">{{ displayUsername }}</span>
              <UIcon
                v-if="!collapsed"
                name="i-material-symbols:unfold-more-rounded"
                class="ms-auto size-4 text-dimmed shrink-0"
              />
            </UButton>
          </UDropdownMenu>
        </template>
      </UDashboardSidebar>

      <RouterView v-slot="{ Component }">
        <Transition name="keo-fade" mode="out-in">
          <component :is="Component" />
        </Transition>
      </RouterView>

      <UButton
        color="primary"
        variant="solid"
        size="xl"
        icon="i-material-symbols:search-rounded"
        aria-label="Search library and new songs"
        class="fixed bottom-6 right-6 z-40 rounded-full shadow-lg"
        @click="openSearch"
      />

      <GlobalSearchModal v-model:open="searchOpen" />
    </UDashboardGroup>
  </UApp>
</template>
