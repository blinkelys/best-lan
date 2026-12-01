import { createMemoryHistory, createRouter } from 'vue-router'

import Dashboard from './pages/Dashboard.vue'
import Login from './pages/login.vue'

const routes = [
    { path: '/', component: Login },
    { path: '/dashboard', component: Dashboard },
]

export const router = createRouter({
  history: createMemoryHistory(),
  routes,
})