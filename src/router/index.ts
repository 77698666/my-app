import { createRouter, createWebHistory } from 'vue-router'
import { useRoleStore } from '@/stores/role'
import { VIEW_MODE } from '@/types/reservation'

/** 门岗端专属路由名称集合 */
const GUARD_ROUTES = new Set(['verify', 'vehicle-register', 'daily-records'])

/** 访客/被访人端专属路由名称集合 */
const CLIENT_ROUTES = new Set(['reserve', 'my-reservations', 'reservation-detail', 'host-pending'])

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'entry',
      component: () => import('@/views/entry/index.vue'),
    },
    {
      path: '/app',
      component: () => import('@/components/layout/AppLayout.vue'),
      // 未通过入口页选择身份时，拦截直达 /app，重定向回入口
      beforeEnter: () => {
        const roleStore = useRoleStore()
        if (!roleStore.entered) return { name: 'entry' }
      },
      children: [
        {
          path: '',
          name: 'workbench',
          component: () => import('@/views/workbench/index.vue'),
        },
        {
          path: 'reserve',
          name: 'reserve',
          component: () => import('@/views/reserve/index.vue'),
        },
        {
          path: 'my-reservations',
          name: 'my-reservations',
          component: () => import('@/views/my-reservations/index.vue'),
        },
        {
          path: 'reservation/:id',
          name: 'reservation-detail',
          component: () => import('@/views/reservation-detail/index.vue'),
        },
        {
          path: 'host-pending',
          name: 'host-pending',
          component: () => import('@/views/host-pending/index.vue'),
        },
        {
          path: 'verify',
          name: 'verify',
          component: () => import('@/views/verify/index.vue'),
        },
        {
          path: 'vehicle-register',
          name: 'vehicle-register',
          component: () => import('@/views/vehicle-register/index.vue'),
        },
        {
          path: 'daily-records',
          name: 'daily-records',
          component: () => import('@/views/daily-records/index.vue'),
        },
      ],
    },
  ],
  scrollBehavior(_, __, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

/** 路由守卫：检查角色权限 */
router.beforeEach((to) => {
  const roleStore = useRoleStore()

  // 未登录或入口页，允许访问
  if (!roleStore.isLoggedIn || to.name === 'entry') return true

  // 工作台页面，两端都可访问
  if (to.name === 'workbench') return true

  const routeName = to.name as string

  // 门岗端用户访问访客端专属页面，重定向到工作台
  if (roleStore.loggedInMode === VIEW_MODE.GUARD && CLIENT_ROUTES.has(routeName)) {
    return { name: 'workbench' }
  }

  // 访客端用户访问门岗端专属页面，重定向到工作台
  if (roleStore.loggedInMode === VIEW_MODE.CLIENT && GUARD_ROUTES.has(routeName)) {
    return { name: 'workbench' }
  }

  return true
})

export default router
