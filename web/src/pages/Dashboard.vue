
<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import AdminNavbar from '../components/AdminNavbar.vue'
import api from '../api'
import { errorMessage } from '../errors'
import type { ActivityEvent, BotStatus, ServerStats } from '../types'

const status = ref<BotStatus | null>(null)
const server = ref<ServerStats | null>(null)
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
  const sv = server.value
  const s = status.value
  return [
    {
      label: 'Online now',
      value: sv ? formatNumber(sv.members.online) : '–',
      note: sv ? `of ${formatNumber(sv.members.humans)} members` : 'No server data',
    },
    {
      label: 'In voice',
      value: sv ? formatNumber(sv.members.in_voice) : '–',
      note: sv ? `${sv.temp_rooms_active} temporary rooms open` : 'No server data',
    },
    {
      label: 'New members',
      value: sv ? formatNumber(sv.new_members.week) : '–',
      note: sv ? `Last 7 days · ${sv.new_members.today} today` : 'No server data',
    },
    {
      label: 'Commands used',
      value: s ? formatNumber(s.commands_used) : '–',
      note: 'Since last restart',
    },
  ]
})

const session = computed(() => {
  const sv = server.value
  const s = status.value
  return [
    { label: 'Members joined', value: sv ? formatNumber(sv.session.member_joins) : '–' },
    { label: 'Members left', value: sv ? formatNumber(sv.session.member_leaves) : '–' },
    { label: 'Rooms created', value: sv ? formatNumber(sv.session.temp_rooms_created) : '–' },
    { label: 'Uptime', value: s ? formatUptime(s.uptime_seconds) : '–' },
  ]
})

const topCommandMax = computed(() =>
  Math.max(1, ...(server.value?.top_commands.map((c) => c.uses) ?? [])),
)

const load = async () => {
  try {
    const [statusRes, serverRes, activityRes] = await Promise.all([
      api.get<BotStatus>('/bot/status'),
      api.get<ServerStats | null>('/bot/server'),
      api.get<ActivityEvent[]>('/bot/activity'),
    ])
    status.value = statusRes.data
    server.value = serverRes.data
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
        <div class="flex min-w-0 items-center gap-4">
          <img
            v-if="server?.icon_url"
            :src="server.icon_url"
            alt=""
            class="h-14 w-14 shrink-0 rounded-2xl"
          />
          <div class="min-w-0">
            <p class="text-sm font-medium text-gray-400">{{ today }}</p>
            <h2 class="mt-1 truncate text-2xl font-extrabold text-black">
              {{ server?.name ?? 'Overview' }}
            </h2>
            <p class="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-gray-500">
              <span
                class="flex items-center gap-1.5 font-semibold"
                :class="status?.online ? 'text-green-600' : 'text-gray-400'"
              >
                <span
                  class="h-2 w-2 rounded-full"
                  :class="status?.online ? 'bg-green-500' : 'bg-gray-400'"
                ></span>
                Bot {{ status?.online ? 'online' : 'offline' }}
              </span>
              <span v-if="status?.latency_ms != null">{{ status.latency_ms }} ms latency</span>
              <span v-if="server">
                {{ server.text_channel_count }} text · {{ server.voice_channel_count }} voice ·
                {{ server.role_count }} roles
              </span>
            </p>
          </div>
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

    <div class="grid grid-cols-1 gap-6 xl:grid-cols-2">
      <div class="space-y-6">
        <!-- Voice right now -->
        <div class="rounded-2xl bg-white p-6 shadow-sm">
          <div class="mb-6">
            <h3 class="text-lg font-bold text-black">Voice right now</h3>
            <p class="mt-1 text-sm text-gray-400">Who is talking, and where</p>
          </div>

          <p
            v-if="!loading && !server?.voice_channels.length"
            class="text-sm text-gray-400"
          >
            Nobody is in voice.
          </p>

          <div class="space-y-4">
            <div
              v-for="channel in server?.voice_channels ?? []"
              :key="channel.id"
              class="border-b border-gray-100 pb-4 last:border-0 last:pb-0"
            >
              <div class="flex items-center justify-between gap-3">
                <p class="truncate text-sm font-bold text-black">{{ channel.name }}</p>
                <span class="shrink-0 text-xs font-semibold text-gray-400">
                  {{ channel.members.length }}
                </span>
              </div>
              <div class="mt-2 flex flex-wrap gap-2">
                <span
                  v-for="member in channel.members"
                  :key="member.name"
                  class="flex items-center gap-1.5 rounded-full bg-gray-100 py-0.5 pl-0.5 pr-2.5 text-xs text-gray-700"
                >
                  <img :src="member.avatar_url" alt="" class="h-5 w-5 rounded-full" />
                  {{ member.name }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- Top commands -->
        <div class="rounded-2xl bg-white p-6 shadow-sm">
          <div class="mb-6">
            <h3 class="text-lg font-bold text-black">Top commands</h3>
            <p class="mt-1 text-sm text-gray-400">Most used since last restart</p>
          </div>

          <p
            v-if="!loading && !server?.top_commands.length"
            class="text-sm text-gray-400"
          >
            No commands used yet.
          </p>

          <div class="space-y-3">
            <div v-for="command in server?.top_commands ?? []" :key="command.name">
              <div class="flex items-center justify-between gap-3 text-sm">
                <span class="truncate font-semibold text-black">/{{ command.name }}</span>
                <span class="shrink-0 text-gray-500">{{ formatNumber(command.uses) }}</span>
              </div>
              <div class="mt-1.5 h-2 rounded-full bg-gray-100">
                <div
                  class="h-2 rounded-full bg-yellow-400"
                  :style="{ width: `${(command.uses / topCommandMax) * 100}%` }"
                ></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="space-y-6">
        <!-- Since restart -->
        <div class="rounded-2xl bg-white p-6 shadow-sm">
          <h3 class="text-lg font-bold text-black">Since last restart</h3>
          <div class="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-4">
            <div v-for="item in session" :key="item.label">
              <p class="text-2xl font-extrabold text-black">{{ loading ? '…' : item.value }}</p>
              <p class="mt-1 text-xs font-semibold text-gray-400">{{ item.label }}</p>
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
    </div>
  </AdminNavbar>
</template>
