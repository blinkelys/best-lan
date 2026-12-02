
<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'

const router = useRouter()

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

const handleLogin = async () => {
  if (loading.value) return

  loading.value = true
  error.value = ''

  try {
    await api.post('/auth/login', {
      username: username.value,
      password: password.value,
    })

    const redirect = router.currentRoute.value.query.redirect

    // Only follow same-site paths. Blocks "//evil.com", "/\\evil.com" and
    // absolute URLs being used as an open redirect after login.
    const safeRedirect =
      typeof redirect === 'string' &&
      redirect.startsWith('/') &&
      !redirect.startsWith('//') &&
      !redirect.includes('\\')
        ? redirect
        : '/dashboard'

    await router.push(safeRedirect)
  } catch (err: any) {
    error.value =
      err.response?.data?.message ||
      'Unable to connect to the server. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main
    class="min-h-screen bg-yellow-400 flex items-center justify-center px-4 py-12"
  >
    <div class="w-full max-w-md">
      <div class="bg-white rounded-2xl p-8 sm:p-10 shadow-xl">

        <!-- Header -->
        <div class="mb-8">
          <h1 class="text-3xl font-extrabold tracking-tight text-black">
            Welcome back.
          </h1>

          <p class="mt-2 text-sm text-gray-500">
            Sign in to continue to your account.
          </p>
        </div>

        <!-- Error -->
        <div
          v-if="error"
          class="mb-5 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
          role="alert"
        >
          {{ error }}
        </div>

        <!-- Form -->
        <form @submit.prevent="handleLogin" class="space-y-5">

          <!-- Username -->
          <div>
            <label
              for="username"
              class="block text-sm font-semibold text-black mb-2"
            >
              Username
            </label>

            <input
              id="username"
              v-model="username"
              type="text"
              placeholder="Enter your username"
              autocomplete="username"
              required
              :disabled="loading"
              class="w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30 disabled:opacity-60"
            />
          </div>

          <!-- Password -->
          <div>
            <label
              for="password"
              class="block text-sm font-semibold text-black mb-2"
            >
              Password
            </label>

            <input
              id="password"
              v-model="password"
              type="password"
              placeholder="Enter your password"
              autocomplete="current-password"
              required
              :disabled="loading"
              class="w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30 disabled:opacity-60"
            />
          </div>

          <!-- Submit -->
          <button
            type="submit"
            :disabled="loading"
            class="w-full rounded-lg bg-yellow-400 py-3.5 text-sm font-bold text-black transition hover:bg-yellow-500 active:scale-[0.98] focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {{ loading ? 'Signing in...' : 'Sign in' }}
          </button>

        </form>
      </div>
    </div>
  </main>
</template>
