<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { apiGet, apiPostForm, apiPostJson } from '../api'
import StatusDot, { type StatusTone } from '../components/StatusDot.vue'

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

interface SettingsResponse {
  auth_error: string
  gaps: string[]
  cookie_line: string
  backoff_line: string
  notify_url: string
  media_refresh_url: string
  output_template: string
  default_output_template: string
  warnings: string[]
  groups: SettingGroup[]
  error: string | null
  recycle_days: number
  config_writable: boolean
  username: string
  api_key: string
}

type SettingsSection = 'general' | 'connections' | 'security'

const route = useRoute()
const toast = useToast()

const activeSection = computed<SettingsSection>(() => {
  const sec = route.meta.section
  if (sec === 'connections' || sec === 'security') return sec
  return 'general'
})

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

interface ListenerRow {
  id: number
  username: string
  display_name: string
  is_admin_listener: boolean
  created_at: string
  disabled_at: string | null
}

const listeners = ref<ListenerRow[]>([])
const newListenerUsername = ref('')
const newListenerDisplayName = ref('')
const newListenerPassword = ref('')
const resetListenerTarget = ref<ListenerRow | null>(null)
const resetListenerPassword = ref('')
const resetListenerOpen = ref(false)

const cookieFile = ref<File | null>(null)
const showYtmForm = ref(false)
const ytmMode = ref<'headers' | 'file'>('headers')
const ytmHeadersRaw = ref('')
const ytmAuthFile = ref<File | null>(null)
const notifyUrl = ref('')
const mediaRefreshUrl = ref('')
const outputTemplate = ref('')

const spotdlGroups = computed(() =>
  (data.value?.groups ?? []).filter((g) => g.choices[0]?.name !== 'recycle_days'),
)
const recycleGroup = computed(() =>
  (data.value?.groups ?? []).find((g) => g.choices[0]?.name === 'recycle_days'),
)

function isVbrBitrateChoice(choice: SettingChoice): boolean {
  return choice.name === 'bitrate' && /^[0-9]$/.test(choice.value)
}

function isOffChoice(choice: SettingChoice): boolean {
  return choice.value === 'false' || choice.label.trim().toLowerCase() === 'off'
}

function cookieStatusTone(line: string): StatusTone {
  if (line === 'Premium' || line === 'Cookie file found') return 'success'
  if (line === 'Cookies expired' || line === 'Cookie check failed') return 'error'
  if (line === 'Cookie file missing' || line === 'Account is not Premium') return 'warning'
  return 'neutral'
}

