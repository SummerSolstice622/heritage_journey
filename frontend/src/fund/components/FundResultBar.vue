<template>
  <div class="result-bar">
    <div class="result-info">
      <span v-if="pagination">共找到 {{ pagination.total }} 只基金</span>
      <span v-if="stats && stats.by_type" class="type-stats">
        <template v-for="(count, type) in stats.by_type" :key="type">
          | {{ type }}: {{ count }}
        </template>
      </span>
    </div>
    <div class="result-actions">
      <el-radio-group v-model="localViewMode" @change="onViewChange" size="small">
        <el-radio-button label="default">
          <el-icon><List /></el-icon>
          默认视图
        </el-radio-button>
        <el-radio-button label="custom">
          <el-icon><TrendCharts /></el-icon>
          自定义收益
        </el-radio-button>
      </el-radio-group>
      <el-button type="success" @click="$emit('export')" size="small">
        <el-icon><Download /></el-icon>
        导出
      </el-button>
    </div>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import { List, TrendCharts, Download } from '@element-plus/icons-vue'

export default {
  name: 'FundResultBar',
  components: { List, TrendCharts, Download },
  props: {
    pagination: { type: Object, default: null },
    stats: { type: Object, default: null },
    viewMode: { type: String, default: 'default' }
  },
  emits: ['update:viewMode', 'export'],
  setup(props, { emit }) {
    const localViewMode = ref(props.viewMode)

    watch(() => props.viewMode, (val) => {
      localViewMode.value = val
    })

    const onViewChange = (val) => {
      emit('update:viewMode', val)
    }

    return {
      localViewMode,
      onViewChange
    }
  }
}
</script>

<style scoped>
.result-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-info {
  font-size: 15px;
  color: #4a5568;
  font-weight: 500;
}

.type-stats {
  font-weight: normal;
  color: #4a5568;
  margin-left: 4px;
}

.result-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

:deep(.el-radio-button__inner) {
  display: flex;
  align-items: center;
  gap: 4px;
}
</style>
