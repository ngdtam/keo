import { ref } from 'vue'
import { apiGet } from '../api'

interface SidebarDashboard {
  nav_review_count?: number
  nav_active_jobs_count?: number
  nav_settings_warn?: boolean
}

const reviewCount = ref(0)
const activeJobsCount = ref(0)
const settingsWarn = ref(false)

export function useSidebarState() {
  async function refreshSidebar(path: string) {
    if (path === '/login' || path === '/setup') return
    try {
      const data = await apiGet<SidebarDashboard>('/api/dashboard')
      reviewCount.value = data.nav_review_count ?? 0
      activeJobsCount.value = data.nav_active_jobs_count ?? 0
      settingsWarn.value = Boolean(data.nav_settings_warn)
    } catch {
      // 401 redirects to /login; other errors leave prior badge state
    }
  }

  function setReviewCount(count: number) {
    reviewCount.value = count
  }

  return {
    reviewCount,
    activeJobsCount,
    settingsWarn,
    refreshSidebar,
    setReviewCount,
  }
}
