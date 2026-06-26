import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { ViewMode } from '@/types/reservation'
import { VIEW_MODE } from '@/types/reservation'

/**
 * 角色视角 Store
 * 管理顶部切换的当前端（访客/被访人端 ⇄ 门岗核验端），
 * 并保存访客/被访人端的当前操作身份，供「我的预约」「待确认」过滤复用。
 */
export const useRoleStore = defineStore('role', () => {
  // 当前角色视角，默认进入访客 / 被访人端
  const viewMode = ref<ViewMode>(VIEW_MODE.CLIENT)

  // 是否已通过入口页选择身份进入系统（供路由守卫拦截直达 /app）
  const entered = ref(false)

  // 记录用户登录时选择的角色端（锁定后不可更改，需退出重新登录）
  const loggedInMode = ref<ViewMode | null>(null)

  // 访客 / 被访人端当前操作身份（默认取样例访客，后续由角色选择页设置）
  const currentUserName = ref('李伟')
  const currentUserPhone = ref('13800138001')

  /** 是否已登录 */
  const isLoggedIn = computed(() => entered.value && loggedInMode.value !== null)

  /** 切换角色视角（仅在登录时调用，后续不允许随意切换） */
  function switchTo(mode: ViewMode): void {
    viewMode.value = mode
    loggedInMode.value = mode
    entered.value = true
  }

  /** 设置访客 / 被访人端当前操作身份 */
  function setIdentity(name: string, phone: string): void {
    currentUserName.value = name.trim()
    currentUserPhone.value = phone.trim()
  }

  /** 退出登录，返回入口页 */
  function logout(): void {
    viewMode.value = VIEW_MODE.CLIENT
    loggedInMode.value = null
    entered.value = false
    currentUserName.value = '李伟'
    currentUserPhone.value = '13800138001'
  }

  /** 检查是否允许访问指定角色端的页面 */
  function canAccess(mode: ViewMode): boolean {
    // 未登录时不允许访问任何应用页面
    if (!isLoggedIn.value) return false
    // 只能访问自己登录时选择的角色端
    return loggedInMode.value === mode
  }

  return {
    viewMode,
    entered,
    loggedInMode,
    currentUserName,
    currentUserPhone,
    isLoggedIn,
    switchTo,
    setIdentity,
    logout,
    canAccess,
  }
})
