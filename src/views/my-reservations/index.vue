<!--
  我的预约列表（F04）
  展示本人发起的预约（创建时间倒序），支持按预约状态单选筛选与分页。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-4 sm:py-5">
    <header class="mb-4">
      <h1 class="text-lg sm:text-xl font-semibold text-gray-900">我的预约</h1>
      <p class="mt-1 text-sm text-gray-500">查看本人发起的预约记录</p>
    </header>

    <!-- 状态筛选 -->
    <nav class="flex items-center gap-2 overflow-x-auto pb-2 mb-1 -mx-4 px-4 sm:mx-0 sm:px-0" aria-label="预约状态筛选">
      <button
        v-for="opt in statusOptions"
        :key="opt.value"
        type="button"
        class="px-3 min-h-[36px] rounded-full text-sm whitespace-nowrap border transition-colors shrink-0"
        :class="
          selectedStatus === opt.value
            ? 'bg-blue-600 text-white border-blue-600'
            : 'bg-white text-gray-600 border-gray-200 hover:border-gray-300'
        "
        @click="selectedStatus = opt.value"
      >
        {{ opt.label }}
      </button>
    </nav>

    <!-- 空状态 -->
    <el-empty v-if="total === 0" description="暂无预约记录" />

    <!-- 预约卡片列表 -->
    <ul v-else class="space-y-3">
      <li
        v-for="item in pagedRows"
        :key="item.id"
        class="rounded-xl bg-white border border-gray-100 p-4 cursor-pointer transition-colors hover:border-blue-200"
        @click="goDetail(item.id)"
      >
        <div class="flex items-center justify-between gap-2">
          <span class="font-medium text-gray-900 truncate">被访人：{{ item.host }}</span>
          <el-tag :type="statusTag(item.status)" size="small">{{ statusLabel(item.status) }}</el-tag>
        </div>
        <p class="mt-2 text-sm text-gray-600 line-clamp-1">事由：{{ item.reason }}</p>
        <div class="mt-1 text-sm text-gray-600">
          {{ item.visitDate }} {{ item.visitTimeStart }}-{{ item.visitTimeEnd }}
        </div>
        <div class="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-gray-500">
          <span>随行 {{ item.companionCount }} 人</span>
          <span>{{ item.hasVehicle ? '驾车' : '未驾车' }}</span>
        </div>
        <div class="mt-2 text-xs text-gray-400">提交于 {{ fmtDateTime(item.createdAt) }}</div>
      </li>
    </ul>

    <!-- 分页 -->
    <div v-if="total > 0" class="mt-5 flex justify-center overflow-x-auto">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        size="small"
        layout="prev, pager, next"
        background
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useReservationStore } from '@/stores/reservation'
import { useRoleStore } from '@/stores/role'
import {
  RESERVATION_STATUS,
  RESERVATION_STATUS_LABEL,
  RESERVATION_STATUS_TAG,
} from '@/types/reservation'
import type { ReservationStatus, TagType } from '@/types/reservation'

const router = useRouter()
const reservationStore = useReservationStore()
const roleStore = useRoleStore()

// 状态筛选项：「全部」+ 6 种预约状态
type StatusFilter = ReservationStatus | 'all'
const statusOptions: { label: string; value: StatusFilter }[] = [
  { label: '全部', value: 'all' },
  { label: RESERVATION_STATUS_LABEL.pending, value: RESERVATION_STATUS.PENDING },
  { label: RESERVATION_STATUS_LABEL.approved, value: RESERVATION_STATUS.APPROVED },
  { label: RESERVATION_STATUS_LABEL.rejected, value: RESERVATION_STATUS.REJECTED },
  { label: RESERVATION_STATUS_LABEL.arrived, value: RESERVATION_STATUS.ARRIVED },
  { label: RESERVATION_STATUS_LABEL.left, value: RESERVATION_STATUS.LEFT },
  { label: RESERVATION_STATUS_LABEL.cancelled, value: RESERVATION_STATUS.CANCELLED },
]

const selectedStatus = ref<StatusFilter>('all')
const page = ref(1)
const pageSize = ref(10)

// 本人全部预约（按手机号，创建时间倒序）
const myRows = computed(() => reservationStore.myReservations(roleStore.currentUserPhone))

// 按状态筛选后的结果
const filteredRows = computed(() =>
  selectedStatus.value === 'all'
    ? myRows.value
    : myRows.value.filter((r) => r.status === selectedStatus.value)
)

const total = computed(() => filteredRows.value.length)

// 当前页数据
const pagedRows = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return filteredRows.value.slice(start, start + pageSize.value)
})

// 切换筛选或每页数量时回到第 1 页
watch([selectedStatus, pageSize], () => {
  page.value = 1
})

// 数据量缩减导致当前页越界时，回收到最后一页
watch(total, (newTotal) => {
  const maxPage = Math.ceil(newTotal / pageSize.value) || 1
  if (page.value > maxPage) page.value = maxPage
})

/** 进入预约详情 */
function goDetail(id: string) {
  router.push({ name: 'reservation-detail', params: { id } })
}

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

<style scoped>
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
