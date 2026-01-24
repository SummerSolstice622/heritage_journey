<template>
  <el-dialog v-model="visible" title="选择访问日期" width="360px" center>
    <p class="dialog-site-name">{{ site?.name_zh || site?.name_en }}</p>
    <el-date-picker
      v-model="selectedDate"
      type="date"
      placeholder="选择日期"
      format="YYYY/MM/DD"
      value-format="YYYY-MM-DD"
      style="width: 100%"
    />
    <template #footer>
      <el-button @click="close">取消</el-button>
      <el-button type="primary" @click="confirm">确认</el-button>
    </template>
  </el-dialog>
</template>

<script>
import { ref, watch } from 'vue'

export default {
  name: 'DatePickerDialog',
  props: {
    modelValue: { type: Boolean, default: false },
    site: { type: Object, default: null }
  },
  emits: ['update:modelValue', 'confirm'],
  setup(props, { emit }) {
    const visible = ref(false)
    const selectedDate = ref('')

    watch(() => props.modelValue, (val) => {
      visible.value = val
      if (val && props.site) {
        selectedDate.value = props.site.visit_date || ''
      }
    })

    watch(() => visible.value, (val) => {
      emit('update:modelValue', val)
    })

    const close = () => {
      visible.value = false
    }

    const confirm = () => {
      if (!selectedDate.value) {
        return
      }
      emit('confirm', selectedDate.value)
      close()
    }

    return {
      visible,
      selectedDate,
      close,
      confirm
    }
  }
}
</script>

<style scoped>
.dialog-site-name {
  font-size: 16px;
  font-weight: 500;
  color: var(--dark-text);
  margin-bottom: 16px;
}
</style>
