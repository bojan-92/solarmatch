import { createRouter, createWebHistory } from 'vue-router'

import type { Role } from '@/api/types'
import { useAuthStore } from '@/stores/auth'

declare module 'vue-router' {
  interface RouteMeta {
    role?: Role
    guestOnly?: boolean
  }
}

export const homeFor = (role: Role) => (role === 'homeowner' ? '/projects' : '/browse')

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/login' },
    {
      path: '/login',
      component: () => import('@/views/LoginView.vue'),
      meta: { guestOnly: true },
    },
    {
      path: '/register',
      component: () => import('@/views/RegisterView.vue'),
      meta: { guestOnly: true },
    },
    {
      path: '/projects',
      component: () => import('@/views/homeowner/MyProjectsView.vue'),
      meta: { role: 'homeowner' },
    },
    {
      path: '/projects/new',
      component: () => import('@/views/homeowner/NewProjectView.vue'),
      meta: { role: 'homeowner' },
    },
    {
      path: '/projects/:id',
      component: () => import('@/views/homeowner/ProjectQuotesView.vue'),
      meta: { role: 'homeowner' },
    },
    {
      path: '/browse',
      component: () => import('@/views/installer/BrowseProjectsView.vue'),
      meta: { role: 'installer' },
    },
    {
      path: '/browse/:id',
      component: () => import('@/views/installer/InstallerProjectView.vue'),
      meta: { role: 'installer' },
    },
    {
      path: '/quotes',
      component: () => import('@/views/installer/MyQuotesView.vue'),
      meta: { role: 'installer' },
    },
    {
      path: '/quotes/:id/edit',
      component: () => import('@/views/installer/EditQuoteView.vue'),
      meta: { role: 'installer' },
    },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  await auth.load()
  const user = auth.user

  if (to.meta.guestOnly) return user ? homeFor(user.role) : true
  if (to.meta.role) {
    if (!user) return { path: '/login', query: { next: to.fullPath } }
    if (user.role !== to.meta.role) return homeFor(user.role)
  }
  return true
})

export default router
