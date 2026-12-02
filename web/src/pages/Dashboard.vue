
<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import AdminNavbar from '../components/AdminNavbar.vue'
import api from '../api'
import { errorMessage } from '../errors'
import type { ActivityEvent, BotStatus, Guild } from '../types'

const status = ref<BotStatus | null>(null)
const guilds = ref<Guild[]>([])
const activity = ref<ActivityEvent[]>([])
const loading = ref(true)
const error = ref('')
let refreshTimer: ReturnType<typeof setInterval> | undefined

const today = new Date().toLocaleDateString(undefined, {
  weekday: 'long',
  year: 'numeric',
  month: 'long',
  day: 'numeric',
})

const formatNumber = (value: number) => value.toLocaleString()

const formatUptime = (seconds: number) => {
  const days = Math.floor(seconds / 86400)
  const hours = Math.floor((seconds % 86400) / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  if (days) return `${days}d ${hours}h`
  if (hours) return `${hours}h ${minutes}m`
  return `${minutes}m`
}

const timeAgo = (timestamp: string) => {
  const seconds = Math.max(0, (Date.now() - new Date(timestamp).getTime()) / 1000)
  if (seconds < 60) return 'just now'
  if (seconds < 3600) return `${Math.floor(seconds / 60)} minutes ago`
  if (seconds < 86400) return `${Math.floor(seconds / 3600)} hours ago`
  return `${Math.floor(seconds / 86400)} days ago`
}

const stats = computed(() => {
  const s = status.value
  return [
    { label: 'Servers', value: s ? formatNumber(s.guild_count) : '–', note: 'Connected to the bot' },
    { label: 'Members', value: s ? formatNumber(s.member_count) : '–', note: 'Across all servers' },
    { label: 'Commands used', value: s ? formatNumber(s.commands_used) : '–', note: 'Since last restart' },
    {
      label: 'Uptime',
      value: s ? formatUptime(s.uptime_seconds) : '–',
      note: s?.latency_ms != null ? `${s.latency_ms} ms latency` : 'Latency unknown',
    },
  ]
})

const load = async () => {
  try {
    const [statusRes, guildsRes, activityRes] = await Promise.all([
      api.get<BotStatus>('/bot/status'),
      api.get<Guild[]>('/bot/guilds'),
      api.get<ActivityEvent[]>('/bot/activity'),
    ])
    status.value = statusRes.data
    guilds.value = guildsRes.data
    activity.value = activityRes.data
    error.value = ''
  } catch (err) {
    error.value = errorMessage(err, 'Could not load bot data.')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  load()
  refreshTimer = setInterval(load, 30_000)
})

onUnmounted(() => clearInterval(refreshTimer))
</script>

<template>
  <AdminNavbar>
    <!-- Welcome -->
    <div class="rounded-2xl bg-white p-6 shadow-sm sm:p-8">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p class="text-sm font-medium text-gray-400">{{ today }}</p>
          <h2 class="mt-2 text-2xl font-extrabold text-black">Overview</h2>
          <p class="mt-1 text-sm text-gray-500">
            Here's what's happening with your bot.
          </p>
        </div>

        <button
          @click="load"
          class="rounded-lg bg-yellow-400 px-5 py-3 text-sm font-bold text-black transition hover:bg-yellow-500"
        >
          ↻ Refresh
        </button>
      </div>
    </div>

    <p v-if="error" class="rounded-lg bg-white px-4 py-3 text-sm text-red-600" role="alert">
      {{ error }}
    </p>

    <!-- Statistics -->
    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div
        v-for="stat in stats"
        :key="stat.label"
        class="rounded-2xl bg-white p-5 shadow-sm"
      >
        <p class="text-sm font-medium text-gray-500">{{ stat.label }}</p>
        <p class="mt-3 text-3xl font-extrabold tracking-tight text-black">
          {{ loading ? '…' : stat.value }}
        </p>
        <p class="mt-2 text-xs font-semibold text-gray-400">{{ stat.note }}</p>
      </div>
    </div>

    <!-- Servers and activity -->
    <div class="grid grid-cols-1 gap-6 xl:grid-cols-2">

      <!-- Servers -->
      <div class="rounded-2xl bg-white p-6 shadow-sm">
        <div class="mb-6">
          <h3 class="text-lg font-bold text-black">Connected servers</h3>
          <p class="mt-1 text-sm text-gray-400">Servers using your bot</p>
        </div>

        <p v-if="!loading && guilds.length === 0" class="text-sm text-gray-400">
          No servers yet.
        </p>

        <div class="space-y-4">
          <div
            v-for="guild in guilds"
            :key="guild.id"
            class="flex items-center justify-between gap-3 border-b border-gray-100 pb-4 last:border-0 last:pb-0"
          >
            <div class="flex min-w-0 items-center gap-3">
              <img
                v-if="guild.icon_url"
                :src="guild.icon_url"
                alt=""
                class="h-10 w-10 shrink-0 rounded-xl"
              />
              <div
                v-else
                class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-yellow-100 font-bold text-black"
              >
                {{ guild.name.charAt(0) }}
              </div>
              <div class="min-w-0">
                <p class="truncate text-sm font-bold text-black">{{ guild.name }}</p>
                <p class="text-xs text-gray-400">
                  {{ formatNumber(guild.member_count) }} members ·
                  {{ guild.channel_count }} channels
                </p>
              </div>
            </div>

            <span
              class="flex shrink-0 items-center gap-1.5 text-xs font-semibold"
              :class="status?.online ? 'text-green-600' : 'text-gray-400'"
            >
              <span
                class="h-2 w-2 rounded-full"
                :class="status?.online ? 'bg-green-500' : 'bg-gray-400'"
              ></span>
              {{ status?.online ? 'Online' : 'Offline' }}
            </span>
          </div>
        </div>
      </div>

      <!-- Activity -->
      <div class="rounded-2xl bg-white p-6 shadow-sm">
        <div class="mb-6">
          <h3 class="text-lg font-bold text-black">Recent activity</h3>
          <p class="mt-1 text-sm text-gray-400">Latest events since the bot started</p>
        </div>

        <p v-if="!loading && activity.length === 0" class="text-sm text-gray-400">
          No activity yet.
        </p>

        <div class="max-h-96 space-y-5 overflow-y-auto">
          <div
            v-for="item in activity"
            :key="item.timestamp + item.event + item.detail"
            class="flex gap-3"
          >
            <div class="mt-1 h-2.5 w-2.5 shrink-0 rounded-full bg-yellow-400"></div>
            <div class="min-w-0 flex-1">
              <p class="text-sm font-bold text-black">{{ item.event }}</p>
              <p class="mt-0.5 truncate text-xs text-gray-500">{{ item.detail }}</p>
              <p class="mt-1 text-xs text-gray-400">{{ timeAgo(item.timestamp) }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </AdminNavbar>
</template>
