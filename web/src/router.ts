
import { createWebHistory, createRouter } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

import api from './api'

import Login from "./pages/Login.vue"
import Dashboard from './pages/Dashboard.vue'
import Config from './pages/Config.vue'
import Commands from './pages/Commands.vue'
import Users from './pages/Users.vue'

const routes: RouteRecordRaw[] = [
    {
        path: '/',
        component: Login,
        meta: { guestOnly: true },
    },
    {
        path: '/dashboard',
        component: Dashboard,
        meta: { requiresAuth: true },
    },
    {
        path: '/config',
        component: Config,
        meta: { requiresAuth: true },
    },
    {
        path: '/commands',
        component: Commands,
        meta: { requiresAuth: true },
    },
    {
        path: '/users',
        component: Users,
        meta: { requiresAuth: true },
    },
    {
        path: '/:pathMatch(.*)*',
        redirect: '/dashboard',
    },
]

export const router = createRouter({
    history: createWebHistory(),
    routes,
})

router.beforeEach(async (to) => {
    const requiresAuth = to.matched.some(
        record => record.meta.requiresAuth
    )

    const guestOnly = to.matched.some(
        record => record.meta.guestOnly
    )

    if (!requiresAuth && !guestOnly) {
        return true
    }

    try {
        await api.get('/auth/me')

        // Already authenticated: don't show login.
        if (guestOnly) {
            return '/dashboard'
        }

        return true
    } catch {
        // Not authenticated: redirect to login.
        if (requiresAuth) {
            return {
                path: '/',
                query: { redirect: to.fullPath },
            }
        }

        return true
    }
})
