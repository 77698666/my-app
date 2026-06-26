<!--
  门岗核验（F08 核验入口 + F09 核验结果与放行）
  支持扫码 / 凭证码 / 姓名手机号三种方式调出预约，展示核验结果或失败原因，
  并对「已通过」「已到访」预约执行到访登记与离场登记。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-5">
    <header class="mb-4">
      <h1 class="text-xl font-semibold text-gray-900">门岗核验</h1>
      <p class="mt-1 text-sm text-gray-500">调出访客预约，核验身份并登记进出场</p>
    </header>

    <!-- 核验方式 -->
    <section class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4 annot-verify-filter-method">
      <nav class="flex items-center gap-2 mb-4" aria-label="核验方式">
        <button
          v-for="m in methods"
          :key="m.value"
          type="button"
          class="px-3 min-h-[44px] rounded-lg text-sm border transition-colors"
          :class="
            method === m.value
              ? 'bg-blue-600 text-white border-blue-600'
              : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300'
          "
          @click="method = m.value"
        >
          {{ m.label }}
        </button>
      </nav>

      <div class="flex gap-2 annot-verify-filter-query">
        <el-input
          v-model="queryText"
          size="large"
          :placeholder="currentPlaceholder"
          clearable
          @keyup.enter="doQuery"
        />
        <el-button type="primary" size="large" @click="doQuery">查询</el-button>
      </div>

      <!-- 姓名/手机号查询结果列表 -->
      <ul v-if="method === 'search' && searchResults.length > 0" class="mt-3 space-y-2 annot-verify-field-results">
        <li
          v-for="r in searchResults"
          :key="r.id"
          class="rounded-xl border border-gray-100 px-3 py-2.5 cursor-pointer hover:border-blue-200 transition-colors"
          :class="resolved?.id === r.id ? 'border-blue-300 bg-blue-50' : ''"
          @click="select(r)"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="text-sm font-medium text-gray-900">{{ r.visitorName }} · {{ r.phone }}</span>
            <el-tag :type="statusTag(r.status)" size="small">{{ statusLabel(r.status) }}</el-tag>
          </div>
          <div class="text-xs text-gray-500 mt-0.5">被访人：{{ r.host }} ｜ {{ r.visitDate }}</div>
        </li>
      </ul>

      <!-- 查询无结果 -->
      <p v-if="showNoSearchResult" class="mt-3 text-sm text-gray-500 annot-verify-rule-no-result">
        未找到匹配的预约记录，请确认姓名或手机号是否正确
      </p>
    </section>

    <!-- 核验失败原因 -->
    <section
      v-if="failReason"
      class="rounded-2xl bg-red-50 border border-red-100 p-5 mb-4 text-center annot-verify-rule-fail"
    >
      <div class="text-base font-semibold text-red-600">{{ failReason }}</div>
    </section>

    <!-- 核验结果与放行 -->
    <section v-if="resolved && verdict.ok" class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 annot-verify-field-result">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-sm font-semibold text-gray-700">核验通过</h2>
        <el-tag :type="statusTag(resolved.status)" size="small">{{ statusLabel(resolved.status) }}</el-tag>
      </div>

      <dl class="divide-y divide-gray-50">
        <div v-for="row in resultRows" :key="row.label" class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">{{ row.label }}</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ row.value }}</dd>
        </div>
      </dl>

      <!-- 放行操作 -->
      <div class="mt-4 flex flex-wrap gap-2 annot-verify-action-release">
        <el-button
          v-if="resolved.status === RESERVATION_STATUS.APPROVED"
          type="primary"
          size="large"
          @click="onCheckIn"
        >
          到访登记
        </el-button>
        <el-button
          v-if="resolved.status === RESERVATION_STATUS.ARRIVED"
          type="warning"
          size="large"
          @click="onCheckOut"
        >
          离场登记
        </el-button>
        <el-button
          v-if="resolved.hasVehicle && canVehicleAction"
          size="large"
          @click="goVehicleRegister"
        >
          车辆登记
        </el-button>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useReservationStore } from '@/stores/reservation'
import {
  RESERVATION_STATUS,
  RESERVATION_STATUS_LABEL,
  RESERVATION_STATUS_TAG,
} from '@/types/reservation'
import type { Reservation, ReservationStatus, TagType } from '@/types/reservation'

const router = useRouter()
const reservationStore = useReservationStore()

type Method = 'qr' | 'code' | 'search'
const methods: { value: Method; label: string }[] = [
  { value: 'qr', label: '扫码核验' },
  { value: 'code', label: '凭证码核验' },
  { value: 'search', label: '姓名/手机号' },
]

const method = ref<Method>('qr')
const queryText = ref('')
const searched = ref(false)
const searchResults = ref<Reservation[]>([])
const resolved = ref<Reservation | null>(null)
const lookupError = ref('')

