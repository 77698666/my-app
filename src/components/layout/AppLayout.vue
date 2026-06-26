<!--
  物业访客预约系统 - 访客/门岗应用壳
  访客端在移动端显示底部导航，门岗端保持桌面导航。
-->
<template>
  <div class="min-h-screen flex flex-col bg-gray-50" :class="shellClass">
    <header class="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-gray-100">
      <div class="mx-auto max-w-6xl px-4 sm:px-6 py-3 flex items-center justify-between gap-3">
        <div class="flex items-center gap-2 min-w-0">
          <div
            class="w-8 h-8 rounded-lg text-white text-sm font-bold shrink-0 flex items-center justify-center"
            :class="roleStore.loggedInMode === VIEW_MODE.GUARD ? 'bg-orange-500' : 'bg-blue-600'"
            aria-hidden="true"
          >
            {{ roleStore.loggedInMode === VIEW_MODE.GUARD ? '守' : '访' }}
          </div>
          <div class="min-w-0">
            <div class="font-semibold text-gray-900 text-sm sm:text-base truncate">物业访客预约系统</div>
            <div class="text-[11px] text-gray-500 truncate sm:hidden">{{ currentRoleLabel }}</div>
          </div>
        </div>

        <div class="flex items-center gap-3 shrink-0">
          <div class="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-gray-50 border border-gray-200">
            <div
              class="w-2 h-2 rounded-full"
              :class="roleStore.loggedInMode === VIEW_MODE.GUARD ? 'bg-orange-500' : 'bg-blue-600'"
            ></div>
            <span class="text-xs sm:text-sm text-gray-600">{{ currentRoleLabel }}</span>
            <span v-if="roleStore.loggedInMode === VIEW_MODE.CLIENT" class="text-xs text-gray-400">
              ({{ roleStore.currentUserName }})
            </span>
          </div>
          <button
            type="button"
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs sm:text-sm text-gray-500 hover:text-red-600 hover:bg-red-50 border border-gray-200 hover:border-red-200 transition-colors"
            @click="onLogout"
          >
            <el-icon class="text-sm"><SwitchButton /></el-icon>
            <span class="hidden sm:inline">退出登录</span>
          </button>
        </div>
      </div>

      <div class="mx-auto max-w-6xl px-2 sm:px-6 hidden md:block">
        <nav class="flex items-center gap-1 overflow-x-auto" aria-label="功能导航">
          <RouterLink
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            class="px-3 py-2.5 text-sm text-gray-500 whitespace-nowrap border-b-2 border-transparent transition-colors hover:text-gray-800"
            active-class="!text-blue-600 !border-blue-600 font-medium"
            :exact-active-class="item.exact ? '!text-blue-600 !border-blue-600 font-medium' : ''"
          >
            {{ item.label }}
            <span
              v-if="item.badge === 'pending' && pendingCount > 0"
              class="ml-1 inline-flex items-center justify-center min-w-[18px] h-[18px] px-1 rounded-full bg-orange-500 text-white text-[11px] align-middle"
            >
              {{ pendingCount }}
            </span>
          </RouterLink>
        </nav>
      </div>
      <div v-if="!isMobileClient" class="mx-auto max-w-6xl px-2 sm:px-6 md:hidden">
        <nav class="flex items-center gap-1 overflow-x-auto" aria-label="移动端功能导航">
          <RouterLink
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            class="px-3 py-2.5 text-sm text-gray-500 whitespace-nowrap border-b-2 border-transparent transition-colors hover:text-gray-800"
            active-class="!text-blue-600 !border-blue-600 font-medium"
            :exact-active-class="item.exact ? '!text-blue-600 !border-blue-600 font-medium' : ''"
          >
            {{ item.label }}
            <span
              v-if="item.badge === 'pending' && pendingCount > 0"
              class="ml-1 inline-flex items-center justify-center min-w-[18px] h-[18px] px-1 rounded-full bg-orange-500 text-white text-[11px] align-middle"
            >
              {{ pendingCount }}
            </span>
          </RouterLink>
        </nav>
      </div>
    </header>

    <main class="flex-1">
      <RouterView />
    </main>

    <nav
      v-if="isMobileClient"
      class="fixed inset-x-0 bottom-0 z-50 border-t border-gray-200 bg-white/96 backdrop-blur md:hidden pb-[env(safe-area-inset-bottom)]"
      aria-label="移动端导航"
    >
      <div class="grid grid-cols-4 max-w-6xl mx-auto">
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="relative flex min-h-[64px] flex-col items-center justify-center gap-1 px-1 py-2 text-[11px] text-gray-500 transition-colors"
          active-class="text-blue-600"
          :exact-active-class="item.exact ? 'text-blue-600' : ''"
        >
          <el-icon :size="18">
            <component :is="item.icon" />
          </el-icon>
          <span class="leading-none">{{ item.label }}</span>
          <span
            v-if="item.badge === 'pending' && pendingCount > 0"
            class="absolute right-[calc(50%-18px)] top-2 inline-flex min-w-[16px] h-4 items-center justify-center rounded-full bg-orange-500 px-1 text-[10px] leading-none text-white"
          >
            {{ pendingCount > 99 ? '99+' : pendingCount }}
          </span>
        </RouterLink>
      </div>
    </nav>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import {
  Calendar,
  EditPen,
  Grid,
  List,
  Memo,
  SwitchButton,
  Tickets,
} from '@element-plus/icons-vue'
import { useReservationStore } from '@/stores/reservation'
import { useRoleStore } from '@/stores/role'
import { VIEW_MODE, VIEW_MODE_LABEL } from '@/types/reservation'
import type { ViewMode } from '@/types/reservation'

