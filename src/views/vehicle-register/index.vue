<!--
  车辆进出登记（F10）
  门岗对驾车来访的访客进行独立的车辆进出记录，
  包括核对/修正实际车牌、分配停车位、记录进出时间。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-5">
    <header class="mb-4">
      <h1 class="text-xl font-semibold text-gray-900">车辆进出登记</h1>
      <p class="mt-1 text-sm text-gray-500">查询驾车预约，登记车辆进场或离场</p>
    </header>

    <!-- 查询区域 -->
    <section class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4">
      <h2 class="text-sm font-semibold text-gray-700 mb-3">查询预约</h2>
      <div class="flex gap-2">
        <el-input
          v-model="queryText"
          size="large"
          placeholder="输入预约ID、凭证码或访客手机号"
          clearable
          @keyup.enter="doQuery"
        />
        <el-button type="primary" size="large" @click="doQuery">查询</el-button>
      </div>
      <p v-if="searched && !resolved" class="mt-3 text-sm text-gray-500">
        未找到匹配的预约记录，请确认输入是否正确
      </p>
      <p v-if="notDriving" class="mt-3 text-sm text-orange-500">
        该预约未勾选驾车，无需车辆登记
      </p>
    </section>

    <!-- 车辆信息与操作 -->
    <section v-if="resolved && resolved.hasVehicle" class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-sm font-semibold text-gray-700">预约信息</h2>
        <el-tag :type="vehicleStatusTag" size="small">{{ vehicleStatusLabel }}</el-tag>
      </div>

      <dl class="divide-y divide-gray-50">
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">访客姓名</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.visitorName }}</dd>
        </div>
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">被访人</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.host }}</dd>
        </div>
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">预约车牌</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.plateNumber || '—' }}</dd>
        </div>
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">来访日期</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.visitDate }}</dd>
        </div>
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">来访时间段</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.visitTimeStart }}-{{ resolved.visitTimeEnd }}</dd>
        </div>
      </dl>
    </section>

    <!-- 已进场车辆信息 -->
    <section v-if="resolved?.vehicle" class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4">
      <h2 class="text-sm font-semibold text-gray-700 mb-3">车辆登记信息</h2>
      <dl class="divide-y divide-gray-50">
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">实际车牌</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.vehicle.actualPlate }}</dd>
        </div>
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">进场时间</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.vehicle.enteredAt }}</dd>
        </div>
        <div class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">停车位</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.vehicle.parkingSpot || '—' }}</dd>
        </div>
        <div v-if="resolved.vehicle.exitedAt" class="flex justify-between gap-4 py-2.5">
          <dt class="text-sm text-gray-500 shrink-0">离场时间</dt>
          <dd class="text-sm text-gray-900 text-right break-all">{{ resolved.vehicle.exitedAt }}</dd>
        </div>
      </dl>
    </section>

    <!-- 车辆进场登记表单 -->
    <section v-if="showEntryForm" class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4">
      <h2 class="text-sm font-semibold text-gray-700 mb-3">车辆进场登记</h2>
      <el-form :model="entryForm" label-position="top">
        <el-form-item label="实际车牌">
          <el-input
            v-model="entryForm.actualPlate"
            placeholder="核对或补录实际车牌"
            maxlength="10"
            clearable
          />
        </el-form-item>
        <el-form-item label="停车位">
          <el-input
            v-model="entryForm.parkingSpot"
            placeholder="分配停车位（选填）"
            maxlength="20"
            clearable
          />
        </el-form-item>
      </el-form>
      <el-button type="primary" size="large" @click="onVehicleEnter" class="w-full">
        确认进场登记
      </el-button>
    </section>

    <!-- 车辆离场登记操作 -->
    <section v-if="showExitAction" class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4">
      <h2 class="text-sm font-semibold text-gray-700 mb-3">车辆离场登记</h2>
      <p class="text-sm text-gray-500 mb-3">
        车辆已进场，点击下方按钮登记车辆离场。
      </p>
      <el-button type="warning" size="large" @click="onVehicleExit" class="w-full">
        确认离场登记
      </el-button>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useReservationStore } from '@/stores/reservation'
import type { Reservation } from '@/types/reservation'

const reservationStore = useReservationStore()

const queryText = ref('')
const searched = ref(false)
const resolved = ref<Reservation | null>(null)
const notDriving = ref(false)

const entryForm = ref({ actualPlate: '', parkingSpot: '' })

// 切换查询时重置状态
watch(queryText, () => {
  searched.value = false
  resolved.value = null
  notDriving.value = false
})

/** 车辆状态标签文案 */
const vehicleStatusLabel = computed(() => {
  const v = resolved.value?.vehicle
  if (!v) return '未进场'
  if (v.exitedAt) return '已离场'
  return '已进场'
})

/** 车辆状态标签类型 */
const vehicleStatusTag = computed(() => {
  const v = resolved.value?.vehicle
  if (!v) return 'warning' as const
  if (v.exitedAt) return 'info' as const
  return 'success' as const
})

/** 是否展示进场登记表单：已通过/已到访 + 未进场 */
const showEntryForm = computed(() => {
  const r = resolved.value
  if (!r || !r.hasVehicle) return false
  const s = r.status
  if (s !== 'approved' && s !== 'arrived') return false
  return !r.vehicle || !!r.vehicle.exitedAt
})

/** 是否展示离场登记操作：已进场且未离场 */
const showExitAction = computed(() => {
  const v = resolved.value?.vehicle
  return !!v && !v.exitedAt
})

/** 执行查询 */
function doQuery() {
  resolved.value = null
  notDriving.value = false
  const key = queryText.value.trim()
  if (!key) {
    searched.value = false
    return
  }
  searched.value = true

  // 尝试按凭证码、二维码、ID 依次查找
  let found = reservationStore.findByCredentialCode(key)
  if (!found) found = reservationStore.findByQrContent(key)
  if (!found) found = reservationStore.getById(key)
  // 兜底：按手机号/姓名查，取第一条驾车预约
  if (!found) {
    const list = reservationStore.searchByKeyword(key)
    found = list.find((r) => r.hasVehicle)
  }

  if (!found) return
  if (!found.hasVehicle) {
    notDriving.value = true
    return
  }

  resolved.value = found
  // 预填车牌
  entryForm.value.actualPlate = found.vehicle?.actualPlate || found.plateNumber || ''
  entryForm.value.parkingSpot = found.vehicle?.parkingSpot || ''
}

/** 车辆进场登记 */
function onVehicleEnter() {
  if (!resolved.value) return
  const result = reservationStore.vehicleCheckIn(resolved.value.id, {
    actualPlate: entryForm.value.actualPlate,
    parkingSpot: entryForm.value.parkingSpot,
  })
  if (result.ok) {
    ElMessage.success(result.message)
    // 刷新数据
    resolved.value = reservationStore.getById(resolved.value.id) ?? null
  } else {
    ElMessage.warning(result.message)
  }
}

/** 车辆离场登记 */
function onVehicleExit() {
  const r = resolved.value
  if (!r) return
  ElMessageBox.confirm('确认登记该车辆离场？', '车辆离场登记', {
    confirmButtonText: '确认',
    cancelButtonText: '取消',
    type: 'warning',
  }).then(() => {
    const result = reservationStore.vehicleCheckOut(r.id)
    if (result.ok) {
      ElMessage.success(result.message)
      resolved.value = reservationStore.getById(r.id) ?? null
    } else {
      ElMessage.warning(result.message)
    }
  }).catch(() => { /* 用户取消 */ })
}
</script>
