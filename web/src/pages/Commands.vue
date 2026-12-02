<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import AdminNavbar from '../components/AdminNavbar.vue'
import api from '../api'
import { errorMessage } from '../errors'
import type { BotCommand } from '../types'

const commands = ref<BotCommand[]>([])
const loading = ref(true)
const error = ref('')
const search = ref('')

const filtered = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return commands.value
  return commands.value.filter(
    command =>
      command.name.toLowerCase().includes(query) ||
      command.description.toLowerCase().includes(query) ||
      (command.cog ?? '').toLowerCase().includes(query),
  )
})

const totalUses = computed(() =>
  commands.value.reduce((sum, command) => sum + command.uses, 0),
)

const load = async () => {
  loading.value = true
  try {
    const { data } = await api.get<BotCommand[]>('/bot/commands')
    commands.value = data
    error.value = ''
  } catch (err) {
    error.value = errorMessage(err, 'Could not load commands.')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <AdminNavbar>
    <div class="rounded-2xl bg-white p-6 shadow-sm sm:p-8">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 class="text-2xl font-extrabold text-black">Slash commands</h2>
          <p class="mt-1 text-sm text-gray-500">
            {{ commands.length }} commands registered ·
            {{ totalUses.toLocaleString() }} uses since last restart
          </p>
        </div>

        <input
          v-model="search"
          type="search"
          placeholder="Search commands..."
          class="w-full max-w-xs rounded-lg border border-gray-200 bg-gray-50 px-4 py-2.5 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30"
        />
      </div>
    </div>

    <p v-if="error" class="rounded-lg bg-white px-4 py-3 text-sm text-red-600" role="alert">
      {{ error }}
    </p>

    <div class="rounded-2xl bg-white p-6 shadow-sm">
      <p v-if="loading" class="text-sm text-gray-400">Loading...</p>
      <p v-else-if="filtered.length === 0" class="text-sm text-gray-400">
        No commands found.
      </p>

      <div class="divide-y divide-gray-100">
        <div
          v-for="command in filtered"
          :key="command.name"
          class="py-4 first:pt-0 last:pb-0"
        >
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="min-w-0">
              <p class="font-mono text-sm font-bold text-black">
                {{ command.type === 'slash' ? '/' : '' }}{{ command.name }}
              </p>
              <p class="mt-1 text-sm text-gray-500">
                {{ command.description || 'No description' }}
              </p>
            </div>

            <div class="flex shrink-0 flex-wrap items-center gap-2 text-xs font-semibold">
              <span v-if="command.cog" class="rounded-md bg-gray-100 px-2 py-1 text-gray-600">
                {{ command.cog }}
              </span>
              <span v-if="command.guild_only" class="rounded-md bg-gray-100 px-2 py-1 text-gray-600">
                Server only
              </span>
              <span class="rounded-md bg-yellow-100 px-2 py-1 text-black">
                {{ command.uses }} uses
              </span>
            </div>
          </div>

          <ul v-if="command.options.length" class="mt-3 space-y-1">
            <li
              v-for="option in command.options"
              :key="option.name"
              class="text-xs text-gray-500"
            >
              <span class="font-mono font-semibold text-black">{{ option.name }}</span>
              <span class="text-gray-400"> ({{ option.type }}{{ option.required ? ', required' : '' }})</span>
              <span v-if="option.description"> — {{ option.description }}</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </AdminNavbar>
</template>
