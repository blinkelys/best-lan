
<script setup lang="ts">
import { ref } from 'vue'

const activePage = ref('Overview')

const navigation = [
  { name: 'Overview', icon: '◫' },
  { name: 'Servers', icon: '▤' },
  { name: 'Commands', icon: '⌘' },
  { name: 'Configuration', icon: '⚙' },
]

const stats = [
  { label: 'Servers', value: '24', change: '+3 this month' },
  { label: 'Users', value: '12,480', change: '+8.2% this month' },
  { label: 'Commands used', value: '8,291', change: '+12.4% this month' },
  { label: 'Uptime', value: '99.9%', change: 'Last 30 days' },
]

const activity = [
  { event: 'Bot joined a server', detail: 'BEST LAN Community', time: '2 minutes ago' },
  { event: 'Command executed', detail: '/help · BEST LAN Community', time: '8 minutes ago' },
  { event: 'Configuration updated', detail: 'Welcome message changed', time: '24 minutes ago' },
  { event: 'Bot joined a server', detail: 'Gaming Community', time: '1 hour ago' },
]

const servers = [
  { name: 'BEST LAN Community', members: '1,284', status: 'Online' },
  { name: 'Gaming Community', members: '856', status: 'Online' },
  { name: 'Development Hub', members: '342', status: 'Online' },
]
</script>

<template>
  <main class="min-h-screen bg-yellow-400 p-4 sm:p-6 lg:p-8">
    <div class="mx-auto max-w-7xl">

      <!-- Header -->
      <header class="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 class="text-3xl font-extrabold tracking-tight text-black">
            Dashboard.
          </h1>
          <p class="mt-1 text-sm text-black/60">
            Manage and monitor your Discord bot.
          </p>
        </div>

        <div class="flex items-center gap-3">
          <div class="flex items-center gap-2 rounded-lg bg-white px-4 py-2.5">
            <span class="h-2.5 w-2.5 rounded-full bg-green-500"></span>
            <span class="text-sm font-semibold text-black">Bot Online</span>
          </div>

          <button
            class="rounded-lg bg-black px-4 py-2.5 text-sm font-bold text-white transition hover:bg-gray-800"
          >
            Log out
          </button>
        </div>
      </header>

      <div class="grid grid-cols-1 gap-6 lg:grid-cols-[220px_1fr]">

        <!-- Sidebar -->
        <aside class="h-fit rounded-2xl bg-white p-4 shadow-sm">
          <div class="mb-6 border-b border-gray-100 px-3 pb-5">
            <div class="flex items-center gap-3">
              <div class="flex h-11 w-11 items-center justify-center rounded-xl bg-yellow-400 text-xl font-black text-black">
                B
              </div>
              <div>
                <p class="font-bold text-black">Best Bot</p>
                <p class="text-xs text-gray-400">Discord Application</p>
              </div>
            </div>
          </div>

          <p class="mb-3 px-3 text-xs font-bold uppercase tracking-wider text-gray-400">
            Menu
          </p>

          <nav class="space-y-1">
            <button
              v-for="item in navigation"
              :key="item.name"
              @click="activePage = item.name"
              class="flex w-full items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-semibold transition"
              :class="activePage === item.name
                ? 'bg-yellow-400 text-black'
                : 'text-gray-500 hover:bg-gray-50 hover:text-black'"
            >
              <span class="text-lg">{{ item.icon }}</span>
              {{ item.name }}
            </button>
          </nav>

          <div class="mt-8 rounded-xl bg-yellow-50 p-4">
            <p class="text-sm font-bold text-black">Need help?</p>
            <p class="mt-1 text-xs leading-relaxed text-gray-500">
              Check our documentation for setup and configuration.
            </p>
            <a
              href="#"
              class="mt-3 inline-block text-xs font-bold text-black underline"
            >
              Documentation →
            </a>
          </div>
        </aside>

        <!-- Main content -->
        <section class="min-w-0 space-y-6">

          <!-- Welcome -->
          <div class="rounded-2xl bg-white p-6 shadow-sm sm:p-8">
            <div class="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p class="text-sm font-medium text-gray-400">
                  Tuesday, December 1, 2026
                </p>
                <h2 class="mt-2 text-2xl font-extrabold text-black">
                  {{ activePage }} overview
                </h2>
                <p class="mt-1 text-sm text-gray-500">
                  Here's what's happening with your bot.
                </p>
              </div>

              <button
                class="rounded-lg bg-yellow-400 px-5 py-3 text-sm font-bold text-black transition hover:bg-yellow-500"
              >
                + Add server
              </button>
            </div>
          </div>

          <!-- Statistics -->
          <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <div
              v-for="stat in stats"
              :key="stat.label"
              class="rounded-2xl bg-white p-5 shadow-sm"
            >
              <p class="text-sm font-medium text-gray-500">
                {{ stat.label }}
              </p>
              <p class="mt-3 text-3xl font-extrabold tracking-tight text-black">
                {{ stat.value }}
              </p>
              <p class="mt-2 text-xs font-semibold text-green-600">
                {{ stat.change }}
              </p>
            </div>
          </div>

          <!-- Servers and activity -->
          <div class="grid grid-cols-1 gap-6 xl:grid-cols-2">

            <!-- Servers -->
            <div class="rounded-2xl bg-white p-6 shadow-sm">
              <div class="mb-6 flex items-center justify-between">
                <div>
                  <h3 class="text-lg font-bold text-black">Connected servers</h3>
                  <p class="mt-1 text-sm text-gray-400">
                    Servers using your bot
                  </p>
                </div>
                <button class="text-sm font-bold text-black hover:text-yellow-600">
                  View all →
                </button>
              </div>

              <div class="space-y-4">
                <div
                  v-for="server in servers"
                  :key="server.name"
                  class="flex items-center justify-between gap-3 border-b border-gray-100 pb-4 last:border-0 last:pb-0"
                >
                  <div class="flex min-w-0 items-center gap-3">
                    <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-yellow-100 font-bold text-black">
                      {{ server.name.charAt(0) }}
                    </div>
                    <div class="min-w-0">
                      <p class="truncate text-sm font-bold text-black">
                        {{ server.name }}
                      </p>
                      <p class="text-xs text-gray-400">
                        {{ server.members }} members
                      </p>
                    </div>
                  </div>

                  <span class="flex shrink-0 items-center gap-1.5 text-xs font-semibold text-green-600">
                    <span class="h-2 w-2 rounded-full bg-green-500"></span>
                    {{ server.status }}
                  </span>
                </div>
              </div>
            </div>

            <!-- Activity -->
            <div class="rounded-2xl bg-white p-6 shadow-sm">
              <div class="mb-6">
                <h3 class="text-lg font-bold text-black">Recent activity</h3>
                <p class="mt-1 text-sm text-gray-400">
                  Latest events from your bot
                </p>
              </div>

              <div class="space-y-5">
                <div
                  v-for="item in activity"
                  :key="item.event + item.time"
                  class="flex gap-3"
                >
                  <div class="mt-1 h-2.5 w-2.5 shrink-0 rounded-full bg-yellow-400"></div>
                  <div class="min-w-0 flex-1">
                    <p class="text-sm font-bold text-black">
                      {{ item.event }}
                    </p>
                    <p class="mt-0.5 text-xs text-gray-500">
                      {{ item.detail }}
                    </p>
                    <p class="mt-1 text-xs text-gray-400">
                      {{ item.time }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Footer -->
          <footer class="py-3 text-center text-xs font-medium text-black/50">
            Best Bot Dashboard · All systems operational
          </footer>

        </section>
      </div>
    </div>
  </main>
</template>
