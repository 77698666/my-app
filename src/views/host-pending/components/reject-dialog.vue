<!--
  拒绝来访请求弹层（F07）
  被访人填写拒绝原因（≤100字，必填）后提交，由父组件执行拒绝操作。
-->
<template>
  <el-dialog
    :model-value="visible"
    title="拒绝来访请求"
    width="90%"
    :style="{ maxWidth: '420px' }"
    @update:model-value="close"
  >
    <p class="text-sm text-gray-500 mb-3">访客：{{ visitorName }}</p>
    <el-form ref="formRef" :model="form" :rules="rules">
      <el-form-item prop="reason">
        <el-input
          v-model="form.reason"
          type="textarea"
          :rows="3"
          maxlength="100"
          show-word-limit
          placeholder="请填写拒绝原因"
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="close">取消</el-button>
      <el-button type="primary" @click="onSubmit">提交</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch, nextTick } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'

const props = defineProps<{
  visible: boolean
  visitorName: string
}>()

const emit = defineEmits<{
  'update:visible': [value: boolean]
  submit: [reason: string]
}>()

const formRef = ref<FormInstance>()
const form = reactive({ reason: '' })

const rules: FormRules = {
  reason: [
    { required: true, message: '请填写拒绝原因', trigger: 'blur' },
    { max: 100, message: '拒绝原因不能超过 100 字', trigger: 'blur' },
  ],
}

// 每次打开弹层时清空上一次输入与校验状态（待 DOM 挂载后再清校验）
watch(
  () => props.visible,
  async (open) => {
    if (open) {
      form.reason = ''
      await nextTick()
      formRef.value?.clearValidate()
    }
  }
)

/** 关闭弹层 */
function close() {
  emit('update:visible', false)
}

/** 校验后提交拒绝原因 */
async function onSubmit() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch {
    return // 原因为空时由表单内联提示
  }
  emit('submit', form.reason.trim())
}
</script>
