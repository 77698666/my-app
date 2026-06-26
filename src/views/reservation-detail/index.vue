<!--
  预约详情与凭证（F05）
  展示一条预约的完整信息与状态；「已通过」「已到访」时展示访客通行凭证；
  「待确认」「已通过」时提供取消预约入口。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-4 sm:py-5">
    <button
      type="button"
      class="mb-4 inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-800 transition-colors"
      @click="goBack"
    >
      <el-icon :size="14"><ArrowLeft /></el-icon>
      返回我的预约
    </button>

    <!-- 预约不存在 -->
    <el-empty v-if="!reservation" description="预约不存在或已被移除" />

    <template v-else>
      <!-- 状态标题 -->
      <header class="flex items-start sm:items-center justify-between gap-2 mb-4">
        <h1 class="text-lg sm:text-xl font-semibold text-gray-900">预约详情</h1>
        <el-tag :type="statusTag(reservation.status)" size="large" class="shrink-0">
          {{ statusLabel(reservation.status) }}
        </el-tag>
      </header>

      <!-- 访客凭证（仅已通过 / 已到访） -->
      <section
        v-if="showCredential && reservation.credential"
        class="rounded-xl bg-blue-50 border border-blue-100 p-4 sm:p-5 mb-4 text-center"
      >
        <h2 class="text-sm font-semibold text-blue-700 mb-3">访客通行凭证</h2>
        <div
          class="mx-auto w-40 h-40 sm:w-44 sm:h-44 rounded-xl bg-white border border-blue-200 flex flex-col items-center justify-center p-3"
        >
          <span class="text-xs text-gray-400 mb-1">扫码核验</span>
          <span class="text-[11px] text-gray-700 break-all leading-tight">
            {{ reservation.credential.qrContent }}
          </span>
        </div>
        <div class="mt-4">
          <div class="text-xs text-gray-500">数字凭证码</div>
          <div class="text-2xl font-bold tracking-widest text-gray-900 tabular-nums">
            {{ reservation.credential.code }}
          </div>
        </div>
        <div class="mt-3 text-xs text-gray-500">
          有效时间段：{{ fmtDateTime(reservation.credential.validFrom) }} 至
          {{ fmtDateTime(reservation.credential.validTo) }}
        </div>
      </section>

      <!-- 详情信息 -->
      <section class="rounded-xl bg-white border border-gray-100 p-4 sm:p-5">
        <h2 class="text-sm font-semibold text-gray-700 mb-3">预约信息</h2>
        <dl class="divide-y divide-gray-50">
          <div v-for="row in infoRows" :key="row.label" class="flex flex-col sm:flex-row sm:justify-between gap-1 sm:gap-4 py-2.5">
            <dt class="text-sm text-gray-500 shrink-0">{{ row.label }}</dt>
            <dd class="text-sm text-gray-900 sm:text-right break-all">{{ row.value }}</dd>
          </div>
        </dl>

        <!-- 随行人姓名（随行人数 > 0 时） -->
        <div v-if="reservation.companionCount > 0" class="mt-2 pt-2.5 border-t border-gray-50">
          <div class="text-sm text-gray-500 mb-1">随行人员</div>
          <div class="flex flex-wrap gap-2">
            <el-tag v-for="(name, i) in reservation.companions" :key="i" type="info" size="small">
              {{ name }}
            </el-tag>
          </div>
        </div>

        <!-- 拒绝原因（仅已拒绝） -->
        <div
          v-if="reservation.status === RESERVATION_STATUS.REJECTED"
          class="mt-2 pt-2.5 border-t border-gray-50"
        >
          <div class="text-sm text-gray-500 mb-1">拒绝原因</div>
          <p class="text-sm text-red-600 break-all">{{ reservation.rejectReason }}</p>
        </div>
      </section>

      <!-- 取消预约（仅待确认 / 已通过） -->
      <div v-if="canCancel" class="sticky bottom-[calc(4.5rem+env(safe-area-inset-bottom))] z-20 -mx-4 mt-4 bg-gray-50/95 px-4 py-3 sm:static sm:mx-0 sm:bg-transparent sm:px-0 sm:py-0">
        <el-button
          type="danger"
          size="large"
          plain
          class="w-full !min-h-[44px]"
          :loading="cancelling"
          @click="onCancel"
        >
          取消预约
        </el-button>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useReservationStore } from '@/stores/reservation'
import {
  RESERVATION_STATUS,
  RESERVATION_STATUS_LABEL,
  RESERVATION_STATUS_TAG,
} from '@/types/reservation'
import type { ReservationStatus, TagType } from '@/types/reservation'

const route = useRoute()
const router = useRouter()
const reservationStore = useReservationStore()
const cancelling = ref(false)

// 当前预约（响应式跟随 Store 数据）
const reservation = computed(() => reservationStore.getById(String(route.params.id)))

// 凭证仅在「已通过」「已到访」展示
const showCredential = computed(
  () =>
    reservation.value?.status === RESERVATION_STATUS.APPROVED ||
    reservation.value?.status === RESERVATION_STATUS.ARRIVED
)

// 取消入口仅在「待确认」「已通过」展示
const canCancel = computed(
  () =>
    reservation.value?.status === RESERVATION_STATUS.PENDING ||
    reservation.value?.status === RESERVATION_STATUS.APPROVED
)

// 详情字段（随驾车情况动态包含车牌号）
const infoRows = computed(() => {
  const r = reservation.value
  if (!r) return []
  const rows = [
    { label: '访客姓名', value: r.visitorName },
    { label: '手机号', value: r.phone },
    { label: '被访人', value: r.host },
    { label: '来访事由', value: r.reason },
    { label: '来访日期', value: r.visitDate },
    { label: '来访时间段', value: `${r.visitTimeStart}-${r.visitTimeEnd}` },
    { label: '随行人数', value: String(r.companionCount) },
    { label: '是否驾车', value: r.hasVehicle ? '是' : '否' },
  ]
  if (r.hasVehicle) rows.push({ label: '车牌号', value: r.plateNumber || '—' })
  return rows
})

/** 返回我的预约列表 */
function goBack() {
  router.push({ name: 'my-reservations' })
}

/** 取消预约（二次确认） */
async function onCancel() {
  const r = reservation.value
  if (!r) return
  try {
    await ElMessageBox.confirm('确定取消该预约吗？取消后不可恢复', '取消预约', {
      type: 'warning',
      confirmButtonText: '确定取消',
      cancelButtonText: '再想想',
    })
  } catch {
    return // 用户放弃取消，留在详情页
  }
  cancelling.value = true
  try {
    const result = reservationStore.cancelReservation(r.id)
    if (result.ok) {
      ElMessage.success(result.message)
      router.push({ name: 'my-reservations' })
    } else {
      ElMessage.warning(result.message)
    }
  } finally {
    cancelling.value = false
  }
}

/** 状态中文标签 */
function statusLabel(status: ReservationStatus): string {
  return RESERVATION_STATUS_LABEL[status]
}

/** 状态标签类型 */
function statusTag(status: ReservationStatus): TagType {
  return RESERVATION_STATUS_TAG[status]
}

/** 格式化 ISO 时间为「YYYY-MM-DD HH:mm」 */
function fmtDateTime(iso: string): string {
  if (!iso) return '-'
  return iso.replace('T', ' ').slice(0, 16)
}
</script>
