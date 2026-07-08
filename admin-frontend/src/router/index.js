import { createRouter, createWebHistory } from 'vue-router'
import request from '@/utils/request'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import(/* webpackChunkName: "login" */ '@/views/Login.vue')
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import(/* webpackChunkName: "layout" */ '@/views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: '/dashboard',
        name: 'Dashboard',
        component: () => import(/* webpackChunkName: "dashboard" */ '@/views/Dashboard.vue')
      },
      {
        path: '/users',
        name: 'UserManagement',
        component: () => import(/* webpackChunkName: "user-management" */ '@/views/UserManagement.vue')
      },
      {
        path: '/data',
        name: 'DataManagement',
        component: () => import(/* webpackChunkName: "data-management" */ '@/views/DataManagement.vue')
      },
      {
        path: '/tasks',
        name: 'TaskManagement',
        component: () => import(/* webpackChunkName: "task-management" */ '@/views/TaskManagement.vue')
      },
      {
        path: '/review',
        name: 'Review',
        component: () => import(/* webpackChunkName: "review" */ '@/views/Review.vue')
      },
      {
        path: '/logs',
        name: 'Logs',
        component: () => import(/* webpackChunkName: "logs" */ '@/views/Logs.vue')
      },
      {
        path: '/my-tasks',
        name: 'MyTasks',
        component: () => import(/* webpackChunkName: "my-tasks" */ '@/views/MyTasks.vue')
      },
      {
        path: '/annotate',
        name: 'Annotate',
        component: () => import(/* webpackChunkName: "annotate" */ '@/views/Annotate.vue')
      },
      {
        path: '/my-annotations',
        name: 'MyAnnotations',
        component: () => import(/* webpackChunkName: "my-annotations" */ '@/views/MyAnnotations.vue')
      },
      {
        path: '/quality',
        name: 'Quality',
        component: () => import('@/views/QualityDashboard.vue'),
        meta: { requiresAuth: true }
 }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
    const token = localStorage.getItem('token')
    if (to.path === '/login') {
        return token ? next('/dashboard') : next()
    }
    if (!token) return next('/login')
    try {
        await request.get('/auth/me')
        next()
    } catch {
        localStorage.removeItem('token')
        next('/login')
    }
})

export default router
