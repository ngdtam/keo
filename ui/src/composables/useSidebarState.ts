import { ref } from 'vue'
import { apiGet } from '../api'

interface SidebarDashboard {
  nav_review_count?: number
  nav_active_jobs_count?: number
  nav_settings_warn?: boolean
  nav_health_count?: number
  nav_health_level?: 'ok' | 'warn' | 'error'
  username?: string
  latest_job_sig?: string
}

const reviewCount = ref(0)
const activeJobsCount = ref(0)
const settingsWarn = ref(false)
const healthCount = ref(0)
const healthLevel = ref<'ok' | 'warn' | 'error'>('ok')
const username = ref('')
const jobsVersion = ref(0)
const sseConnected = ref(false)
const searchOpen = ref(false)

let eventSource: EventSource | null = null
let lastJobSig: string | null = null
let unloadBound = false
let navCountsInFlight: Promise<void> | null = null
let lastNavFetchAt = 0

function disconnectEvents() {
  if (eventSource) {
    eventSource.close()
    eventSource = null
  }
  sseConnected.value = false
  lastJobSig = null
}

function connectEvents() {
  if (typeof window === 'undefined' || typeof EventSource === 'undefined') return
  if (!unloadBound) {
    unloadBound = true
    window.addEventListener('beforeunload', disconnectEvents)
    window.addEventListener('pagehide', disconnectEvents)
  }
  if (eventSource) return
  const es = new EventSource('/api/events')
  eventSource = es
  es.onopen = () => {
    sseConnected.value = true
  }
  es.addEventListener('state', (evt) => {
    sseConnected.value = true
    try {
      const data = JSON.parse((evt as MessageEvent<string>).data) as SidebarDashboard
      const nextReview = data.nav_review_count ?? 0
      const nextActive = data.nav_active_jobs_count ?? 0
      const nextSig = `${nextReview}:${nextActive}:${data.latest_job_sig ?? ''}`
      reviewCount.value = nextReview
      activeJobsCount.value = nextActive
      settingsWarn.value = Boolean(data.nav_settings_warn)
      healthCount.value = data.nav_health_count ?? 0
      healthLevel.value = data.nav_health_level ?? 'ok'
      if (data.username) username.value = data.username
      if (lastJobSig !== null && nextSig !== lastJobSig) {
        jobsVersion.value += 1
      }
      lastJobSig = nextSig
    } catch {
      // ignore malformed event payload
    }
  })
  es.onerror = () => {
    sseConnected.value = false
    if (es.readyState === EventSource.CLOSED && eventSource === es) {
      eventSource = null
    }
  }
}

export function useSidebarState() {
  async function refreshSidebar(path: string) {
    if (path === '/login' || path === '/setup' || path === '/player' || path.startsWith('/player/')) {
      disconnectEvents()
      return
    }
    connectEvents()
    if (navCountsInFlight) return navCountsInFlight
    if (Date.now() - lastNavFetchAt < 300) return
    lastNavFetchAt = Date.now()
    navCountsInFlight = (async () => {
      try {
        const data = await apiGet<SidebarDashboard>('/api/nav-counts')
        reviewCount.value = data.nav_review_count ?? 0
        activeJobsCount.value = data.nav_active_jobs_count ?? 0
        settingsWarn.value = Boolean(data.nav_settings_warn)
        healthCount.value = data.nav_health_count ?? 0
        healthLevel.value = data.nav_health_level ?? 'ok'
        if (data.username) username.value = data.username
      } catch {
        // 401 redirects to /login; other errors leave prior badge state
      } finally {
        navCountsInFlight = null
      }
    })()
    return navCountsInFlight
  }

  function setReviewCount(count: number) {
    reviewCount.value = count
  }

  function openSearch() {
    searchOpen.value = true
  }

  return {
    reviewCount,
    activeJobsCount,
    settingsWarn,
    healthCount,
    healthLevel,
    username,
    jobsVersion,
    sseConnected,
    searchOpen,
    openSearch,
    refreshSidebar,
    setReviewCount,
    disconnectEvents,
  }
}
