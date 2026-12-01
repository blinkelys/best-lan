import { createWebHistory, createRouter } from 'vue-router'

import Login from './pages/login.vue'
import Dashboard from './pages/Dashboard.vue'
import Config from './pages/Config.vue'
import Commands from './pages/Commands.vue'
import Users from './pages/Users.vue'

const routes = [
    { path: '/', component: Login },
    { path: '/dashboard', component: Dashboard },
    { path: '/config', component: Config },
    { path: '/commands', component: Commands },
    { path: '/users', component: Users },
    
]

export const router = createRouter({
    history: createWebHistory(),
    routes,
})