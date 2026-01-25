<template>
  <div v-if="pagination && pagination.pages > 1" class="pagination">
    <el-pagination
      v-model:current-page="currentPageValue"
      :page-size="pageSize"
      :total="pagination.total"
      :page-count="pagination.pages"
      layout="prev, pager, next, jumper"
    />
    <span class="page-info">共 {{ pagination.total }} 只基金</span>
  </div>
</template>

<script>
import { ref, watch } from 'vue'

export default {
  name: 'FundPaginationBar',
  props: {
    modelValue: { type: Number, default: 1 },
    pagination: { type: Object, default: null },
    pageSize: { type: Number, default: 20 }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const currentPageValue = ref(props.modelValue)

    watch(() => props.modelValue, (val) => {
      currentPageValue.value = val
    })

    watch(currentPageValue, (val) => {
      emit('update:modelValue', val)
    })

    return {
      currentPageValue
    }
  }
}
</script>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 24px;
}

.page-info {
  display: flex;
  align-items: center;
  min-width: 100px;
  text-align: center;
  font-weight: 500;
  color: var(--dark-text);
  margin-left: 16px;
}
</style>
