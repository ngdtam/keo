<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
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

const sidebarCollapsed = ref(false)
const openNavGroups = ref<string[]>([])
const isTogglingCollapse = ref(false)
let collapseAnimTimer: ReturnType<typeof setTimeout> | null = null

watch(sidebarCollapsed, () => {
  isTogglingCollapse.value = true
  if (collapseAnimTimer) clearTimeout(collapseAnimTimer)
  collapseAnimTimer = setTimeout(() => {
    isTogglingCollapse.value = false
    collapseAnimTimer = null
  }, 220)
})

onBeforeUnmount(() => {
  if (collapseAnimTimer) clearTimeout(collapseAnimTimer)
})

const isAuthScreen = computed(() => route.path === '/login' || route.path === '/setup')
const isPlayerShell = computed(() => route.path === '/player' || route.path.startsWith('/player/'))
const toasterConfig = computed(() =>
  isPlayerShell.value
    ? { position: 'top-right' as const, ui: { viewport: 'top-16 right-4' } }
    : undefined,
)

async function syncSidebar() {
  await router.isReady()
  if (route.path.startsWith('/settings') && !openNavGroups.value.includes('settings')) {
    openNavGroups.value = [...openNavGroups.value, 'settings']
  }
  if (route.path.startsWith('/system') && !openNavGroups.value.includes('system')) {
    openNavGroups.value = [...openNavGroups.value, 'system']
  }
  await refreshSidebar(route.path)
}

defineShortcuts({
  meta_k: {
    usingInput: true,
    handler: () => {
      if (!isAuthScreen.value && !isPlayerShell.value) openSearch()
    },
  },
})

watch(() => route.path, syncSidebar, { immediate: true })

const sidebarNavUi = {
  link: 'py-2.5 px-3 text-[15px] leading-6 gap-3 before:rounded-lg [&.text-primary]:before:bg-primary/10',
  linkLeadingIcon: 'size-5',
  linkTrailingBadge: 'px-2 py-0.5 text-xs leading-4 font-medium tabular-nums rounded-full',
  childLink: 'py-2 px-3 text-sm before:rounded-lg',
  content: 'overflow-hidden',
  separator: 'my-2',
}

const sidebarNavUiCollapsed = {
  link: 'py-2.5 px-0 justify-center before:rounded-lg [&.text-primary]:before:bg-primary/10',
  linkLeadingIcon: 'size-5',
  separator: 'my-2',
}

const footerNavUi = {
  link: 'py-2 px-3 text-sm leading-5 gap-2.5 [&:not(.text-primary)]:text-muted before:rounded-lg [&.text-primary]:before:bg-primary/10',
  linkLeadingIcon: 'size-4',
}

const footerNavUiCollapsed = {
  link: 'py-2 px-0 justify-center [&:not(.text-primary)]:text-muted before:rounded-lg [&.text-primary]:before:bg-primary/10',
  linkLeadingIcon: 'size-4',
}

const navItems = computed<NavigationMenuItem[][]>(() => [
  [
    { label: 'Home', 'aria-label': 'Home', icon: 'i-material-symbols:home-outline-rounded', to: '/' },
    { label: 'Library', 'aria-label': 'Library', icon: 'i-material-symbols:library-music-outline-rounded', to: '/library' },
    { label: 'Charts', 'aria-label': 'Charts', icon: 'i-material-symbols:trending-up-rounded', to: '/charts' },
    { label: 'Moods', 'aria-label': 'Moods', icon: 'i-material-symbols:auto-awesome-outline-rounded', to: '/moods' },
  ],
  [
    {
      label: 'Review',
      'aria-label': reviewCount.value > 0 ? `Review (${reviewCount.value})` : 'Review',
      icon: 'i-material-symbols:inbox-outline-rounded',
      to: '/review',
      chip: sidebarCollapsed.value && reviewCount.value > 0 ? { color: 'primary', size: '2xs' } : undefined,
      badge:
        reviewCount.value > 0
          ? { label: String(reviewCount.value), color: 'neutral', variant: 'soft', size: 'md' }
          : undefined,
    },
    {
      label: 'Activity',
      'aria-label': activeJobsCount.value > 0 ? `Activity (${activeJobsCount.value})` : 'Activity',
      icon: 'i-material-symbols:monitoring-rounded',
      to: '/activity',
      chip: sidebarCollapsed.value && activeJobsCount.value > 0 ? { color: 'primary', size: '2xs' } : undefined,
      badge:
        activeJobsCount.value > 0
          ? { label: String(activeJobsCount.value), color: 'primary', variant: 'soft', size: 'md' }
          : undefined,
    },
    {
      label: 'Settings',
      'aria-label': 'Settings',
      value: 'settings',
      icon: 'i-material-symbols:settings-outline-rounded',
      to: '/settings/general',
      active: route.path.startsWith('/settings'),
      badge: settingsWarn.value ? { label: '!', color: 'warning', variant: 'soft', size: 'md' } : undefined,
      children: [
        { label: 'General', to: '/settings/general', active: route.path === '/settings' || route.path === '/settings/general' },
        { label: 'Connections', to: '/settings/connections' },
        { label: 'Security', to: '/settings/security' },
      ],
    },
    {
      label: 'System',
      'aria-label': healthCount.value > 0 ? `System (${healthCount.value} issues)` : 'System',
      value: 'system',
      icon: 'i-material-symbols:dns-outline-rounded',
      to: '/system/status',
      active: route.path.startsWith('/system'),
      chip:
        sidebarCollapsed.value && healthCount.value > 0
          ? { color: healthLevel.value === 'error' ? 'error' : 'warning', size: '2xs' }
          : undefined,
      badge:
        healthCount.value > 0 && !openNavGroups.value.includes('system')
          ? { label: String(healthCount.value), color: healthLevel.value === 'error' ? 'error' : 'warning', variant: 'soft', size: 'md' }
          : undefined,
      children: [
        {
          label: 'Status',
          to: '/system/status',
          active: route.path === '/system' || route.path === '/system/status',
          badge:
            healthCount.value > 0
              ? { label: String(healthCount.value), color: healthLevel.value === 'error' ? 'error' : 'warning', variant: 'soft', size: 'md' }
              : undefined,
        },
        { label: 'Tasks', to: '/system/tasks' },
        { label: 'Backups', to: '/system/backups' },
        { label: 'Events', to: '/system/events' },
        { label: 'Logs', to: '/system/logs' },
      ],
    },
  ],
])

