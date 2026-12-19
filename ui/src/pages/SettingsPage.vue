<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import type { NavigationMenuItem } from '@nuxt/ui'
import { apiGet, apiPostForm, apiPostJson } from '../api'

interface SettingChoice {
  name: string
  value: string
  label: string
  selected: boolean
  disabled: boolean
  premium: boolean
}

interface SettingGroup {
  title: string
  choices: SettingChoice[]
}

interface ScheduledTask {
  name: string
  interval_hours: number
  last_run: string | null
}

interface SettingsResponse {
  auth_error: string
  gaps: string[]
  cookie_line: string
  backoff_line: string
  notify_url: string
  media_refresh_url: string
  health_checks: [string, string][]
  last_backup: string | null
  tasks: ScheduledTask[]
  warnings: string[]
  groups: SettingGroup[]
  error: string | null
  recycle_days: number
  config_writable: boolean
  username: string
  api_key: string
}

type SettingsSection = 'general' | 'connections' | 'system' | 'security'

const route = useRoute()
const toast = useToast()

const activeSection = computed<SettingsSection>(() => {
  const sec = route.meta.section
  if (sec === 'connections' || sec === 'system' || sec === 'security') return sec
  return 'general'
})

const settingsNav = computed<NavigationMenuItem[][]>(() => [
  [
    {
      label: 'General',
      icon: 'i-material-symbols:tune-rounded',
      to: '/settings/general',
      active: route.path === '/settings' || route.path === '/settings/general',
    },
    {
      label: 'Connections',
      icon: 'i-material-symbols:cable-rounded',
      to: '/settings/connections',
    },
    {
      label: 'System',
      icon: 'i-material-symbols:memory-outline-rounded',
      to: '/settings/system',
    },
    {
      label: 'Security',
      icon: 'i-material-symbols:shield-lock-outline-rounded',
      to: '/settings/security',
    },
  ],
  [
    {
      label: 'API Docs',
      icon: 'i-material-symbols:description-outline-rounded',
      to: '/docs',
      target: '_blank',
    },
  ],
])

const data = ref<SettingsResponse | null>(null)
const loading = ref(false)
const error = ref('')
const busy = ref('')

const accountUsername = ref('')
const currentPassword = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const confirmResetKey = ref(false)
const showApiKey = ref(false)

const cookieFile = ref<File | null>(null)
const showYtmForm = ref(false)
const ytmMode = ref<'headers' | 'file'>('headers')
const ytmHeadersRaw = ref('')
const ytmAuthFile = ref<File | null>(null)
const notifyUrl = ref('')
const mediaRefreshUrl = ref('')

const spotdlGroups = computed(() =>
  (data.value?.groups ?? []).filter((g) => g.choices[0]?.name !== 'recycle_days'),
)
const recycleGroup = computed(() =>
  (data.value?.groups ?? []).find((g) => g.choices[0]?.name === 'recycle_days'),
)

function healthColor(level: string): 'error' | 'warning' | 'success' | 'neutral' {
  if (level === 'error') return 'error'
  if (level === 'warn' || level === 'warning') return 'warning'
  if (level === 'ok') return 'success'
  return 'neutral'
}

function showError(err: unknown, fallback: string) {
  toast.add({
    title: err instanceof Error ? err.message : fallback,
    color: 'error',
  })
}

async function loadSettings() {
  loading.value = true
  error.value = ''
  try {
    const res = await apiGet<SettingsResponse>('/api/settings')
    data.value = res
    accountUsername.value = res.username
    confirmResetKey.value = false
    notifyUrl.value = res.notify_url
    mediaRefreshUrl.value = res.media_refresh_url
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to load settings'
  } finally {
    loading.value = false
  }
}

async function runAction(
  key: string,
  url: string,
  body?: Record<string, unknown>,
  msg?: string,
) {
  busy.value = key
  try {
    await apiPostJson(url, body)
    if (msg) toast.add({ title: msg, color: 'success' })
    await loadSettings()
  } catch (err) {
    showError(err, 'Request failed')
  } finally {
    busy.value = ''
  }
}

async function runJsonTask(taskName: string) {
  busy.value = `task:${taskName}`
  try {
    await apiPostJson(`/api/settings/tasks/${encodeURIComponent(taskName)}/run`)
    toast.add({ title: `Ran ${taskName}`, color: 'success' })
    await loadSettings()
  } catch (err) {
    showError(err, 'Request failed')
  } finally {
    busy.value = ''
  }
}

