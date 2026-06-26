<!--
  角色选择 / 登录入口页（F02）
  进入系统的第一屏：选择以「访客 / 被访人」身份进入（需录入姓名 + 手机号），
  或以「门岗」身份进入门岗核验端。选择后写入角色 Store 并跳转系统主体。
-->
<template>
  <div class="min-h-screen flex flex-col bg-gradient-to-b from-blue-50 to-gray-50">
    <div class="flex-1 flex flex-col justify-center px-4 py-10">
      <!-- 系统标识 -->
      <div class="text-center mb-8">
        <div
          class="mx-auto w-14 h-14 rounded-2xl bg-blue-600 text-white text-2xl font-bold flex items-center justify-center"
          aria-hidden="true"
        >
          访
        </div>
        <h1 class="mt-4 text-xl font-semibold text-gray-900">物业访客预约系统</h1>
        <p class="mt-1 text-sm text-gray-500">请选择您的身份进入系统</p>
      </div>

      <!-- 角色入口卡 -->
      <div class="mx-auto w-full max-w-3xl grid gap-4 sm:grid-cols-2">
        <!-- 访客 / 被访人端 -->
        <section class="rounded-2xl bg-white border border-gray-100 p-5 flex flex-col">
          <h2 class="text-base font-semibold text-gray-900">访客 / 被访人端</h2>
          <p class="mt-1 mb-4 text-sm text-gray-500">发起来访预约、查看凭证，或确认收到的来访请求</p>

          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-position="top"
            class="flex-1"
            @submit.prevent="enterClient"
          >
            <el-form-item label="姓名" prop="name">
              <el-input
                v-model="form.name"
                size="large"
                maxlength="20"
                show-word-limit
                placeholder="请输入您的姓名"
              />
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
          </el-form>

          <el-button
            type="primary"
            size="large"
            class="w-full"
            :loading="submitting"
            @click="enterClient"
          >
            进入访客 / 被访人端
          </el-button>
        </section>

        <!-- 门岗核验端 -->
        <section class="rounded-2xl bg-white border border-gray-100 p-5 flex flex-col">
          <h2 class="text-base font-semibold text-gray-900">门岗核验端</h2>
          <p class="mt-1 mb-4 text-sm text-gray-500">核验访客身份、登记进出场与车辆，查看当日记录</p>
          <div class="flex-1 flex items-center justify-center py-6">
            <div
              class="w-16 h-16 rounded-2xl bg-gray-100 text-gray-400 text-3xl flex items-center justify-center"
              aria-hidden="true"
            >
              岗
            </div>
          </div>
          <el-button size="large" class="w-full" @click="enterGuard">进入门岗核验端</el-button>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import type { FormInstance, FormRules } from 'element-plus'
import { useRoleStore } from '@/stores/role'
import { VIEW_MODE } from '@/types/reservation'

const router = useRouter()
const roleStore = useRoleStore()

const formRef = ref<FormInstance>()
const submitting = ref(false)

// 访客 / 被访人端身份表单
const form = reactive({
  name: '',
  phone: '',
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入您的姓名', trigger: 'blur' },
    { min: 2, max: 20, message: '姓名长度为 2-20 个字符', trigger: 'blur' },
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' },
  ],
}

/** 校验身份后进入访客 / 被访人端 */
async function enterClient() {
  if (!formRef.value) return
  submitting.value = true
  try {
    await formRef.value.validate()
    roleStore.setIdentity(form.name, form.phone)
    roleStore.switchTo(VIEW_MODE.CLIENT)
    router.push('/app')
  } catch {
    // 校验未通过时由表单内联提示，无需额外处理
  } finally {
    submitting.value = false
  }
}

/** 进入门岗核验端（无需身份录入） */
function enterGuard() {
  roleStore.switchTo(VIEW_MODE.GUARD)
  router.push('/app')
}
</script>
