import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type {
  ActionResult,
  Credential,
  Reservation,
  ReservationInput,
  ReservationStatus,
} from '@/types/reservation'
import { RESERVATION_STATUS } from '@/types/reservation'
import { INITIAL_RESERVATIONS } from '@/mock/reservation'

/** 深拷贝初始数据，避免直接改动模块顶层常量 */
function cloneInitial(): Reservation[] {
  return JSON.parse(JSON.stringify(INITIAL_RESERVATIONS)) as Reservation[]
}

/** 当前时刻 ISO 字符串（精确到秒，去掉毫秒与时区后缀） */
function nowIso(): string {
  const d = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return (
    `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}` +
    `T${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
  )
}

/** 取 ISO 字符串的日期部分（YYYY-MM-DD），空值返回空串 */
function dateOf(iso: string): string {
  return iso ? iso.slice(0, 10) : ''
}

/** 今日日期 YYYY-MM-DD */
function todayStr(): string {
  return dateOf(nowIso())
}

/** 生成 6 位数字凭证码 */
function genCredentialCode(): string {
  return String(Math.floor(100000 + Math.random() * 900000))
}

/** 依据预约生成访客凭证 */
function buildCredential(r: Reservation): Credential {
  const code = genCredentialCode()
  return {
    code,
    qrContent: `VISIT-${r.id}-${code}`,
    validFrom: `${r.visitDate}T${r.visitTimeStart}:00`,
    validTo: `${r.visitDate}T${r.visitTimeEnd}:00`,
  }
}

/**
 * 预约数据 Store（纯前端内存驱动）
 * 统一管理一条预约从提交、确认、凭证到门岗核验放行的全状态流转，
 * 状态变更即时反映到所有引用方（访客端 / 被访人端 / 门岗端）。
 */
export const useReservationStore = defineStore('reservation', () => {
  // ===== 状态 =====
  const reservations = ref<Reservation[]>(cloneInitial())
  // 预约 ID 自增序号（接续初始数据数量，纯内存）
  let idSeq = INITIAL_RESERVATIONS.length

  // ===== Getters =====
  /** 按创建时间倒序的全部预约 */
  const sortedByCreatedDesc = computed(() =>
    [...reservations.value].sort((a, b) => b.createdAt.localeCompare(a.createdAt))
  )

  /** 各状态数量统计 */
  const countByStatus = computed<Record<ReservationStatus, number>>(() => {
    const init: Record<ReservationStatus, number> = {
      pending: 0,
      approved: 0,
      rejected: 0,
      arrived: 0,
      left: 0,
      cancelled: 0,
    }
    return reservations.value.reduce((acc, r) => {
      acc[r.status] += 1
      return acc
    }, init)
  })

  /** 今日访客进出记录（已到访 / 已离场，且到访或离场发生在今日） */
  const todayVisitorRecords = computed(() => {
    const today = todayStr()
    return reservations.value.filter(
      (r) =>
        (r.status === RESERVATION_STATUS.ARRIVED || r.status === RESERVATION_STATUS.LEFT) &&
        (dateOf(r.arrivedAt) === today || dateOf(r.leftAt) === today)
    )
  })

  /** 今日车辆进出记录（已登记进场，且进场或离场发生在今日） */
  const todayVehicleRecords = computed(() => {
    const today = todayStr()
    return reservations.value.filter(
      (r) =>
        r.vehicle !== null &&
        (dateOf(r.vehicle.enteredAt) === today || dateOf(r.vehicle.exitedAt) === today)
    )
  })

  // ===== 查询助手 =====
  /** 按 ID 查询预约 */
  function getById(id: string): Reservation | undefined {
    return reservations.value.find((r) => r.id === id)
  }

  /** 按手机号查询本人发起的预约（创建时间倒序） */
  function myReservations(phone: string): Reservation[] {
    return sortedByCreatedDesc.value.filter((r) => r.phone === phone)
  }

  /** 按被访人姓名查询待确认预约（来访日期升序） */
  function pendingForHost(host: string): Reservation[] {
    return reservations.value
      .filter((r) => r.host === host && r.status === RESERVATION_STATUS.PENDING)
      .sort((a, b) => a.visitDate.localeCompare(b.visitDate))
  }

  /** 按数字凭证码查询预约 */
  function findByCredentialCode(code: string): Reservation | undefined {
    const key = code.trim()
    if (!key) return undefined
    return reservations.value.find((r) => r.credential?.code === key)
  }

  /** 按二维码内容查询预约 */
  function findByQrContent(content: string): Reservation | undefined {
    const key = content.trim()
    if (!key) return undefined
    return reservations.value.find((r) => r.credential?.qrContent === key)
  }

  /** 按访客姓名或手机号模糊查询（支持同名 / 同号多条） */
  function searchByKeyword(keyword: string): Reservation[] {
    const key = keyword.trim()
    if (!key) return []
    return sortedByCreatedDesc.value.filter(
      (r) => r.visitorName.includes(key) || r.phone.includes(key)
    )
  }

  // ===== Actions：状态流转 =====
  /** 发起预约：生成「待确认」预约并置于列表首位 */
  function createReservation(input: ReservationInput): Reservation {
    idSeq += 1
    const seq = String(idSeq).padStart(3, '0')
    const record: Reservation = {
      id: `R${todayStr().replace(/-/g, '')}${seq}`,
      ...input,
      status: RESERVATION_STATUS.PENDING,
      rejectReason: '',
      credential: null,
      vehicle: null,
      createdAt: nowIso(),
      arrivedAt: '',
      leftAt: '',
    }
    reservations.value.unshift(record)
    return record
  }

  /** 取消预约：仅「待确认」「已通过」可取消 */
  function cancelReservation(id: string): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (r.status !== RESERVATION_STATUS.PENDING && r.status !== RESERVATION_STATUS.APPROVED) {
      return { ok: false, message: '当前状态不可取消' }
    }
    r.status = RESERVATION_STATUS.CANCELLED
    return { ok: true, message: '预约已取消' }
  }

  /** 被访人确认：仅「待确认」→「已通过」并生成凭证 */
  function confirmReservation(id: string): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (r.status !== RESERVATION_STATUS.PENDING) {
      return { ok: false, message: '该预约已处理，无法重复确认' }
    }
    r.status = RESERVATION_STATUS.APPROVED
    r.credential = buildCredential(r)
    return { ok: true, message: '已确认来访，凭证已生成' }
  }

  /** 被访人拒绝：仅「待确认」→「已拒绝」并记录原因 */
  function rejectReservation(id: string, reason: string): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (r.status !== RESERVATION_STATUS.PENDING) {
      return { ok: false, message: '该预约已处理，无法重复操作' }
    }
    if (!reason.trim()) return { ok: false, message: '请填写拒绝原因' }
    r.status = RESERVATION_STATUS.REJECTED
    r.rejectReason = reason.trim()
    return { ok: true, message: '已拒绝该来访请求' }
  }

  /** 到访登记：仅「已通过」→「已到访」，已到访则拦截 */
  function checkIn(id: string): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (r.status === RESERVATION_STATUS.ARRIVED) {
      return { ok: false, message: '该访客已登记到访' }
    }
    if (r.status !== RESERVATION_STATUS.APPROVED) {
      return { ok: false, message: '预约未生效，无法登记到访' }
    }
    r.status = RESERVATION_STATUS.ARRIVED
    r.arrivedAt = nowIso()
    return { ok: true, message: '已登记到访' }
  }

  /** 离场登记：仅「已到访」→「已离场」，车辆未离场则拦截（人车关联） */
  function checkOut(id: string): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (r.status !== RESERVATION_STATUS.ARRIVED) {
      return { ok: false, message: '该访客尚未到访或已离场' }
    }
    if (r.vehicle && !r.vehicle.exitedAt) {
      return { ok: false, message: '车辆尚未登记离场，请先登记车辆离场' }
    }
    r.status = RESERVATION_STATUS.LEFT
    r.leftAt = nowIso()
    return { ok: true, message: '已登记离场' }
  }

  /** 车辆进场登记：仅驾车预约可登记，重复进场拦截 */
  function vehicleCheckIn(
    id: string,
    payload: { actualPlate: string; parkingSpot: string }
  ): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (!r.hasVehicle) return { ok: false, message: '该预约未驾车，无需车辆登记' }
    if (r.status !== RESERVATION_STATUS.APPROVED && r.status !== RESERVATION_STATUS.ARRIVED) {
      return { ok: false, message: '预约未生效，无法登记车辆进场' }
    }
    if (r.vehicle && !r.vehicle.exitedAt) {
      return { ok: false, message: '该车辆已登记进场' }
    }
    r.vehicle = {
      actualPlate: payload.actualPlate.trim() || r.plateNumber,
      enteredAt: nowIso(),
      parkingSpot: payload.parkingSpot.trim(),
      exitedAt: '',
    }
    return { ok: true, message: '车辆已登记进场' }
  }

  /** 车辆离场登记：需已进场且未离场 */
  function vehicleCheckOut(id: string): ActionResult {
    const r = getById(id)
    if (!r) return { ok: false, message: '未找到预约' }
    if (!r.vehicle || r.vehicle.exitedAt) {
      return { ok: false, message: '该车辆未在场，无法登记离场' }
    }
    r.vehicle.exitedAt = nowIso()
    return { ok: true, message: '车辆已登记离场' }
  }

  /** 重置为初始样例数据（纯内存，便于演示复位） */
  function reset(): void {
    reservations.value = cloneInitial()
    idSeq = INITIAL_RESERVATIONS.length
  }

  return {
    reservations,
    sortedByCreatedDesc,
    countByStatus,
    todayVisitorRecords,
    todayVehicleRecords,
    getById,
    myReservations,
    pendingForHost,
    findByCredentialCode,
    findByQrContent,
    searchByKeyword,
    createReservation,
    cancelReservation,
    confirmReservation,
    rejectReservation,
    checkIn,
    checkOut,
    vehicleCheckIn,
    vehicleCheckOut,
    reset,
  }
})
