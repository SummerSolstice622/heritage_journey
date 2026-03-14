<template>
  <div class="result-bar">
    <div class="filter-result">
      <span v-if="pagination">共找到 {{ pagination.total }} 处遗产</span>
      <span v-if="byCategory && Object.keys(byCategory).length" class="category-stats">
        (文化遗产: {{ byCategory['C'] || 0 }},
        自然遗产: {{ byCategory['N'] || 0 }},
        混合遗产: {{ byCategory['C/N'] || 0 }})
      </span>
    </div>
    <div class="view-tabs">
      <el-radio-group v-model="currentView" size="small">
        <el-radio-button value="list" @click="$emit('switch-view', 'list')">
          <el-icon><List /></el-icon> 列表
        </el-radio-button>
        <el-radio-button value="map" @click="$emit('switch-view', 'map')">
          <el-icon><Location /></el-icon> 地图
        </el-radio-button>
      </el-radio-group>
    </div>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import { List, Location } from '@element-plus/icons-vue'

export default {
  name: 'ResultBar',
  components: { List, Location },
  props: {
    pagination: { type: Object, default: null },
    byCategory: { type: Object, default: () => ({}) },
    viewMode: { type: String, default: 'list' }
  },
  emits: ['switch-view'],
  setup(props) {
    const currentView = ref(props.viewMode)

    watch(() => props.viewMode, (val) => {
      currentView.value = val
    })

    return { currentView }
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

.filter-result {
  margin-bottom: 20px;
  font-size: 15px;
  color: #4a5568;
  font-weight: 500;
}

.category-stats {
  font-weight: normal;
  color: #4a5568;
  margin-left: 4px;
}

.view-tabs {
  margin-bottom: 20px;
}
</style>