const router = useRouter()
const roleStore = useRoleStore()
const reservationStore = useReservationStore()

const currentRoleLabel = computed(() =>
  roleStore.loggedInMode ? VIEW_MODE_LABEL[roleStore.loggedInMode] : '未登录'
)

type NavItem = {
  label: string
  to: string
  exact?: boolean
  badge?: 'pending'
  icon: typeof Grid
}

const NAV: Record<ViewMode, NavItem[]> = {
  client: [
    { label: '工作台', to: '/app', exact: true, icon: Grid },
    { label: '发起预约', to: '/app/reserve', icon: EditPen },
    { label: '我的预约', to: '/app/my-reservations', icon: Tickets },
    { label: '待确认', to: '/app/host-pending', badge: 'pending', icon: Memo },
  ],
  guard: [
    { label: '工作台', to: '/app', exact: true, icon: Grid },
    { label: '核验', to: '/app/verify', icon: Tickets },
    { label: '车辆登记', to: '/app/vehicle-register', icon: Calendar },
    { label: '当日记录', to: '/app/daily-records', icon: List },
  ],
}

const navItems = computed(() =>
  roleStore.loggedInMode ? NAV[roleStore.loggedInMode] : NAV[VIEW_MODE.CLIENT]
)
const isMobileClient = computed(() => roleStore.loggedInMode === VIEW_MODE.CLIENT)
const shellClass = computed(() => (isMobileClient.value ? 'pb-[calc(4.5rem+env(safe-area-inset-bottom))]' : ''))

const pendingCount = computed(() =>
  roleStore.loggedInMode === VIEW_MODE.CLIENT
    ? reservationStore.pendingForHost(roleStore.currentUserName).length
    : 0
)

/** 退出登录 */
async function onLogout() {
  try {
    await ElMessageBox.confirm('确定退出登录吗？退出后需要重新选择身份进入系统。', '退出登录', {
      confirmButtonText: '确定退出',
      cancelButtonText: '取消',
      type: 'warning',
    })
    roleStore.logout()
    router.push('/')
  } catch {
    // 用户取消
  }
}
</script>