async function uploadCookie() {
  if (!cookieFile.value) return
  busy.value = 'cookie-upload'
  try {
    const res = await apiPostForm<{ ytm_connected?: boolean }>('/api/settings/cookie', { cookie: cookieFile.value })
    toast.add({
      title: res.ytm_connected ? 'Cookie uploaded & YouTube Music connected' : 'Cookie uploaded',
      color: 'success',
    })
    cookieFile.value = null
    await loadSettings()
  } catch (err) {
    showError(err, 'Request failed')
  } finally {
    busy.value = ''
  }
}

watch(ytmMode, () => {
  ytmAuthFile.value = null
})

watch(showYtmForm, (open) => {
  if (!open) {
    ytmAuthFile.value = null
  }
})

async function saveYtmAuth() {
  if (ytmMode.value === 'headers' && !ytmHeadersRaw.value.trim()) return
  if (ytmMode.value === 'file' && !ytmAuthFile.value) return
  busy.value = 'ytm-auth'
  try {
    if (ytmMode.value === 'headers') {
      await apiPostJson('/api/settings/ytm', { headers_raw: ytmHeadersRaw.value })
    } else if (ytmAuthFile.value) {
      await apiPostForm('/api/settings/ytm', { auth_file: ytmAuthFile.value })
    }
    ytmHeadersRaw.value = ''
    ytmAuthFile.value = null
    showYtmForm.value = false
    toast.add({ title: 'YouTube Music connected', color: 'success' })
    await loadSettings()
  } catch (err) {
    showError(err, 'Failed to update YouTube Music auth')
  } finally {
    busy.value = ''
  }
}

async function useSavedCookieForYtm() {
  busy.value = 'ytm-auth'
  try {
    await apiPostJson('/api/settings/ytm', { use_saved_cookie: true })
    showYtmForm.value = false
    toast.add({ title: 'YouTube Music connected from saved cookies.txt', color: 'success' })
    await loadSettings()
  } catch (err) {
    showError(err, 'Failed to connect YouTube Music from cookies.txt')
  } finally {
    busy.value = ''
  }
}

async function saveCredentials() {
  const trimmedUsername = accountUsername.value.trim()
  if (!trimmedUsername) {
    toast.add({ title: 'Username is required', color: 'error' })
    return
  }
  if (!currentPassword.value) {
    toast.add({ title: 'Current password is required', color: 'error' })
    return
  }
  if (!newPassword.value.trim()) {
    toast.add({ title: 'Password is required', color: 'error' })
    return
  }
  if (newPassword.value !== confirmPassword.value) {
    toast.add({ title: 'Passwords do not match', color: 'error' })
    return
  }
  busy.value = 'credentials'
  try {
    await apiPostJson('/api/auth/credentials', {
      username: trimmedUsername,
      current_password: currentPassword.value,
      password: newPassword.value,
      password_confirmation: confirmPassword.value,
    })
    currentPassword.value = ''
    newPassword.value = ''
    confirmPassword.value = ''
    toast.add({ title: 'Credentials updated', color: 'success' })
    await loadSettings()
  } catch (err) {
    showError(err, 'Failed to update credentials')
  } finally {
    busy.value = ''
  }
}

function copyWithTextarea(text: string): boolean {
  const textarea = document.createElement('textarea')
  textarea.value = text
  textarea.setAttribute('readonly', '')
  textarea.style.position = 'fixed'
  textarea.style.left = '-9999px'
  document.body.appendChild(textarea)
  textarea.select()
  try {
    return document.execCommand('copy')
  } finally {
    document.body.removeChild(textarea)
  }
}

async function copyApiKey() {
  const key = data.value?.api_key
  if (!key) return
  try {
    if (navigator.clipboard?.writeText) {
      try {
        await navigator.clipboard.writeText(key)
        toast.add({ title: 'API key copied', color: 'success' })
        return
      } catch {
        // Fall back to execCommand when clipboard API is blocked on non-HTTPS origins
      }
    }
    if (!copyWithTextarea(key)) {
      throw new Error('Failed to copy API key')
    }
    toast.add({ title: 'API key copied', color: 'success' })
  } catch (err) {
    showError(err, 'Failed to copy API key')
  }
}

