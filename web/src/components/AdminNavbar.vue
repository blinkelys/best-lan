
<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import type { BotStatus } from '../types'

const route = useRoute()
const router = useRouter()

const loggingOut = ref(false)
const logoutError = ref('')

const navigation = [
  { name: 'Overview', icon: '◫', path: '/dashboard' },
  { name: 'Commands', icon: '⌘', path: '/commands' },
  { name: 'Configuration', icon: '⚙', path: '/config' },
  { name: 'Users', icon: '☺', path: '/users' },
]

const username = ref('')
const botStatus = ref<BotStatus | null>(null)
const botReachable = ref(true)
let statusTimer: ReturnType<typeof setInterval> | undefined

const loadStatus = async () => {
  try {
    const { data } = await api.get<BotStatus>('/bot/status')
    botStatus.value = data
    botReachable.value = true
  } catch {
    botReachable.value = false
  }
}

const botLabel = computed(() => {
  if (!botReachable.value) return 'Bot Offline'
  if (!botStatus.value) return 'Checking...'
  return botStatus.value.online ? 'Bot Online' : 'Bot Starting'
})

const botDotClass = computed(() => {
  if (!botReachable.value) return 'bg-red-500'
  if (!botStatus.value?.online) return 'bg-gray-400'
  return 'bg-green-500'
})

onMounted(async () => {
  loadStatus()
  statusTimer = setInterval(loadStatus, 30_000)

  try {
    const { data } = await api.get('/auth/me')
    username.value = data.user?.username ?? ''
  } catch {
    // Router guard handles unauthenticated users.
  }
})

onUnmounted(() => clearInterval(statusTimer))

const activePage = computed(() => {
  return navigation.find(item => item.path === route.path)?.name ?? 'Overview'
})

const logout = async () => {
  if (loggingOut.value) return

  loggingOut.value = true
  logoutError.value = ''

  try {
    await api.post('/auth/logout')
    await router.replace('/')
  } catch (error: any) {
    if (error.response?.status === 401) {
      await router.replace('/')
      return
    }

    logoutError.value = 'Failed to log out. Please try again.'
  } finally {
    loggingOut.value = false
  }
}
</script>

<template>
  <main class="min-h-screen bg-yellow-400 p-4 sm:p-6 lg:p-8">
    <div class="mx-auto max-w-7xl">

      <!-- Header -->
      <header class="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 class="text-3xl font-extrabold tracking-tight text-black">
            {{ activePage }}.
          </h1>
          <p class="mt-1 text-sm text-black/60">
            Manage and monitor your Discord bot.
          </p>
        </div>

        <div class="flex items-center gap-3">
          <span v-if="username" class="text-sm font-semibold text-black/70">
            {{ username }}
          </span>

          <div class="flex items-center gap-2 rounded-lg bg-white px-4 py-2.5">
            <span class="h-2.5 w-2.5 rounded-full" :class="botDotClass"></span>
            <span class="text-sm font-semibold text-black">
              {{ botLabel }}
            </span>
          </div>

          <button
            @click="logout"
            :disabled="loggingOut"
            class="rounded-lg bg-black px-4 py-2.5 text-sm font-bold text-white transition hover:bg-gray-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {{ loggingOut ? 'Logging out...' : 'Log out' }}
          </button>
        </div>
      </header>

      <p
        v-if="logoutError"
        class="mb-4 rounded-lg bg-white px-4 py-3 text-sm text-red-600"
      >
        {{ logoutError }}
      </p>

      <!-- Layout -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-[220px_1fr]">

        <!-- Sidebar -->
        <aside class="h-fit rounded-2xl bg-white p-4 shadow-sm">
          <div class="mb-6 border-b border-gray-100 px-3 pb-5">
            <div class="flex items-center gap-3">
              <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-yellow-400 text-xl font-black text-black">
                B
              </div>

              <div>
                <p class="font-bold text-black">{{ botStatus?.user?.name ?? 'Best Bot' }}</p>
                <p class="text-xs text-gray-400">
                  Discord Application
                </p>
              </div>
            </div>
          </div>

          <p class="mb-3 px-3 text-xs font-bold uppercase tracking-wider text-gray-400">
            Menu
          </p>

          <nav class="space-y-1">
            <RouterLink
              v-for="item in navigation"
              :key="item.path"
              :to="item.path"
              class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold transition"
              :class="route.path === item.path
                ? 'bg-yellow-400 text-black'
                : 'text-gray-500 hover:bg-gray-50 hover:text-black'"
            >
              <span class="text-lg">{{ item.icon }}</span>
              {{ item.name }}
            </RouterLink>
          </nav>
        </aside>

        <!-- Page content -->
        <section class="min-w-0 space-y-6">
          <slot :active-page="activePage" />
        </section>

      </div>
    </div>
  </main>
</template>
