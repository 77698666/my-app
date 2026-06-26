<!--
  当日进出记录（F11）
  供门岗查阅当日所有访客进出及车辆进出的汇总记录，只读展示。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-5">
    <header class="mb-4">
      <h1 class="text-xl font-semibold text-gray-900">当日进出记录</h1>
      <p class="mt-1 text-sm text-gray-500">{{ today }} 访客与车辆进出汇总</p>
    </header>

    <!-- 访客进出记录 -->
    <section class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5 mb-4">
      <h2 class="text-sm font-semibold text-gray-700 mb-3">访客进出记录</h2>
      <el-table
        :data="reservationStore.todayVisitorRecords"
        border
        stripe
        size="small"
        empty-text="今日暂无访客进出记录"
      >
        <el-table-column prop="visitorName" label="访客姓名" min-width="80" show-overflow-tooltip />
        <el-table-column prop="host" label="被访人" min-width="80" show-overflow-tooltip />
        <el-table-column label="到访时间" min-width="140" show-overflow-tooltip>
          <template #default="{ row }">{{ row.arrivedAt || '-' }}</template>
        </el-table-column>
        <el-table-column label="离场时间" min-width="140" show-overflow-tooltip>
          <template #default="{ row }">{{ row.leftAt || '-' }}</template>
        </el-table-column>
        <el-table-column label="预约状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="statusTag(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <!-- 车辆进出记录 -->
    <section class="rounded-2xl bg-white border border-gray-100 p-4 sm:p-5">
      <h2 class="text-sm font-semibold text-gray-700 mb-3">车辆进出记录</h2>
      <el-table
        :data="vehicleRecords"
        border
        stripe
        size="small"
        empty-text="今日暂无车辆进出记录"
      >
        <el-table-column prop="actualPlate" label="车牌号" min-width="100" show-overflow-tooltip />
        <el-table-column prop="visitorName" label="所属访客" min-width="80" show-overflow-tooltip />
        <el-table-column prop="enteredAt" label="进场时间" min-width="140" show-overflow-tooltip />
        <el-table-column label="离场时间" min-width="140" show-overflow-tooltip>
          <template #default="{ row }">{{ row.exitedAt || '-' }}</template>
        </el-table-column>
        <el-table-column label="停车位" min-width="80" show-overflow-tooltip>
          <template #default="{ row }">{{ row.parkingSpot || '-' }}</template>
        </el-table-column>
      </el-table>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useReservationStore } from '@/stores/reservation'
import {
  RESERVATION_STATUS_LABEL,
  RESERVATION_STATUS_TAG,
} from '@/types/reservation'
import type { ReservationStatus, TagType } from '@/types/reservation'

const reservationStore = useReservationStore()

/** 今日日期文案 */
const today = computed(() => {
  const d = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
})

/** 车辆进出记录：从 todayVehicleRecords 展平为表格行 */
const vehicleRecords = computed(() =>
  reservationStore.todayVehicleRecords
    .filter((r) => r.vehicle != null)
    .map((r) => ({
      actualPlate: r.vehicle!.actualPlate,
      visitorName: r.visitorName,
      enteredAt: r.vehicle!.enteredAt,
      exitedAt: r.vehicle!.exitedAt,
      parkingSpot: r.vehicle!.parkingSpot,
    }))
)

/** 状态中文标签 */
function statusLabel(status: ReservationStatus): string {
  return RESERVATION_STATUS_LABEL[status]
}

/** 状态标签类型 */
function statusTag(status: ReservationStatus): TagType {
  return RESERVATION_STATUS_TAG[status]
}
</script>
