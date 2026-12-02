<script setup lang="ts">
import { onMounted, ref } from 'vue'
import AdminNavbar from '../components/AdminNavbar.vue'
import api from '../api'
import { errorMessage } from '../errors'
import type { AdminUser } from '../types'

const users = ref<AdminUser[]>([])
const currentUserId = ref('')
const loading = ref(true)
const error = ref('')

const newUsername = ref('')
const newPassword = ref('')
const creating = ref(false)
const createMessage = ref('')
const createError = ref('')

const currentPassword = ref('')
const changedPassword = ref('')
const changingPassword = ref(false)
const passwordMessage = ref('')
const passwordError = ref('')

const deletingId = ref('')

const load = async () => {
  loading.value = true
  try {
    const [usersRes, meRes] = await Promise.all([
      api.get<{ users: AdminUser[] }>('/users'),
      api.get('/auth/me'),
    ])
    users.value = usersRes.data.users
    currentUserId.value = meRes.data.user?.id ?? ''
    error.value = ''
  } catch (err) {
    error.value = errorMessage(err, 'Could not load users.')
  } finally {
    loading.value = false
  }
}

const createUser = async () => {
  if (creating.value) return
  creating.value = true
  createMessage.value = ''
  createError.value = ''

  try {
    const { data } = await api.post<{ user: AdminUser }>('/users', {
      username: newUsername.value,
      password: newPassword.value,
    })
    users.value.push(data.user)
    createMessage.value = `User "${data.user.username}" created.`
    newUsername.value = ''
    newPassword.value = ''
  } catch (err) {
    createError.value = errorMessage(err, 'Could not create user.')
  } finally {
    creating.value = false
  }
}

const deleteUser = async (user: AdminUser) => {
  if (deletingId.value) return
  if (!window.confirm(`Delete admin "${user.username}"? This cannot be undone.`)) return

  deletingId.value = user.id
  error.value = ''

  try {
    await api.delete(`/users/${encodeURIComponent(user.id)}`)
    users.value = users.value.filter(u => u.id !== user.id)
  } catch (err) {
    error.value = errorMessage(err, 'Could not delete user.')
  } finally {
    deletingId.value = ''
  }
}

const changePassword = async () => {
  if (changingPassword.value) return
  changingPassword.value = true
  passwordMessage.value = ''
  passwordError.value = ''

  try {
    await api.put('/users/me/password', {
      currentPassword: currentPassword.value,
      newPassword: changedPassword.value,
    })
    passwordMessage.value = 'Password changed. Other sessions have been logged out.'
    currentPassword.value = ''
    changedPassword.value = ''
  } catch (err) {
    passwordError.value = errorMessage(err, 'Could not change password.')
  } finally {
    changingPassword.value = false
  }
}

onMounted(load)

const inputClass =
  'w-full rounded-lg border border-gray-200 bg-gray-50 px-4 py-3 text-sm text-black outline-none transition focus:border-yellow-500 focus:ring-2 focus:ring-yellow-400/30 disabled:opacity-60'
const buttonClass =
  'rounded-lg bg-black px-5 py-3 text-sm font-bold text-white transition hover:bg-gray-800 disabled:cursor-not-allowed disabled:opacity-50'
</script>

