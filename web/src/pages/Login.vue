
<script setup lang="ts">
import { ref } from 'vue'

const username = ref('')
const password = ref('')
const rememberMe = ref(false)

const handleLogin = () => {
  console.log('Login:', {
    username: username.value,
    password: password.value,
  })
}
</script>

<template>
  <main
    class="min-h-screen bg-yellow-400 flex items-center justify-center px-4 py-12"
  >
    <div class="w-full max-w-md">
      <!-- Login card -->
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
              class="w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30"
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
              class="w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30"
            />
          </div>

          <!-- Remember me -->
          <div class="flex items-center justify-between">
            <label class="flex items-center gap-2 text-sm text-gray-600">
              <input
                v-model="rememberMe"
                type="checkbox"
                class="h-4 w-4 rounded border-gray-300 accent-yellow-500"
              />
              Remember me
            </label>

            <a
              href="/forgot-password"
              class="text-sm font-semibold text-black hover:text-yellow-600 transition"
            >
              Forgot password?
            </a>
          </div>

          <!-- Submit -->
          <button
            type="submit"
            class="w-full rounded-lg bg-yellow-400 py-3.5 text-sm font-bold text-black transition hover:bg-yellow-500 active:scale-[0.98] focus:outline-none focus:ring-2 focus:ring-yellow-500 focus:ring-offset-2"
          >
            Sign in
          </button>
        </form>

        <!-- Footer -->
        <div class="mt-8 border-t border-gray-100 pt-6 text-center">
          <p class="text-sm text-gray-500">
            Don't have an account?
            <a
              href="/register"
              class="font-bold text-black hover:text-yellow-600 transition"
            >
              Create account
            </a>
          </p>
        </div>
      </div>

      <!-- Bottom text -->
      <p class="mt-6 text-center text-xs font-medium text-black/50">
        © {{ new Date().getFullYear() }} All rights reserved.
      </p>
    </div>
  </main>
</template>
