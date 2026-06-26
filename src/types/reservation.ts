/**
 * 物业访客预约系统 — 预约领域类型与枚举
 * 纯前端内存驱动，类型供 Store、布局与各功能页面共享。
 */

/** 预约状态键 */
export const RESERVATION_STATUS = {
  PENDING: 'pending', // 待确认
  APPROVED: 'approved', // 已通过
  REJECTED: 'rejected', // 已拒绝
  ARRIVED: 'arrived', // 已到访
  LEFT: 'left', // 已离场
  CANCELLED: 'cancelled', // 已取消
} as const

export type ReservationStatus = (typeof RESERVATION_STATUS)[keyof typeof RESERVATION_STATUS]

/** 状态中文标签 */
export const RESERVATION_STATUS_LABEL: Record<ReservationStatus, string> = {
  pending: '待确认',
  approved: '已通过',
  rejected: '已拒绝',
  arrived: '已到访',
  left: '已离场',
  cancelled: '已取消',
}

/** 状态对应的 Element Plus 标签类型 */
export type TagType = 'primary' | 'success' | 'warning' | 'danger' | 'info'

export const RESERVATION_STATUS_TAG: Record<ReservationStatus, TagType> = {
  pending: 'warning',
  approved: 'success',
  rejected: 'danger',
  arrived: 'primary',
  left: 'info',
  cancelled: 'info',
}

/** 角色视角（顶部切换的两个端） */
export const VIEW_MODE = {
  CLIENT: 'client', // 访客 / 被访人端（移动优先）
  GUARD: 'guard', // 门岗核验端
} as const

export type ViewMode = (typeof VIEW_MODE)[keyof typeof VIEW_MODE]

export const VIEW_MODE_LABEL: Record<ViewMode, string> = {
  client: '访客 / 被访人端',
  guard: '门岗核验端',
}

/** 车辆进出登记记录 */
export interface VehicleRecord {
  /** 实际车牌（门岗核对 / 现场补录） */
  actualPlate: string
  /** 进场时间（ISO 字符串） */
  enteredAt: string
  /** 停车位，可为空 */
  parkingSpot: string
  /** 离场时间（ISO 字符串），未离场为空串 */
  exitedAt: string
}

/** 访客凭证（被访人确认通过后生成） */
export interface Credential {
  /** 数字凭证码，供门岗手输核验 */
  code: string
  /** 二维码内容，供门岗扫描 / 手输触发查询 */
  qrContent: string
  /** 凭证有效起始时间，与来访时间段一致 */
  validFrom: string
  /** 凭证有效结束时间 */
  validTo: string
}

/** 预约记录（核心数据实体） */
export interface Reservation {
  /** 预约唯一标识 */
  id: string
  /** 访客姓名 */
  visitorName: string
  /** 访客手机号（11 位） */
  phone: string
  /** 被访人姓名 */
  host: string
  /** 来访事由 */
  reason: string
  /** 来访日期 YYYY-MM-DD */
  visitDate: string
  /** 来访时间段开始 HH:mm */
  visitTimeStart: string
  /** 来访时间段结束 HH:mm */
  visitTimeEnd: string
  /** 随行人数 */
  companionCount: number
  /** 随行人姓名列表 */
  companions: string[]
  /** 是否驾车 */
  hasVehicle: boolean
  /** 预约填写的车牌号，可空 */
  plateNumber: string
  /** 预约状态 */
  status: ReservationStatus
  /** 拒绝原因，仅「已拒绝」有值 */
  rejectReason: string
  /** 访客凭证，未通过时为 null */
  credential: Credential | null
  /** 车辆进出登记，未登记时为 null */
  vehicle: VehicleRecord | null
  /** 预约提交时间（ISO 字符串） */
  createdAt: string
  /** 到访登记时间（ISO 字符串），未到访为空串 */
  arrivedAt: string
  /** 离场登记时间（ISO 字符串），未离场为空串 */
  leftAt: string
}

/** 发起预约的表单负载 */
export interface ReservationInput {
  visitorName: string
  phone: string
  host: string
  reason: string
  visitDate: string
  visitTimeStart: string
  visitTimeEnd: string
  companionCount: number
  companions: string[]
  hasVehicle: boolean
  plateNumber: string
}

/** 统一的操作结果，供各状态流转 action 返回，驱动 UI 反馈文案 */
export interface ActionResult {
  ok: boolean
  message: string
}