async function resetApiKey() {
  busy.value = 'api-key-reset'
  try {
    const res = await apiPostJson<{ api_key: string }>('/api/auth/api-key/reset')
    if (data.value) {
      data.value = { ...data.value, api_key: res.api_key }
    }
    confirmResetKey.value = false
    toast.add({ title: 'API key regenerated', color: 'success' })
  } catch (err) {
    showError(err, 'Failed to regenerate API key')
  } finally {
    busy.value = ''
  }
}

onMounted(loadSettings)
</script>

<template>
  <UDashboardPanel id="settings">
    <template #header>
      <UDashboardNavbar title="Settings" :ui="{ right: 'gap-3' }" />

      <UDashboardToolbar>
        <UNavigationMenu
          :items="settingsNav"
          highlight
          class="-mx-1 flex-1"
        />
      </UDashboardToolbar>
    </template>

    <template #body>
      <div class="flex flex-col gap-6 max-w-3xl w-full mx-auto py-2">
        <UAlert v-if="error" color="error" variant="subtle" :description="error" />

        <div v-if="loading && !data" class="flex flex-col gap-4">
          <UCard v-for="n in 2" :key="n">
            <template #header>
              <USkeleton class="h-4 w-36" />
            </template>
            <div class="space-y-3">
              <USkeleton class="h-9 w-full" />
              <USkeleton class="h-9 w-2/3" />
            </div>
          </UCard>
        </div>

        <template v-else-if="data">
          <!-- General -->
          <template v-if="activeSection === 'general'">
            <div>
              <h2 class="text-base font-semibold text-highlighted">Audio &amp; Downloads</h2>
              <p class="text-sm text-muted">
                Configure audio format, bitrate, filename sanitization, chart region, and trash retention.
              </p>
            </div>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Audio &amp; Downloads</span>
              </template>

              <div class="divide-y divide-default">
                <div
                  v-for="group in spotdlGroups"
                  :key="group.title"
                  class="py-3.5 first:pt-0 last:pb-0 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                >
                  <span class="text-sm font-medium text-highlighted">{{ group.title }}</span>
                  <UFieldGroup class="flex-wrap">
                    <UButton
                      v-for="choice in group.choices"
                      :key="`${choice.name}:${choice.value}`"
                      size="sm"
                      :color="choice.selected ? 'primary' : 'neutral'"
                      :variant="choice.selected ? 'solid' : 'outline'"
                      :disabled="choice.disabled || !data.config_writable || busy !== ''"
                      @click="
                        runAction(
                          `choice:${choice.name}:${choice.value}`,
                          '/api/settings',
                          { name: choice.name, value: choice.value },
                          'Setting saved',
                        )
                      "
                    >
                      {{ choice.label }}
                    </UButton>
                  </UFieldGroup>
                </div>
              </div>
            </UCard>

            <UCard v-if="recycleGroup">
              <template #header>
                <span class="font-medium text-sm">Recycle bin retention</span>
              </template>

              <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p class="text-sm font-medium text-highlighted">{{ recycleGroup.title }}</p>
                  <p class="text-xs text-muted">Soft-deleted tracks remain recoverable until purged.</p>
                </div>
                <UFieldGroup class="flex-wrap">
                  <UButton
                    v-for="choice in recycleGroup.choices"
                    :key="choice.value"
                    size="sm"
                    :color="choice.selected ? 'primary' : 'neutral'"
                    :variant="choice.selected ? 'solid' : 'outline'"
                    :disabled="choice.disabled || !data.config_writable || busy !== ''"
                    @click="
                      runAction(
                        `recycle:${choice.value}`,
                        '/api/settings',
                        { name: 'recycle_days', value: choice.value },
                        'Retention saved',
                      )
                    "
                  >
                    {{ choice.label }}
                  </UButton>
                </UFieldGroup>
              </div>
            </UCard>
          </template>

          <!-- Connections -->
          <template v-else-if="activeSection === 'connections'">
            <div>
              <h2 class="text-base font-semibold text-highlighted">Connections &amp; Webhooks</h2>
              <p class="text-sm text-muted">
                Manage YouTube Music credentials, Premium cookies, failure webhooks, and media server refreshes.
              </p>
            </div>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">YouTube Music &amp; Cookies</span>
              </template>

              <div class="flex flex-col gap-3">
                <UAlert
                  v-if="data.auth_error"
                  color="error"
                  variant="subtle"
                  :description="data.auth_error"
                />
                <UAlert
                  v-for="gap in data.gaps"
                  :key="gap"
                  color="warning"
                  variant="subtle"
                  :description="gap"
                />
                <UAlert
                  v-for="warn in data.warnings"
                  :key="warn"
                  color="warning"
                  variant="subtle"
                  :description="warn"
                />
                <UAlert
                  v-if="data.backoff_line"
                  color="warning"
                  variant="subtle"
                  :description="data.backoff_line"
                />

                <p class="text-sm text-muted">{{ data.cookie_line }}</p>

                <div class="text-xs text-muted leading-relaxed space-y-1">
                  <p>
                    Upload a Netscape <code>cookies.txt</code> exported while signed in to <code>music.youtube.com</code> to connect both YouTube Music and Premium downloads.
                  </p>
                  <p>
                    Tip: export from a fresh incognito window and close it so cookies last longer.
                  </p>
                </div>

                <form class="flex flex-col gap-2" @submit.prevent="uploadCookie">
                  <UFileUpload
                    v-model="cookieFile"
                    variant="area"
                    layout="list"
                    size="md"
                    color="neutral"
                    accept=".txt,text/plain"
                    label="Select cookies.txt"
                    description="Drop file here or click to browse"
                    class="w-full"
                    :disabled="!data.config_writable"
                  />
                  <div class="flex flex-wrap items-center gap-2">
                    <UButton
                      type="submit"
                      size="sm"
                      color="primary"
                      variant="solid"
                      :disabled="!cookieFile || !data.config_writable"
                      :loading="busy === 'cookie-upload'"
                    >
                      Upload cookie
                    </UButton>
                    <UButton
                      type="button"
                      size="sm"
                      color="neutral"
                      variant="outline"
                      :loading="busy === 'cookie-check'"
                      @click="runAction('cookie-check', '/api/settings/cookie/check', undefined, 'Cookie checked')"
                    >
                      Check cookie now
                    </UButton>
                    <UButton
                      v-if="data.cookie_line !== 'Cookie file missing'"
                      type="button"
                      size="sm"
                      color="neutral"
                      variant="outline"
                      :loading="busy === 'ytm-auth'"
                      :disabled="busy !== '' && busy !== 'ytm-auth'"
                      @click="useSavedCookieForYtm"
                    >
                      Reconnect YTM from cookie
                    </UButton>
                  </div>
                </form>

                <div class="border-t border-default pt-3 flex flex-col gap-3">
                  <div>
                    <UButton
                      type="button"
                      size="sm"
                      color="neutral"
                      variant="outline"
                      :aria-expanded="showYtmForm"
                      @click="showYtmForm = !showYtmForm"
                    >
                      Advanced: manual YouTube Music auth
                    </UButton>
                  </div>

                  <form
                    v-if="showYtmForm"
                    class="flex flex-col gap-3"
                    @submit.prevent="saveYtmAuth"
                  >
                    <UFieldGroup>
                      <UButton
                        type="button"
                        size="sm"
                        :color="ytmMode === 'headers' ? 'primary' : 'neutral'"
                        :variant="ytmMode === 'headers' ? 'solid' : 'outline'"
                        @click="ytmMode = 'headers'"
                      >
                        Paste headers
                      </UButton>
                      <UButton
                        type="button"
                        size="sm"
                        :color="ytmMode === 'file' ? 'primary' : 'neutral'"
                        :variant="ytmMode === 'file' ? 'solid' : 'outline'"
                        @click="ytmMode = 'file'"
                      >
                        Upload browser.json
                      </UButton>
                    </UFieldGroup>

                    <div v-if="ytmMode === 'headers'" class="flex flex-col gap-2">
                      <p class="text-xs text-muted leading-relaxed">
                        Open music.youtube.com, open DevTools -&gt; Network tab, and click any <code>/browse</code> request while signed in.
                        Copy the Request Headers containing <code>cookie</code>, <code>authorization</code>, and <code>x-goog-authuser</code>.
                      </p>
                      <UTextarea
                        v-model="ytmHeadersRaw"
                        :rows="5"
                        placeholder="accept: */*&#10;authorization: SAPISIDHASH ...&#10;cookie: ...&#10;x-goog-authuser: 0"
                        class="w-full text-xs"
                      />
                    </div>

                    <div v-else class="flex flex-col gap-2">
                      <UFileUpload
                        v-model="ytmAuthFile"
                        variant="area"
                        layout="list"
                        size="md"
                        color="neutral"
                        accept=".json,application/json"
                        label="Select browser.json"
                        description="Drop file here or click to browse"
                        class="w-full"
                      />
                    </div>

                    <div class="flex flex-wrap items-center gap-2">
                      <UButton
                        type="submit"
                        size="sm"
                        color="primary"
                        variant="solid"
                        :loading="busy === 'ytm-auth'"
                        :disabled="
                          (ytmMode === 'headers' ? !ytmHeadersRaw.trim() : !ytmAuthFile) ||
                          (busy !== '' && busy !== 'ytm-auth')
                        "
                      >
                        Save YouTube Music auth
                      </UButton>
                      <UButton
                        type="button"
                        size="sm"
                        color="neutral"
                        variant="ghost"
                        :disabled="busy === 'ytm-auth'"
                        @click="showYtmForm = false"
                      >
                        Cancel
                      </UButton>
                    </div>
                  </form>
                </div>
              </div>
            </UCard>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Webhooks &amp; Media Server</span>
              </template>

              <form
                class="flex flex-col gap-3"
                @submit.prevent="
                  runAction(
                    'integrations',
                    '/api/settings/integrations',
                    { notify_url: notifyUrl, media_refresh_url: mediaRefreshUrl },
                    'Integrations saved',
                  )
                "
              >
                <UFormField label="Notify webhook URL" description="Receives download failure alerts (Discord, ntfy, Gotify, generic JSON).">
                  <UInput v-model="notifyUrl" placeholder="https://..." class="w-full" />
                </UFormField>
                <UFormField label="Media server refresh URL" description="Triggered via GET after each successful download.">
                  <UInput v-model="mediaRefreshUrl" placeholder="https://..." class="w-full" />
                </UFormField>
                <div>
                  <UButton
                    type="submit"
                    size="md"
                    color="primary"
                    variant="solid"
                    :disabled="!data.config_writable"
                    :loading="busy === 'integrations'"
                  >
                    Save integrations
                  </UButton>
                </div>
              </form>
            </UCard>
          </template>

          <!-- System -->
          <template v-else-if="activeSection === 'system'">
            <div>
              <h2 class="text-base font-semibold text-highlighted">System &amp; Maintenance</h2>
              <p class="text-sm text-muted">
                Inspect health checks, trigger backups or package update checks, and run scheduled jobs.
              </p>
            </div>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Health &amp; Diagnostics</span>
              </template>

              <div class="flex flex-col gap-3">
                <div v-if="data.health_checks.length > 0" class="flex flex-col gap-2">
                  <UAlert
                    v-for="([level, msg], idx) in data.health_checks"
                    :key="idx"
                    :color="healthColor(level)"
                    variant="subtle"
                    :description="msg"
                  />
                </div>
                <p v-else class="text-xs text-muted">No health warnings reported.</p>
              </div>
            </UCard>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Backups &amp; Updates</span>
              </template>

              <div class="flex flex-col gap-3">
                <p class="text-xs text-muted tabular-nums">
                  Last backup: {{ data.last_backup ?? 'Never' }}
                </p>

                <div class="flex flex-wrap items-center gap-2">
                  <UButton
                    size="sm"
                    color="neutral"
                    variant="outline"
                    :loading="busy === 'backup'"
                    @click="runAction('backup', '/api/settings/backup', undefined, 'Backup created')"
                  >
                    Run backup now
                  </UButton>
                  <UButton
                    size="sm"
                    color="neutral"
                    variant="outline"
                    :loading="busy === 'updates'"
                    @click="runAction('updates', '/api/settings/check-updates', undefined, 'Checked for updates')"
                  >
                    Check yt-dlp updates
                  </UButton>
                </div>
              </div>
            </UCard>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Scheduled tasks</span>
              </template>

              <p v-if="data.tasks.length === 0" class="text-xs text-muted">
                No scheduled tasks recorded.
              </p>
              <div v-else class="divide-y divide-default">
                <div
                  v-for="task in data.tasks"
                  :key="task.name"
                  class="py-2.5 first:pt-0 last:pb-0 flex items-center justify-between gap-2"
                >
                  <div>
                    <p class="text-sm font-medium">{{ task.name }}</p>
                    <p class="text-xs text-muted tabular-nums">
                      Every {{ task.interval_hours }}h · Last run: {{ task.last_run ?? 'Never' }}
                    </p>
                  </div>
                  <UButton
                    size="sm"
                    color="neutral"
                    variant="outline"
                    :loading="busy === `task:${task.name}`"
                    @click="runJsonTask(task.name)"
                  >
                    Run now
                  </UButton>
                </div>
              </div>
            </UCard>
          </template>

          <!-- Security -->
          <template v-else>
            <div>
              <h2 class="text-base font-semibold text-highlighted">Security &amp; API</h2>
              <p class="text-sm text-muted">
                Update your admin password or manage the API key used by external clients.
              </p>
            </div>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Credentials</span>
              </template>

              <form class="flex flex-col gap-3" @submit.prevent="saveCredentials">
                <UFormField label="Username">
                  <UInput
                    v-model="accountUsername"
                    name="username"
                    autocomplete="username"
                    required
                    class="w-full"
                  />
                </UFormField>
                <UFormField label="Current password">
                  <UInput
                    v-model="currentPassword"
                    name="current_password"
                    type="password"
                    autocomplete="current-password"
                    required
                    class="w-full"
                  />
                </UFormField>
                <UFormField label="New password">
                  <UInput
                    v-model="newPassword"
                    name="new_password"
                    type="password"
                    autocomplete="new-password"
                    required
                    class="w-full"
                  />
                </UFormField>
                <UFormField label="Confirm password">
                  <UInput
                    v-model="confirmPassword"
                    name="password_confirmation"
                    type="password"
                    autocomplete="new-password"
                    required
                    class="w-full"
                  />
                </UFormField>
                <div>
                  <UButton
                    type="submit"
                    size="md"
                    color="primary"
                    variant="solid"
                    :disabled="busy !== '' && busy !== 'credentials'"
                    :loading="busy === 'credentials'"
                  >
                    Save credentials
                  </UButton>
                </div>
              </form>
            </UCard>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">API Access</span>
              </template>

              <div class="flex flex-col gap-3">
                <UFormField label="API Key">
                  <div class="flex flex-wrap items-center gap-2">
                    <UInput
                      :model-value="data.api_key"
                      :type="showApiKey ? 'text' : 'password'"
                      readonly
                      class="flex-1"
                      @focus="($event.target as HTMLInputElement)?.select()"
                    />
                    <UButton
                      type="button"
                      size="md"
                      color="neutral"
                      variant="outline"
                      :icon="showApiKey ? 'i-material-symbols:visibility-off-outline-rounded' : 'i-material-symbols:visibility-outline-rounded'"
                      :aria-label="showApiKey ? 'Hide API key' : 'Show API key'"
                      @click="showApiKey = !showApiKey"
                    />
                    <UButton
                      type="button"
                      size="md"
                      color="neutral"
                      variant="outline"
                      icon="i-material-symbols:content-copy-rounded"
                      @click="copyApiKey"
                    >
                      Copy
                    </UButton>
                    <UButton
                      v-if="!confirmResetKey"
                      type="button"
                      size="md"
                      color="error"
                      variant="outline"
                      icon="i-material-symbols:refresh-rounded"
                      :disabled="busy !== ''"
                      @click="confirmResetKey = true"
                    >
                      Regenerate
                    </UButton>
                  </div>
                </UFormField>

                <div v-if="confirmResetKey" class="flex flex-wrap items-center gap-2">
                  <span class="text-xs text-muted">
                    Regenerate API key? Existing external clients will stop working.
                  </span>
                  <UButton
                    type="button"
                    size="sm"
                    color="error"
                    variant="solid"
                    :loading="busy === 'api-key-reset'"
                    @click="resetApiKey"
                  >
                    Confirm regenerate
                  </UButton>
                  <UButton
                    type="button"
                    size="sm"
                    color="neutral"
                    variant="ghost"
                    :disabled="busy === 'api-key-reset'"
                    @click="confirmResetKey = false"
                  >
                    Cancel
                  </UButton>
                </div>

                <p class="text-xs text-muted">
                  Use header X-Api-Key, Authorization: Bearer, or query ?apikey= to connect external apps.
                </p>

                <div class="flex flex-wrap items-center gap-2">
                  <UButton
                    href="/docs"
                    target="_blank"
                    external
                    size="sm"
                    color="neutral"
                    variant="outline"
                  >
                    API Docs
                  </UButton>
                  <UButton
                    href="/openapi.json"
                    target="_blank"
                    external
                    size="sm"
                    color="neutral"
                    variant="outline"
                  >
                    OpenAPI JSON
                  </UButton>
                </div>
              </div>
            </UCard>
          </template>
        </template>
      </div>
    </template>
  </UDashboardPanel>
</template>