const settingHelp: Record<string, string> = {
  format: 'Audio format for saved tracks. Opus and M4A need a YouTube Premium cookie for higher quality.',
  bitrate: 'Target audio bitrate. Auto picks the best stream; Disable keeps the original YouTube stream without re-encoding.',
  restrict: 'Limits characters in saved file names. Strict uses ASCII only, which avoids problems on Windows and NAS drives.',
  sponsor_block: 'Cuts non-music parts like intros, outros, and sponsor reads using SponsorBlock.',
  generate_lrc: 'Saves a matching .lrc lyrics file from LRCLIB next to each downloaded track.',
  skip_album_art: 'Leaves cover art out of the audio file tags to save disk space.',
  replay_gain: 'Writes loudness tags so music players keep volume steady across tracks and albums.',
  charts_country: 'Country used on the Charts page. Global shows worldwide YouTube Music charts.',
  output_template: 'Folder and file path layout inside your music folder. Use Preview rename to check before moving existing files.',
  recycle_days: 'Days deleted tracks stay in Trash before automatic cleanup. Pick Never to keep them until you empty Trash.',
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
    outputTemplate.value = res.output_template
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

async function saveOutputTemplate() {
  const value = outputTemplate.value.trim()
  if (!value) return
  await runAction(
    'output_template',
    '/api/settings',
    { name: 'output_template', value },
    'Output template saved',
  )
}

async function resetOutputTemplate() {
  if (!data.value?.default_output_template) return
  outputTemplate.value = data.value.default_output_template
  await saveOutputTemplate()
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

async function loadListeners() {
  try {
    const res = await apiGet<{ listeners: ListenerRow[] }>('/api/admin/listeners')
    listeners.value = res.listeners
  } catch {
    listeners.value = []
  }
}

async function createListener() {
  const username = newListenerUsername.value.trim()
  const password = newListenerPassword.value
  if (!username || !password) {
    toast.add({ title: 'Username and password are required', color: 'error' })
    return
  }
  busy.value = 'listener-create'
  try {
    await apiPostJson('/api/admin/listeners', {
      username,
      password,
      display_name: newListenerDisplayName.value.trim(),
    })
    newListenerUsername.value = ''
    newListenerDisplayName.value = ''
    newListenerPassword.value = ''
    await loadListeners()
    toast.add({ title: 'Listener created', color: 'success' })
  } catch (err) {
    showError(err, 'Failed to create listener')
  } finally {
    busy.value = ''
  }
}

async function toggleListenerDisabled(listener: ListenerRow) {
  const nextDisabled = !listener.disabled_at
  busy.value = `listener-disable-${listener.id}`
  try {
    await apiPostJson(`/api/admin/listeners/${listener.id}/disable`, { disabled: nextDisabled })
    await loadListeners()
    toast.add({
      title: nextDisabled ? 'Listener disabled' : 'Listener enabled',
      color: 'success',
    })
  } catch (err) {
    showError(err, 'Failed to update listener')
  } finally {
    busy.value = ''
  }
}

function openResetListenerPassword(listener: ListenerRow) {
  resetListenerTarget.value = listener
  resetListenerPassword.value = ''
  resetListenerOpen.value = true
}

async function submitResetListenerPassword() {
  const target = resetListenerTarget.value
  if (!target || !resetListenerPassword.value) return
  busy.value = `listener-reset-${target.id}`
  try {
    await apiPostJson(`/api/admin/listeners/${target.id}/reset-password`, {
      password: resetListenerPassword.value,
    })
    resetListenerOpen.value = false
    resetListenerPassword.value = ''
    toast.add({ title: 'Listener password reset', color: 'success' })
  } catch (err) {
    showError(err, 'Failed to reset listener password')
  } finally {
    busy.value = ''
  }
}

watch(activeSection, (sec) => {
  if (sec === 'security') void loadListeners()
})

onMounted(() => {
  void loadSettings()
  if (activeSection.value === 'security') void loadListeners()
})
</script>

<template>
  <UDashboardPanel id="settings">
    <template #header>
      <UDashboardNavbar title="Settings" :ui="{ right: 'gap-3' }" />
    </template>

    <template #body>
      <div class="flex flex-col gap-6 max-w-3xl w-full mx-auto py-2">
        <UAlert v-if="error" color="error" variant="soft" :description="error" />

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
                <span class="font-medium text-sm">Quality &amp; region</span>
              </template>

              <div class="divide-y divide-default">
                <div
                  v-for="group in spotdlGroups"
                  :key="group.title"
                  class="py-3.5 first:pt-0 last:pb-0 flex flex-col gap-3"
                  :class="group.choices[0]?.name === 'bitrate' ? '' : 'sm:flex-row sm:items-center justify-between'"
                >
                  <UTooltip
                    v-if="settingHelp[group.choices[0]?.name ?? '']"
                    :text="settingHelp[group.choices[0]?.name ?? '']"
                  >
                    <span
                      tabindex="0"
                      class="text-sm font-medium text-highlighted cursor-help underline decoration-dotted decoration-muted/60 underline-offset-4 self-start sm:self-auto"
                    >
                      {{ group.title }}
                    </span>
                  </UTooltip>
                  <span v-else class="text-sm font-medium text-highlighted">{{ group.title }}</span>
                  <div v-if="group.choices[0]?.name === 'bitrate'" class="flex flex-col gap-3">
                    <div class="flex flex-col gap-1.5">
                      <span class="text-xs font-medium text-muted">Presets</span>
                      <div class="flex flex-wrap gap-1.5">
                        <UButton
                          v-for="choice in group.choices.filter((c) => !isVbrBitrateChoice(c))"
                          :key="`${choice.name}:${choice.value}`"
                          size="sm"
                          class="px-2.5"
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
                      </div>
                    </div>
                    <div class="flex flex-col gap-1.5">
                      <div class="flex flex-wrap items-baseline gap-x-2 gap-y-0.5">
                        <span class="text-xs font-medium text-muted">VBR level (0–9)</span>
                        <span class="text-xs text-dimmed">0 = highest quality, 9 = smallest</span>
                      </div>
                      <UFieldGroup class="flex-wrap">
                        <UButton
                          v-for="choice in group.choices.filter(isVbrBitrateChoice)"
                          :key="`${choice.name}:${choice.value}`"
                          size="md"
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
                  <UFieldGroup v-else class="flex-wrap">
                    <UButton
                      v-for="choice in group.choices"
                      :key="`${choice.name}:${choice.value}`"
                      size="md"
                      :color="choice.selected ? (isOffChoice(choice) ? 'neutral' : 'primary') : 'neutral'"
                      :variant="choice.selected ? (isOffChoice(choice) ? 'subtle' : 'solid') : 'outline'"
                      :class="choice.selected && isOffChoice(choice) ? 'bg-stone-200/80 dark:bg-stone-700/80 text-highlighted font-medium' : ''"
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

            <UCard>
              <template #header>
                <span class="font-medium text-sm">File naming</span>
              </template>

              <form class="flex flex-col gap-3" @submit.prevent="saveOutputTemplate">
                <UFormField
                  help="Tokens: {album-artist}, {album}, {artist}, {artists}, {track-number}, {disc-number}, {title}, {output-ext}"
                >
                  <template #label>
                    <UTooltip :text="settingHelp.output_template">
                      <span
                        tabindex="0"
                        class="cursor-help underline decoration-dotted decoration-muted/60 underline-offset-4"
                      >
                        Output template
                      </span>
                    </UTooltip>
                  </template>
                  <UInput
                    v-model="outputTemplate"
                    placeholder="{album-artist}/{album}/{track-number} - {title}.{output-ext}"
                    :disabled="!data.config_writable || busy !== ''"
                    class="w-full"
                  />
                </UFormField>

                <div class="flex flex-wrap items-center gap-2">
                  <UButton
                    type="submit"
                    size="md"
                    color="primary"
                    :loading="busy === 'output_template'"
                    :disabled="!data.config_writable || busy !== '' || !outputTemplate.trim() || outputTemplate.trim() === data.output_template"
                  >
                    Save
                  </UButton>
                  <UButton
                    type="button"
                    size="md"
                    color="neutral"
                    variant="outline"
                    :disabled="!data.config_writable || busy !== '' || data.output_template === data.default_output_template"
                    @click="resetOutputTemplate"
                  >
                    Reset default
                  </UButton>
                  <UButton
                    to="/library/organize/preview"
                    size="md"
                    color="neutral"
                    variant="ghost"
                  >
                    Preview rename
                  </UButton>
                </div>
              </form>
            </UCard>

            <UCard v-if="recycleGroup">
              <template #header>
                <span class="font-medium text-sm">Recycle bin retention</span>
              </template>

              <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <UTooltip :text="settingHelp.recycle_days">
                    <span
                      tabindex="0"
                      class="inline-block text-sm font-medium text-highlighted cursor-help underline decoration-dotted decoration-muted/60 underline-offset-4"
                    >
                      {{ recycleGroup.title }}
                    </span>
                  </UTooltip>
                  <p class="text-xs text-muted">Deleted tracks can be restored until cleanup runs.</p>
                </div>
                <UFieldGroup class="flex-wrap">
                  <UButton
                    v-for="choice in recycleGroup.choices"
                    :key="choice.value"
                    size="md"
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
                  variant="soft"
                  :description="data.auth_error"
                />
                <UAlert
                  v-for="gap in data.gaps"
                  :key="gap"
                  color="warning"
                  variant="soft"
                  :description="gap"
                />
                <UAlert
                  v-for="warn in data.warnings"
                  :key="warn"
                  color="warning"
                  variant="soft"
                  :description="warn"
                />
                <UAlert
                  v-if="data.backoff_line"
                  color="warning"
                  variant="soft"
                  :description="data.backoff_line"
                />

                <div v-if="data.cookie_line === 'Premium'" class="flex flex-wrap items-center gap-2.5">
                  <StatusDot tone="success" label="Connected" />
                  <span class="inline-flex items-center gap-1 font-track text-[15px] leading-none tracking-tight text-highlighted" aria-label="YouTube Premium">
                    <svg viewBox="0 0 24 24" class="size-4 shrink-0 fill-[#FF0000]" aria-hidden="true">
                      <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.78 12 4.78 12 4.78s-5.93 0-7.64.46A2.75 2.75 0 0 0 2.42 7.2 28.6 28.6 0 0 0 1.96 12a28.6 28.6 0 0 0 .46 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.46 7.64.46 7.64.46s5.93 0 7.64-.46a2.75 2.75 0 0 0 1.94-1.95A28.6 28.6 0 0 0 22.04 12a28.6 28.6 0 0 0-.46-4.81ZM9.98 15.02V8.98L15.22 12l-5.24 3.02Z" />
                    </svg>
                    <span>Premium</span>
                  </span>
                </div>
                <StatusDot
                  v-else
                  :tone="cookieStatusTone(data.cookie_line)"
                  :label="data.cookie_line"
                />

                <div class="text-xs text-muted leading-relaxed space-y-1">
                  <p>
                    Upload a Netscape <code>cookies.txt</code> exported while signed in to <code>music.youtube.com</code> to connect both YouTube Music and
                    <span class="inline-flex items-center gap-1 align-middle font-track text-[13px] leading-none tracking-tight text-highlighted mx-0.5">
                      <svg viewBox="0 0 24 24" class="size-3.5 shrink-0 fill-[#FF0000]" aria-hidden="true">
                        <path d="M21.58 7.19a2.75 2.75 0 0 0-1.94-1.95C17.93 4.78 12 4.78 12 4.78s-5.93 0-7.64.46A2.75 2.75 0 0 0 2.42 7.2 28.6 28.6 0 0 0 1.96 12a28.6 28.6 0 0 0 .46 4.81 2.75 2.75 0 0 0 1.94 1.95c1.71.46 7.64.46 7.64.46s5.93 0 7.64-.46a2.75 2.75 0 0 0 1.94-1.95A28.6 28.6 0 0 0 22.04 12a28.6 28.6 0 0 0-.46-4.81ZM9.98 15.02V8.98L15.22 12l-5.24 3.02Z" />
                      </svg>
                      <span>Premium</span>
                    </span>
                    downloads.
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
                    size="lg"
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
                      size="md"
                      color="primary"
                      variant="solid"
                      :disabled="!cookieFile || !data.config_writable"
                      :loading="busy === 'cookie-upload'"
                    >
                      Upload cookie
                    </UButton>
                    <UButton
                      type="button"
                      size="md"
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
                      size="md"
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
                      size="md"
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
                        size="md"
                        :color="ytmMode === 'headers' ? 'primary' : 'neutral'"
                        :variant="ytmMode === 'headers' ? 'solid' : 'outline'"
                        @click="ytmMode = 'headers'"
                      >
                        Paste headers
                      </UButton>
                      <UButton
                        type="button"
                        size="md"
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
                        size="lg"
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
                        size="md"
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
                        size="md"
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
                    size="lg"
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
                    size="lg"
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
                      size="lg"
                      color="neutral"
                      variant="outline"
                      :icon="showApiKey ? 'i-material-symbols:visibility-off-outline-rounded' : 'i-material-symbols:visibility-outline-rounded'"
                      :aria-label="showApiKey ? 'Hide API key' : 'Show API key'"
                      @click="showApiKey = !showApiKey"
                    />
                    <UButton
                      type="button"
                      size="lg"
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
                      size="lg"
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
                    size="md"
                    color="error"
                    variant="solid"
                    :loading="busy === 'api-key-reset'"
                    @click="resetApiKey"
                  >
                    Confirm regenerate
                  </UButton>
                  <UButton
                    type="button"
                    size="md"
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
                    href="/openapi.json"
                    target="_blank"
                    external
                    size="md"
                    color="neutral"
                    variant="outline"
                  >
                    OpenAPI JSON
                  </UButton>
                </div>
              </div>
            </UCard>

            <UCard>
              <template #header>
                <span class="font-medium text-sm">Player listeners</span>
              </template>

              <div class="flex flex-col gap-4">
                <p class="text-xs text-muted">
                  Manage listener accounts for Kéo Player. Listeners can stream music and manage their own playlists, favorites, and history without manager access.
                </p>

                <form class="grid grid-cols-1 sm:grid-cols-3 gap-2.5" @submit.prevent="createListener">
                  <UInput
                    id="listener-username"
                    v-model="newListenerUsername"
                    name="listener-username"
                    placeholder="Username"
                    class="w-full"
                  />
                  <UInput
                    id="listener-display-name"
                    v-model="newListenerDisplayName"
                    name="listener-display-name"
                    placeholder="Display name (optional)"
                    class="w-full"
                  />
                  <UInput
                    id="listener-password"
                    v-model="newListenerPassword"
                    name="listener-password"
                    type="password"
                    placeholder="Password"
                    class="w-full"
                  />
                  <div class="sm:col-span-3 flex justify-end">
                    <UButton
                      type="submit"
                      color="primary"
                      variant="solid"
                      :loading="busy === 'listener-create'"
                      :disabled="busy !== '' && busy !== 'listener-create'"
                    >
                      Create listener
                    </UButton>
                  </div>
                </form>

                <div v-if="listeners.length" class="divide-y divide-default rounded-lg border border-default overflow-hidden">
                  <div
                    v-for="item in listeners"
                    :key="item.id"
                    class="flex flex-wrap items-center justify-between gap-2 px-3 py-2.5"
                  >
                    <div class="min-w-0">
                      <div class="flex items-center gap-2">
                        <span class="text-sm font-medium text-highlighted truncate">
                          {{ item.display_name || item.username }}
                        </span>
                        <UBadge v-if="item.is_admin_listener" color="primary" size="sm">Admin</UBadge>
                        <UBadge v-if="item.disabled_at" color="error" size="sm">Disabled</UBadge>
                      </div>
                      <p class="text-xs text-muted">{{ item.username }}</p>
                    </div>
                    <div class="flex items-center gap-1.5">
                      <UButton
                        size="sm"
                        color="neutral"
                        variant="outline"
                        @click="openResetListenerPassword(item)"
                      >
                        Reset password
                      </UButton>
                      <UButton
                        size="sm"
                        :color="item.disabled_at ? 'success' : 'error'"
                        variant="outline"
                        :loading="busy === `listener-disable-${item.id}`"
                        @click="toggleListenerDisabled(item)"
                      >
                        {{ item.disabled_at ? 'Enable' : 'Disable' }}
                      </UButton>
                    </div>
                  </div>
                </div>
                <p v-else class="text-xs text-muted">No listener accounts yet.</p>
              </div>
            </UCard>

            <UModal v-model:open="resetListenerOpen" title="Reset listener password">
              <template #body>
                <form class="space-y-4" @submit.prevent="submitResetListenerPassword">
                  <p class="text-sm text-muted">
                    Set a new password for "{{ resetListenerTarget?.username }}". Active sessions will be signed out.
                  </p>
                  <UFormField label="New password" name="reset-listener-password">
                    <UInput
                      id="reset-listener-password"
                      v-model="resetListenerPassword"
                      name="reset-listener-password"
                      type="password"
                      class="w-full"
                    />
                  </UFormField>
                  <div class="flex justify-end gap-2">
                    <UButton color="neutral" variant="ghost" @click="resetListenerOpen = false">Cancel</UButton>
                    <UButton type="submit" color="primary" variant="solid">Reset password</UButton>
                  </div>
                </form>
              </template>
            </UModal>
          </template>
        </template>
      </div>
    </template>
  </UDashboardPanel>
</template>
