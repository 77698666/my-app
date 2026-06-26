<!--
  工作台 / 概览页（F01 基础落地页）
  根据顶部切换的当前端展示对应数据概览，验证 Pinia 预约 Store 与角色切换布局已打通。
-->
<template>
  <div class="mx-auto max-w-6xl px-4 sm:px-6 py-4 sm:py-5 space-y-5">
    <!-- 标题区 -->
    <header>
      <h1 class="text-lg sm:text-xl font-semibold text-gray-900">{{ viewLabel }}</h1>
      <p class="mt-1 text-sm text-gray-500">{{ subtitle }}</p>
    </header>

    <!-- 概览统计 -->
    <section class="rounded-xl bg-white border border-gray-100 p-4 sm:p-5">
      <h2 class="text-sm font-semibold text-gray-700 mb-4">{{ statTitle }}</h2>
      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        <div
          v-for="stat in stats"
          :key="stat.label"
          class="rounded-xl bg-gray-50 px-3 py-3 text-center min-h-[72px]"
        >
          <div class="text-2xl font-bold text-gray-900 tabular-nums">{{ stat.value }}</div>
          <div class="mt-1 text-xs text-gray-500">{{ stat.label }}</div>
        </div>
      </div>
    </section>

    <!-- 数据列表 -->
    <section class="rounded-xl bg-white border border-gray-100 p-4 sm:p-5">
      <h2 class="text-sm font-semibold text-gray-700 mb-4">{{ tableTitle }}</h2>

      <!-- 访客 / 被访人端：系统预约概览 -->
      <template v-if="isClient">
        <div class="space-y-3 md:hidden">
          <el-empty v-if="clientRows.length === 0" description="暂无预约记录" />
          <article
            v-for="row in clientRows"
            :key="row.id"
            class="rounded-xl border border-gray-100 bg-white p-4"
          >
            <div class="flex items-start justify-between gap-3">
              <div class="min-w-0">
                <div class="font-medium text-gray-900 truncate">{{ row.host }}</div>
                <div class="mt-1 text-sm text-gray-500 line-clamp-1">{{ row.reason }}</div>
              </div>
              <el-tag :type="statusTag(row.status)" size="small" class="shrink-0">{{ statusLabel(row.status) }}</el-tag>
            </div>
            <div class="mt-2 text-sm text-gray-600">
              {{ row.visitDate }} {{ row.visitTimeStart }}-{{ row.visitTimeEnd }}
            </div>
            <div class="mt-1 text-xs text-gray-400">创建于 {{ fmtDateTime(row.createdAt) }}</div>
          </article>
        </div>
        <el-table class="hidden md:block" :data="clientRows" border stripe size="small" empty-text="暂无预约记录">
          <el-table-column prop="host" label="被访人" min-width="90" show-overflow-tooltip />
          <el-table-column prop="reason" label="来访事由" min-width="120" show-overflow-tooltip />
          <el-table-column prop="visitDate" label="来访日期" min-width="110" />
          <el-table-column label="来访时间段" min-width="120">
            <template #default="{ row }">{{ row.visitTimeStart }}-{{ row.visitTimeEnd }}</template>
          </el-table-column>
          <el-table-column label="状态" width="96">
            <template #default="{ row }">
              <el-tag :type="statusTag(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="创建时间" min-width="150">
            <template #default="{ row }">{{ fmtDateTime(row.createdAt) }}</template>
          </el-table-column>
        </el-table>
      </template>

      <!-- 门岗核验端：今日访客进出记录 -->
      <template v-else>
        <div class="space-y-3 md:hidden">
          <el-empty v-if="guardRows.length === 0" description="今日暂无访客进出记录" />
          <article
            v-for="row in guardRows"
            :key="row.id"
            class="rounded-xl border border-gray-100 bg-white p-4"
          >
            <div class="flex items-start justify-between gap-3">
              <div class="min-w-0">
                <div class="font-medium text-gray-900 truncate">{{ row.visitorName }}</div>
                <div class="mt-1 text-sm text-gray-500 truncate">被访人：{{ row.host }}</div>
              </div>
              <el-tag :type="statusTag(row.status)" size="small" class="shrink-0">{{ statusLabel(row.status) }}</el-tag>
            </div>
            <div class="mt-2 text-sm text-gray-600">
              到访：{{ fmtDateTime(row.arrivedAt) }}
            </div>
            <div class="mt-1 text-sm text-gray-600">
              离场：{{ fmtDateTime(row.leftAt) }}
            </div>
          </article>
        </div>
        <el-table class="hidden md:block" :data="guardRows" border stripe size="small" empty-text="今日暂无访客进出记录">
          <el-table-column prop="visitorName" label="访客姓名" min-width="100" show-overflow-tooltip />
          <el-table-column prop="host" label="被访人" min-width="90" show-overflow-tooltip />
          <el-table-column label="到访时间" min-width="150">
            <template #default="{ row }">{{ fmtDateTime(row.arrivedAt) }}</template>
          </el-table-column>
          <el-table-column label="离场时间" min-width="150">
            <template #default="{ row }">{{ fmtDateTime(row.leftAt) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="96">
            <template #default="{ row }">
              <el-tag :type="statusTag(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useReservationStore } from '@/stores/reservation'
