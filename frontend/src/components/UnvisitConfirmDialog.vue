<template>
  <el-dialog v-model="visible" title="取消到访标记" width="400px" center>
    <div class="unvisit-content">
      <p>确定要取消 "{{ site?.name_zh || site?.name_en }}" 的到访标记吗？</p>
      <p class="visit-info" v-if="site?.visit_date">
        当前访问日期: {{ site.visit_date }}
      </p>
    </div>
    <template #footer>
      <el-button @click="close">否，取消</el-button>
      <el-button type="danger" @click="confirm">是，确认取消</el-button>
    </template>
  </el-dialog>
</template>

<script>
import { ref, watch } from 'vue'

export default {
  name: 'UnvisitConfirmDialog',
  props: {
    modelValue: { type: Boolean, default: false },
    site: { type: Object, default: null }
  },
  emits: ['update:modelValue', 'confirm'],
  setup(props, { emit }) {
    const visible = ref(false)

    watch(() => props.modelValue, (val) => {
      visible.value = val
    })

    watch(() => visible.value, (val) => {
      emit('update:modelValue', val)
    })

    const close = () => {
      visible.value = false
    }

    const confirm = () => {
      emit('confirm')
      close()
    }

    return {
      visible,
      close,
      confirm
    }
  }
}
</script>

<style scoped>
.unvisit-content {
  text-align: center;
}

.visit-info {
  background: #f8f9fa;
  padding: 8px 12px;
  border-radius: 6px;
  color: #6c757d;
  font-size: 14px;
  margin-top: 12px;
}
</style>
