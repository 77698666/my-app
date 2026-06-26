<!--
  发起预约（F03）
  访客填写来访信息（基本信息 / 来访信息 / 随行信息）并提交，生成「待确认」预约。
-->
<template>
  <div class="mx-auto max-w-2xl px-4 sm:px-6 py-4 sm:py-5">
    <header class="mb-4">
      <h1 class="text-lg sm:text-xl font-semibold text-gray-900">发起预约</h1>
      <p class="mt-1 text-sm text-gray-500">填写来访信息，提交后等待被访人确认</p>
    </header>

    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-position="top"
      @submit.prevent="submit"
    >
      <!-- 基本信息 -->
      <section class="rounded-xl bg-white border border-gray-100 p-4 sm:p-5 mb-3 sm:mb-4">
        <h2 class="text-sm font-semibold text-gray-700 mb-3">基本信息</h2>
        <el-form-item label="访客姓名" prop="visitorName">
          <el-input v-model="form.visitorName" size="large" maxlength="20" placeholder="请输入访客姓名" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input
            v-model="form.phone"
            size="large"
            type="tel"
            inputmode="numeric"
            maxlength="11"
            placeholder="请输入11位手机号"
          />
        </el-form-item>
      </section>

      <!-- 来访信息 -->
      <section class="rounded-xl bg-white border border-gray-100 p-4 sm:p-5 mb-3 sm:mb-4">
        <h2 class="text-sm font-semibold text-gray-700 mb-3">来访信息</h2>
        <el-form-item label="被访人" prop="host">
          <el-input v-model="form.host" size="large" maxlength="20" placeholder="请输入被访人姓名" />
        </el-form-item>
        <el-form-item label="来访事由" prop="reason">
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="2"
            maxlength="100"
            show-word-limit
            placeholder="请简要说明来访目的"
          />
        </el-form-item>
        <el-form-item label="来访日期" prop="visitDate">
          <el-date-picker
            v-model="form.visitDate"
            type="date"
            size="large"
            class="!w-full"
            value-format="YYYY-MM-DD"
            :disabled-date="disabledDate"
            placeholder="选择来访日期"
          />
        </el-form-item>
        <el-form-item label="来访时间段" prop="visitTimeRange">
          <el-time-picker
            v-model="form.visitTimeRange"
            is-range
            size="large"
            class="!w-full"
            value-format="HH:mm"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
          />
        </el-form-item>
      </section>

      <!-- 随行信息 -->
      <section class="rounded-xl bg-white border border-gray-100 p-4 sm:p-5 mb-3 sm:mb-4">
        <h2 class="text-sm font-semibold text-gray-700 mb-3">随行信息</h2>
        <el-form-item label="随行人数" prop="companionCount">
          <el-input-number
            v-model="form.companionCount"
            :min="0"
            :max="20"
            :step="1"
            size="large"
            class="mobile-number"
          />
        </el-form-item>

        <el-form-item
          v-for="(_, i) in form.companions"
          :key="i"
          :label="`随行人 ${i + 1} 姓名`"
          :prop="`companions[${i}]`"
          :rules="companionRule"
        >
          <el-input v-model="form.companions[i]" size="large" maxlength="20" placeholder="请输入随行人姓名" />
        </el-form-item>

        <el-form-item prop="hasVehicle">
          <el-checkbox v-model="form.hasVehicle" size="large">驾车来访</el-checkbox>
        </el-form-item>
        <el-form-item v-if="form.hasVehicle" label="车牌号" prop="plateNumber">
          <el-input v-model="form.plateNumber" size="large" maxlength="10" placeholder="请输入车牌号" />
        </el-form-item>
      </section>

      <div class="sticky bottom-[calc(4.5rem+env(safe-area-inset-bottom))] z-20 -mx-4 sm:static sm:mx-0 bg-gray-50/95 px-4 py-3 sm:bg-transparent sm:px-0 sm:py-0">
        <el-button
          type="primary"
          size="large"
          class="w-full !min-h-[44px]"
          :loading="submitting"
          @click="submit"
        >
          提交预约
        </el-button>
      </div>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import type { FormInstance, FormRules, FormItemRule } from 'element-plus'
