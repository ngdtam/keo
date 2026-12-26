<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiGet, apiPostJson } from '../api'
import KeoLogo from '../components/KeoLogo.vue'

const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

onMounted(async () => {
  try {
    const status = await apiGet<{ needs_setup: boolean; ytm_configured: boolean }>('/api/auth/status')
    if (status.needs_setup) {
      await router.replace('/setup')
    }
  } catch {
    // ignore status check errors on login page
  }
})

async function onSubmit() {
  error.value = ''
  loading.value = true
  try {
    await apiPostJson('/api/auth/login', {
      username: username.value,
      password: password.value,
      remember: true,
    })
    await router.push('/')
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Sign in failed'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="min-h-screen flex flex-col items-center justify-center px-4">
    <div class="w-full max-w-[340px]">
      <div class="flex flex-col items-center text-center mb-6">
        <h1 class="flex items-center justify-center">
          <KeoLogo variant="lockup" :size="40" class="text-highlighted" />
        </h1>
        <p class="mt-2.5 text-sm text-muted">
          Please sign in to your account
        </p>
      </div>

      <form class="flex flex-col gap-3" @submit.prevent="onSubmit">
        <UInput
          v-model="username"
          name="username"
          aria-label="Username"
          autocomplete="username"
          placeholder="Username"
          icon="i-material-symbols:person-outline-rounded"
          variant="outline"
          size="xl"
          :ui="{ base: 'rounded-lg' }"
          required
          autofocus
          class="w-full"
        />
        <UInput
          v-model="password"
          name="password"
          type="password"
          aria-label="Password"
          autocomplete="current-password"
          placeholder="Password"
          icon="i-material-symbols:lock-outline"
          variant="outline"
          size="xl"
          :ui="{ base: 'rounded-lg' }"
          required
          class="w-full"
        />
        <UButton
          type="submit"
          color="primary"
          variant="solid"
          size="xl"
          icon="i-material-symbols:login-rounded"
          :loading="loading"
          block
          :ui="{ base: 'rounded-lg justify-center' }"
        >
          Sign in
        </UButton>
        <UAlert v-if="error" color="error" variant="soft" :description="error" />
      </form>

      <div class="mt-5 flex justify-center">
        <a
          href="https://keo-1.gitbook.io/keo-docs/security#resetting-your-password"
          target="_blank"
          rel="noreferrer"
          class="text-sm text-muted underline underline-offset-4 hover:text-default transition-colors"
        >
          Forgot password?
        </a>
      </div>
    </div>
  </div>
</template>