const footerNavItems: NavigationMenuItem[] = [
  { label: 'Trash', 'aria-label': 'Trash', icon: 'i-material-symbols:delete-outline-rounded', to: '/library/trash' },
  { label: 'API Docs', 'aria-label': 'API Docs', icon: 'i-material-symbols:description-outline-rounded', to: '/docs', target: '_blank' },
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
  <UApp :toaster="toasterConfig">
    <LaunchSplash v-if="!isPlayerShell" />
    <RouterView v-if="isAuthScreen || isPlayerShell" />

    <UDashboardGroup v-else>
      <UDashboardSidebar
        v-model:collapsed="sidebarCollapsed"
        collapsible
        resizable
        :default-size="18"
        :min-size="15"
        :max-size="22"
        :ui="{
          root: isTogglingCollapse
            ? 'overflow-x-hidden transition-[width] duration-200 ease-out motion-reduce:transition-none'
            : 'overflow-x-hidden transition-[width] duration-200 ease-out data-[dragging=true]:transition-none motion-reduce:transition-none',
          header: sidebarCollapsed ? 'px-2 justify-center' : undefined,
          body: sidebarCollapsed ? 'px-2' : 'ps-4 pe-2 [scrollbar-gutter:stable]',
          footer: sidebarCollapsed ? 'border-t border-default px-2' : 'border-t border-default',
        }"
      >
        <template #header="{ collapsed }">
          <template v-if="!collapsed">
            <RouterLink
              to="/"
              class="group flex items-center gap-2 font-semibold text-base tracking-tight px-1 min-w-0"
              aria-label="Kéo"
            >
              <KeoLogo variant="lockup" :size="32" :active="activeJobsCount > 0" class="text-highlighted" />
            </RouterLink>
            <UDashboardSidebarCollapse class="ms-auto" />
          </template>
          <UTooltip v-else text="Expand sidebar" :content="{ side: 'right' }">
            <UButton
              color="neutral"
              variant="ghost"
              aria-label="Expand sidebar"
              class="group mx-auto flex flex-col items-center gap-1 p-1"
              @click="sidebarCollapsed = false"
            >
              <KeoLogo variant="mark" :size="24" :active="activeJobsCount > 0" label="" class="text-highlighted" />
              <UIcon
                name="i-material-symbols:left-panel-open-rounded"
                class="size-4 text-muted group-hover:text-highlighted transition-colors"
                aria-hidden="true"
              />
            </UButton>
          </UTooltip>
        </template>

        <template #default="{ collapsed }">
          <UDashboardSearchButton
            :collapsed="collapsed"
            size="lg"
            label="Search songs…"
            aria-label="Search library and new songs"
            class="mb-3 shrink-0"
            :ui="{ base: collapsed ? 'h-10 justify-center px-0' : 'h-10', leadingIcon: 'size-5', label: 'text-sm' }"
            @click="openSearch"
          />

          <UNavigationMenu
            v-model="openNavGroups"
            type="multiple"
            :collapsed="collapsed"
            :items="navItems"
            orientation="vertical"
            highlight
            tooltip
            popover
            :ui="collapsed ? sidebarNavUiCollapsed : sidebarNavUi"
          />

          <UNavigationMenu
            :collapsed="collapsed"
            :items="footerNavItems"
            orientation="vertical"
            tooltip
            :ui="collapsed ? footerNavUiCollapsed : footerNavUi"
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
              :class="[collapsed ? 'justify-center px-0' : 'justify-start', 'py-2 data-[state=open]:bg-elevated']"
              :aria-label="`User menu (${displayUsername})`"
            >
              <UAvatar :text="userInitial" size="sm" class="shrink-0" />
              <span v-if="!collapsed" class="truncate text-[15px] font-medium">{{ displayUsername }}</span>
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

      <GlobalSearchModal v-model:open="searchOpen" />
    </UDashboardGroup>
  </UApp>
</template>
