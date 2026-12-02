<script setup lang="ts">
import { onMounted, ref } from 'vue'
import AdminNavbar from '../components/AdminNavbar.vue'
import api from '../api'
import { errorMessage } from '../errors'
import type { BotConfig, ConfigOption, ConfigOptions } from '../types'

const config = ref<BotConfig | null>(null)
const options = ref<ConfigOptions>({
  text_channels: [],
  voice_channels: [],
  categories: [],
  roles: [],
})

const loading = ref(true)
const saving = ref(false)
const error = ref('')
const saved = ref(false)

const MAX_WELCOME_LENGTH = 1000

// Keep the current value selectable even if the bot can't find it
// (e.g. the channel was deleted or the bot is offline).
const withCurrent = (list: ConfigOption[], current: string | null) => {
  if (!current || list.some(option => option.id === current)) return list
  return [{ id: current, name: `Unknown (${current})`, guild: '' }, ...list]
}

const label = (option: ConfigOption) =>
  option.guild ? `${option.name} · ${option.guild}` : option.name

const load = async () => {
  loading.value = true
  try {
    const { data } = await api.get<{ config: BotConfig; options: ConfigOptions }>('/bot/config')
    config.value = data.config
    options.value = data.options
    error.value = ''
  } catch (err) {
    error.value = errorMessage(err, 'Could not load configuration.')
  } finally {
    loading.value = false
  }
}

const save = async () => {
  if (!config.value || saving.value) return

  saving.value = true
  saved.value = false
  error.value = ''

  try {
    const { data } = await api.put<{ config: BotConfig }>('/bot/config', config.value)
    config.value = data.config
    saved.value = true
  } catch (err) {
    error.value = errorMessage(err, 'Could not save configuration.')
  } finally {
    saving.value = false
  }
}

onMounted(load)

const inputClass =
  'w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30 disabled:opacity-60'
</script>

<template>
  <AdminNavbar>
    <div class="rounded-2xl bg-white p-6 shadow-sm sm:p-8">
      <h2 class="text-2xl font-extrabold text-black">Bot configuration</h2>
      <p class="mt-1 text-sm text-gray-500">
        Changes take effect immediately. No restart needed.
      </p>
    </div>

    <p v-if="error" class="rounded-lg bg-white px-4 py-3 text-sm text-red-600" role="alert">
      {{ error }}
    </p>
    <p v-if="saved" class="rounded-lg bg-white px-4 py-3 text-sm text-green-700" role="status">
      Configuration saved.
    </p>

    <p v-if="loading" class="rounded-2xl bg-white p-6 text-sm text-gray-400 shadow-sm">
      Loading...
    </p>

    <form v-else-if="config" @submit.prevent="save" class="space-y-6">

      <!-- Welcome message -->
      <div class="rounded-2xl bg-white p-6 shadow-sm">
        <div class="mb-5 flex items-center justify-between gap-4">
          <div>
            <h3 class="text-lg font-bold text-black">Welcome message</h3>
            <p class="mt-1 text-sm text-gray-400">Sent when a new member joins.</p>
          </div>
          <label class="flex items-center gap-2 text-sm font-semibold text-black">
            <input v-model="config.welcome_enabled" type="checkbox" class="h-4 w-4 accent-yellow-500" />
            Enabled
          </label>
        </div>

        <div class="space-y-5">
          <div>
            <label for="welcome-channel" class="mb-2 block text-sm font-semibold text-black">
              Channel
            </label>
            <select
              id="welcome-channel"
              v-model="config.welcome_channel_id"
              :disabled="!config.welcome_enabled"
              :class="inputClass"
            >
              <option :value="null">None</option>
              <option
                v-for="option in withCurrent(options.text_channels, config.welcome_channel_id)"
                :key="option.id"
                :value="option.id"
              >
                {{ label(option) }}
              </option>
            </select>
          </div>

          <div>
            <label for="welcome-message" class="mb-2 block text-sm font-semibold text-black">
              Message
            </label>
            <textarea
              id="welcome-message"
              v-model="config.welcome_message"
              :disabled="!config.welcome_enabled"
              :maxlength="MAX_WELCOME_LENGTH"
              rows="3"
              required
              :class="inputClass"
            ></textarea>
            <p class="mt-2 text-xs text-gray-400">
              Placeholders: <code>{member}</code> mentions the member,
              <code>{name}</code> is their display name, <code>{server}</code> is the server name.
              {{ config.welcome_message.length }}/{{ MAX_WELCOME_LENGTH }}
            </p>
          </div>
        </div>
      </div>

      <!-- Join to create -->
      <div class="rounded-2xl bg-white p-6 shadow-sm">
        <div class="mb-5 flex items-center justify-between gap-4">
          <div>
            <h3 class="text-lg font-bold text-black">Join to create</h3>
            <p class="mt-1 text-sm text-gray-400">
              Temporary voice channels created when a member joins the trigger channel.
            </p>
          </div>
          <label class="flex items-center gap-2 text-sm font-semibold text-black">
            <input v-model="config.jtc_enabled" type="checkbox" class="h-4 w-4 accent-yellow-500" />
            Enabled
          </label>
        </div>

        <div class="grid grid-cols-1 gap-5 md:grid-cols-3">
          <div>
            <label for="jtc-trigger" class="mb-2 block text-sm font-semibold text-black">
              Trigger channel
            </label>
            <select id="jtc-trigger" v-model="config.jtc_trigger_channel_id" :disabled="!config.jtc_enabled" :class="inputClass">
              <option :value="null">None</option>
              <option
                v-for="option in withCurrent(options.voice_channels, config.jtc_trigger_channel_id)"
                :key="option.id"
                :value="option.id"
              >
                {{ label(option) }}
              </option>
            </select>
          </div>

          <div>
            <label for="jtc-category" class="mb-2 block text-sm font-semibold text-black">
              Category
            </label>
            <select id="jtc-category" v-model="config.jtc_category_id" :disabled="!config.jtc_enabled" :class="inputClass">
              <option :value="null">None</option>
              <option
                v-for="option in withCurrent(options.categories, config.jtc_category_id)"
                :key="option.id"
                :value="option.id"
              >
                {{ label(option) }}
              </option>
            </select>
          </div>

          <div>
            <label for="jtc-role" class="mb-2 block text-sm font-semibold text-black">
              Admin role (can always join)
            </label>
            <select id="jtc-role" v-model="config.jtc_admin_role_id" :disabled="!config.jtc_enabled" :class="inputClass">
              <option :value="null">None</option>
              <option
                v-for="option in withCurrent(options.roles, config.jtc_admin_role_id)"
                :key="option.id"
                :value="option.id"
              >
                {{ label(option) }}
              </option>
            </select>
          </div>
        </div>
      </div>

      <div class="flex justify-end gap-3">
        <button
          type="button"
          @click="load"
          :disabled="saving"
          class="rounded-lg bg-white px-5 py-3 text-sm font-bold text-black transition hover:bg-gray-100 disabled:opacity-50"
        >
          Reset
        </button>
        <button
          type="submit"
          :disabled="saving"
          class="rounded-lg bg-black px-5 py-3 text-sm font-bold text-white transition hover:bg-gray-800 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {{ saving ? 'Saving...' : 'Save changes' }}
        </button>
      </div>
    </form>
  </AdminNavbar>
</template>