const placeholderMap: Record<Method, string> = {
  qr: '扫描或输入访客凭证二维码内容',
  code: '输入访客数字凭证码',
  search: '输入访客姓名或手机号',
}
const currentPlaceholder = computed(() => placeholderMap[method.value])

// 切换核验方式时清空上一次查询状态
watch(method, () => {
  queryText.value = ''
  searched.value = false
  searchResults.value = []
  resolved.value = null
  lookupError.value = ''
})

/** 判断预约来访时间段是否已过期 */
function isExpired(r: Reservation): boolean {
  const end = new Date(`${r.visitDate}T${r.visitTimeEnd}:00`)
  return end.getTime() < Date.now()
}

/** 评估核验结果：通过或具体失败原因 */
const verdict = computed<{ ok: boolean; reason: string }>(() => {
  const r = resolved.value
  if (!r) return { ok: false, reason: '' }
  const s = r.status
  if (
    s === RESERVATION_STATUS.PENDING ||
    s === RESERVATION_STATUS.REJECTED ||
    s === RESERVATION_STATUS.CANCELLED
  ) {
    return { ok: false, reason: '预约未生效' }
  }
  if (s === RESERVATION_STATUS.LEFT) return { ok: false, reason: '该访客已离场' }
  // 已到访不受时间段限制（过期不阻离场）；仅已通过需校验过期
  if (s === RESERVATION_STATUS.APPROVED && isExpired(r)) {
    return { ok: false, reason: '预约已过期' }
  }
  return { ok: true, reason: '' }
})

// 核验失败原因：调出后状态不符 或 未找到
const failReason = computed(() => lookupError.value || (resolved.value ? verdict.value.reason : ''))

// 姓名/手机号查询无结果提示
const showNoSearchResult = computed(
  () => method.value === 'search' && searched.value && searchResults.value.length === 0
)

// 核验通过时展示的字段（随随行 / 驾车动态包含）
const resultRows = computed(() => {
  const r = resolved.value
  if (!r) return []
  const rows = [
    { label: '访客姓名', value: r.visitorName },
    { label: '被访人', value: r.host },
    { label: '来访事由', value: r.reason },
    { label: '来访日期', value: r.visitDate },
    { label: '来访时间段', value: `${r.visitTimeStart}-${r.visitTimeEnd}` },
  ]
  if (r.companionCount > 0) {
    rows.push({ label: '随行人员', value: `${r.companionCount} 人：${r.companions.join('、')}` })
  }
  if (r.hasVehicle) rows.push({ label: '车牌号', value: r.plateNumber || '—' })
  return rows
})

/** 执行查询 */
function doQuery() {
  resolved.value = null
  lookupError.value = ''
  searchResults.value = []
  const key = queryText.value.trim()
  if (!key) {
    searched.value = false
    return
  }
  searched.value = true
  if (method.value === 'qr') {
    resolveOrError(reservationStore.findByQrContent(key))
  } else if (method.value === 'code') {
    resolveOrError(reservationStore.findByCredentialCode(key))
  } else {
    const list = reservationStore.searchByKeyword(key)
    searchResults.value = list
    if (list.length === 1) resolved.value = list[0]
  }
}

/** 扫码 / 凭证码核验：命中即调出，否则提示未找到 */
function resolveOrError(r: Reservation | undefined) {
  if (r) resolved.value = r
  else lookupError.value = '未找到预约'
}

/** 从查询结果列表选定预约 */
function select(r: Reservation) {
  resolved.value = r
}

/** 到访登记 */
function onCheckIn() {
  if (!resolved.value) return
  const result = reservationStore.checkIn(resolved.value.id)
  result.ok ? ElMessage.success(result.message) : ElMessage.warning(result.message)
}

/** 离场登记 */
function onCheckOut() {
  if (!resolved.value) return
  const result = reservationStore.checkOut(resolved.value.id)
  result.ok ? ElMessage.success(result.message) : ElMessage.warning(result.message)
}

/** 是否可进行车辆操作：已通过或已到访 */
const canVehicleAction = computed(() => {
  const s = resolved.value?.status
  return s === RESERVATION_STATUS.APPROVED || s === RESERVATION_STATUS.ARRIVED
})

/** 跳转车辆登记页 */
function goVehicleRegister() {
  if (!resolved.value) return
  router.push({ name: 'vehicle-register', query: { id: resolved.value.id } }).catch(() => {})
}

/** 状态中文标签 */
function statusLabel(status: ReservationStatus): string {
  return RESERVATION_STATUS_LABEL[status]
}

/** 状态标签类型 */
function statusTag(status: ReservationStatus): TagType {
  return RESERVATION_STATUS_TAG[status]
}
</script>