import { useRoleStore } from '@/stores/role'
import {
  RESERVATION_STATUS_LABEL,
  RESERVATION_STATUS_TAG,
  VIEW_MODE,
  VIEW_MODE_LABEL,
} from '@/types/reservation'
import type { ReservationStatus, TagType } from '@/types/reservation'

const reservationStore = useReservationStore()
const roleStore = useRoleStore()
const { countByStatus, sortedByCreatedDesc, todayVisitorRecords, todayVehicleRecords } =
  storeToRefs(reservationStore)

/** 当前是否为访客 / 被访人端 */
const isClient = computed(() => roleStore.viewMode === VIEW_MODE.CLIENT)

const viewLabel = computed(() =>
  isClient.value ? VIEW_MODE_LABEL.client : VIEW_MODE_LABEL.guard
)
const subtitle = computed(() =>
  isClient.value
    ? '在线发起来访预约、查看预约状态与通行凭证'
    : '核验访客身份、登记进出场与车辆，查看当日记录'
)

const statTitle = computed(() => (isClient.value ? '预约状态概览' : '今日核验概览'))
const tableTitle = computed(() => (isClient.value ? '系统预约概览' : '今日访客进出记录'))

/** 概览统计指标，随当前端切换 */
const stats = computed(() => {
  if (isClient.value) {
    const c = countByStatus.value
    return [
      { label: '待确认', value: c.pending },
      { label: '已通过', value: c.approved },
      { label: '已到访', value: c.arrived },
      { label: '已离场', value: c.left },
      { label: '已拒绝', value: c.rejected },
      { label: '已取消', value: c.cancelled },
    ]
  }
  const today = todayVisitorRecords.value
  return [
    { label: '待核验', value: countByStatus.value.approved },
    { label: '今日到访', value: today.filter((r) => r.arrivedAt).length },
    { label: '今日离场', value: today.filter((r) => r.leftAt).length },
    { label: '今日车辆', value: todayVehicleRecords.value.length },
  ]
})

const clientRows = computed(() => sortedByCreatedDesc.value)
const guardRows = computed(() => todayVisitorRecords.value)

/** 状态中文标签 */
function statusLabel(status: ReservationStatus): string {
  return RESERVATION_STATUS_LABEL[status]
}

/** 状态标签类型 */
function statusTag(status: ReservationStatus): TagType {
  return RESERVATION_STATUS_TAG[status]
}

/** 格式化 ISO 时间为「YYYY-MM-DD HH:mm」，空值显示「-」 */
function fmtDateTime(iso: string): string {
  if (!iso) return '-'
  return iso.replace('T', ' ').slice(0, 16)
}
</script>