import { useReservationStore } from '@/stores/reservation'
import { useRoleStore } from '@/stores/role'
import type { ReservationInput } from '@/types/reservation'

const router = useRouter()
const reservationStore = useReservationStore()
const roleStore = useRoleStore()

const formRef = ref<FormInstance>()
const submitting = ref(false)

// 表单模型，姓名 / 手机号默认带入当前操作身份
const form = reactive({
  visitorName: roleStore.currentUserName,
  phone: roleStore.currentUserPhone,
  host: '',
  reason: '',
  visitDate: '',
  visitTimeRange: [] as string[],
  companionCount: 0,
  companions: [] as string[],
  hasVehicle: false,
  plateNumber: '',
})

/** 来访日期不早于今天 */
function disabledDate(date: Date): boolean {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return date.getTime() < today.getTime()
}

/** 来访时间段必选校验 */
function validateTimeRange(_r: unknown, value: string[], cb: (e?: Error) => void) {
  if (Array.isArray(value) && value.length === 2 && value[0] && value[1]) return cb()
  cb(new Error('请选择来访时间段'))
}

/** 车牌号条件必填（驾车时） */
function validatePlate(_r: unknown, value: string, cb: (e?: Error) => void) {
  if (form.hasVehicle && !(value || '').trim()) return cb(new Error('请填写车牌号'))
  cb()
}

const companionRule: FormItemRule[] = [
  { required: true, message: '请填写随行人员姓名', trigger: 'blur' },
  { min: 2, max: 20, message: '姓名长度为 2-20 个字符', trigger: 'blur' },
]

const rules: FormRules = {
  visitorName: [
    { required: true, message: '请输入访客姓名', trigger: 'blur' },
    { min: 2, max: 20, message: '姓名长度为 2-20 个字符', trigger: 'blur' },
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' },
  ],
  host: [
    { required: true, message: '请输入被访人姓名', trigger: 'blur' },
    { min: 2, max: 20, message: '姓名长度为 2-20 个字符', trigger: 'blur' },
  ],
  reason: [{ required: true, message: '请输入来访事由', trigger: 'blur' }],
  visitDate: [{ required: true, message: '请选择来访日期', trigger: 'change' }],
  visitTimeRange: [{ validator: validateTimeRange, trigger: 'change' }],
  plateNumber: [{ validator: validatePlate, trigger: 'blur' }],
}

// 随行人数变化时，同步随行人姓名输入项数量（改回 0 时清空）
watch(
  () => form.companionCount,
  (n) => {
    const count = Math.min(20, Math.max(0, Math.floor(Number.isFinite(n) ? n : 0)))
    if (count > form.companions.length) {
      while (form.companions.length < count) form.companions.push('')
    } else {
      form.companions.splice(count)
    }
  }
)

// 取消驾车时清空车牌号
watch(
  () => form.hasVehicle,
  (checked) => {
    if (!checked) form.plateNumber = ''
  }
)

/** 提交预约 */
async function submit() {
  if (!formRef.value) return
  // 先校验：失败时内联提示，不进入提交流程（避免误显示 loading）
  try {
    await formRef.value.validate()
  } catch {
    ElMessage.warning('请填写完整的预约信息')
    return
  }
  // 校验通过后再激活 loading 并提交
  submitting.value = true
  try {
    const input: ReservationInput = {
      visitorName: form.visitorName.trim(),
      phone: form.phone.trim(),
      host: form.host.trim(),
      reason: form.reason.trim(),
      visitDate: form.visitDate,
      visitTimeStart: form.visitTimeRange[0],
      visitTimeEnd: form.visitTimeRange[1],
      companionCount: form.companionCount,
      companions: form.companions.map((c) => c.trim()),
      hasVehicle: form.hasVehicle,
      plateNumber: form.hasVehicle ? form.plateNumber.trim() : '',
    }
    reservationStore.createReservation(input)
    ElMessage.success('预约提交成功，请等待被访人确认')
    router.push('/app/my-reservations')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.mobile-number {
  width: 100%;
}
</style>