<template>
  <AdminNavbar>
    <div class="rounded-2xl bg-white p-6 shadow-sm sm:p-8">
      <h2 class="text-2xl font-extrabold text-black">Admin users</h2>
      <p class="mt-1 text-sm text-gray-500">
        Everyone listed here has full access to this panel.
      </p>
    </div>

    <p v-if="error" class="rounded-lg bg-white px-4 py-3 text-sm text-red-600" role="alert">
      {{ error }}
    </p>

    <!-- User list -->
    <div class="rounded-2xl bg-white p-6 shadow-sm">
      <p v-if="loading" class="text-sm text-gray-400">Loading...</p>

      <div class="divide-y divide-gray-100">
        <div
          v-for="user in users"
          :key="user.id"
          class="flex items-center justify-between gap-3 py-4 first:pt-0 last:pb-0"
        >
          <div class="flex min-w-0 items-center gap-3">
            <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-yellow-100 font-bold uppercase text-black">
              {{ user.username.charAt(0) }}
            </div>
            <div class="min-w-0">
              <p class="truncate text-sm font-bold text-black">
                {{ user.username }}
                <span v-if="user.id === currentUserId" class="font-normal text-gray-400">(you)</span>
              </p>
              <p class="text-xs text-gray-400">
                Created {{ new Date(user.createdAt).toLocaleDateString() }}
              </p>
            </div>
          </div>

          <button
            v-if="user.id !== currentUserId"
            @click="deleteUser(user)"
            :disabled="deletingId === user.id"
            class="rounded-lg px-3 py-2 text-xs font-bold text-red-600 transition hover:bg-red-50 disabled:opacity-50"
          >
            {{ deletingId === user.id ? 'Deleting...' : 'Delete' }}
          </button>
        </div>
      </div>
    </div>

    <div class="grid grid-cols-1 gap-6 xl:grid-cols-2">

      <!-- Create user -->
      <form @submit.prevent="createUser" class="space-y-4 rounded-2xl bg-white p-6 shadow-sm">
        <h3 class="text-lg font-bold text-black">Add admin</h3>

        <p v-if="createError" class="text-sm text-red-600" role="alert">{{ createError }}</p>
        <p v-if="createMessage" class="text-sm text-green-700" role="status">{{ createMessage }}</p>

        <div>
          <label for="new-username" class="mb-2 block text-sm font-semibold text-black">Username</label>
          <input
            id="new-username"
            v-model="newUsername"
            type="text"
            autocomplete="off"
            pattern="[A-Za-z0-9_.\-]{3,32}"
            title="3-32 characters: letters, numbers, _ . or -"
            required
            :disabled="creating"
            :class="inputClass"
          />
        </div>

        <div>
          <label for="new-password" class="mb-2 block text-sm font-semibold text-black">Password</label>
          <input
            id="new-password"
            v-model="newPassword"
            type="password"
            autocomplete="new-password"
            minlength="12"
            maxlength="72"
            required
            :disabled="creating"
            :class="inputClass"
          />
          <p class="mt-2 text-xs text-gray-400">At least 12 characters.</p>
        </div>

        <button type="submit" :disabled="creating" :class="buttonClass">
          {{ creating ? 'Creating...' : 'Create admin' }}
        </button>
      </form>

      <!-- Change own password -->
      <form @submit.prevent="changePassword" class="space-y-4 rounded-2xl bg-white p-6 shadow-sm">
        <h3 class="text-lg font-bold text-black">Change your password</h3>

        <p v-if="passwordError" class="text-sm text-red-600" role="alert">{{ passwordError }}</p>
        <p v-if="passwordMessage" class="text-sm text-green-700" role="status">{{ passwordMessage }}</p>

        <div>
          <label for="current-password" class="mb-2 block text-sm font-semibold text-black">Current password</label>
          <input
            id="current-password"
            v-model="currentPassword"
            type="password"
            autocomplete="current-password"
            required
            :disabled="changingPassword"
            :class="inputClass"
          />
        </div>

        <div>
          <label for="changed-password" class="mb-2 block text-sm font-semibold text-black">New password</label>
          <input
            id="changed-password"
            v-model="changedPassword"
            type="password"
            autocomplete="new-password"
            minlength="12"
            maxlength="72"
            required
            :disabled="changingPassword"
            :class="inputClass"
          />
        </div>

        <button type="submit" :disabled="changingPassword" :class="buttonClass">
          {{ changingPassword ? 'Saving...' : 'Change password' }}
        </button>
      </form>
    </div>
  </AdminNavbar>
</template>
