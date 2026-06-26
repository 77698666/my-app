<!--
  被访人待确认列表（F06 + F07）
  展示与当前被访人相关、状态「待确认」的预约（来访日期升序），
  支持行内确认放行与填写原因拒绝，待办数量实时更新。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-4 sm:py-5">
    <header class="mb-4">
      <h1 class="text-lg sm:text-xl font-semibold text-gray-900">待确认</h1>
      <p v-if="pendingRows.length > 0" class="mt-1 text-sm text-orange-500">
        您有 {{ pendingRows.length }} 条来访请求待处理
      </p>
      <p v-else class="mt-1 text-sm text-gray-500">处理与您相关的来访请求</p>
    </header>

    <!-- 空状态 -->
    <el-empty v-if="pendingRows.length === 0" description="暂无待确认的来访请求" />

    <!-- 待确认卡片列表 -->
    <ul v-else class="space-y-3">
      <li
        v-for="item in pendingRows"
        :key="item.id"
        class="rounded-xl bg-white border border-gray-100 p-4"
      >
        <div class="flex items-start justify-between gap-3">
          <div class="min-w-0">
            <div class="font-medium text-gray-900 truncate">访客：{{ item.visitorName }}</div>
            <div class="mt-1 text-xs text-gray-400">手机号：{{ item.phone }}</div>
          </div>
          <el-tag type="warning" size="small" class="shrink-0">待确认</el-tag>
        </div>
        <p class="mt-1 text-sm text-gray-600 break-all">事由：{{ item.reason }}</p>
        <div class="mt-1 text-sm text-gray-600">
          {{ item.visitDate }} {{ item.visitTimeStart }}-{{ item.visitTimeEnd }}
        </div>
        <div class="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-sm text-gray-500">
          <span>随行 {{ item.companionCount }} 人</span>
          <span>{{ item.hasVehicle ? '驾车' : '未驾车' }}</span>
        </div>

        <div class="mt-3 grid grid-cols-2 gap-2">
          <el-button type="primary" size="large" class="!min-h-[44px]" @click="onConfirm(item.id)">确认</el-button>
          <el-button size="large" class="!min-h-[44px] !ml-0" @click="openReject(item)">拒绝</el-button>
        </div>
      </li>
    </ul>

    <!-- 拒绝原因弹层 -->
    <RejectDialog
      v-model:visible="rejectVisible"
      :visitor-name="rejectTarget?.visitorName ?? ''"
      @submit="onReject"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useReservationStore } from '@/stores/reservation'
import { useRoleStore } from '@/stores/role'
import type { Reservation } from '@/types/reservation'
import RejectDialog from './components/reject-dialog.vue'

const reservationStore = useReservationStore()
const roleStore = useRoleStore()

// 与当前被访人相关的待确认预约（来访日期升序）
const pendingRows = computed(() => reservationStore.pendingForHost(roleStore.currentUserName))

const rejectVisible = ref(false)
const rejectTarget = ref<Reservation | null>(null)

/** 确认来访：通过并生成凭证 */
function onConfirm(id: string) {
  const result = reservationStore.confirmReservation(id)
  if (result.ok) ElMessage.success(result.message)
  else ElMessage.warning(result.message)
}

/** 打开拒绝弹层 */
function openReject(item: Reservation) {
  rejectTarget.value = item
  rejectVisible.value = true
}

/** 提交拒绝原因 */
function onReject(reason: string) {
  const target = rejectTarget.value
  if (!target) return
  const result = reservationStore.rejectReservation(target.id, reason)
  if (result.ok) {
    ElMessage.success(result.message)
    rejectVisible.value = false
    rejectTarget.value = null
  } else {
    ElMessage.warning(result.message)
  }
}
</script>
