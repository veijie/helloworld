import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/LoginView.vue'),
      meta: { requiresGuest: true }
    },
    {
      path: '/',
      component: () => import('@/views/LayoutView.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'Home',
          component: () => import('@/views/HomeView.vue')
        },
        {
          path: 'calendar',
          name: 'Calendar',
          component: () => import('@/views/CalendarView.vue')
        },
        {
          path: 'birthdays',
          name: 'Birthdays',
          component: () => import('@/views/BirthdaysView.vue')
        },
        {
          path: 'import',
          name: 'Import',
          component: () => import('@/views/ImportView.vue'),
          meta: { requiresPermission: 'can_import' }
        },
        {
          path: 'users',
          name: 'Users',
          component: () => import('@/views/UsersView.vue'),
          meta: { requiresAdmin: true }
        },
        {
          path: 'settings',
          name: 'Settings',
          component: () => import('@/views/SettingsView.vue'),
          meta: { requiresAdmin: true }
        },
        {
          path: 'share',
          name: 'Share',
          component: () => import('@/views/ShareView.vue'),
          meta: { requiresPermission: 'can_share' }
        }
      ]
    },
    {
      path: '/shared/:shareCode',
      name: 'SharedView',
      component: () => import('@/views/SharedView.vue')
    }
  ]
})

// Navigation guard
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresGuest && authStore.isAuthenticated) {
    next('/')
  } else if (to.meta.requiresAdmin && !authStore.isAdmin) {
    next('/')
  } else if (to.meta.requiresPermission) {
    const permission = to.meta.requiresPermission
    if (!authStore.hasPermission(permission)) {
      next('/')
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router
