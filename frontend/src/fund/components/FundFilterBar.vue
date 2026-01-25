<template>
  <div class="filter-bar">
    <div class="filter-row">
      <!-- 指数选择 -->
      <el-select v-model="localFilters.indexCodes" @change="onChange" @clear="onChange" placeholder="指数" clearable multiple collapse-tags collapse-tags-tooltip style="width: 160px">
        <el-option
          v-for="item in indices"
          :key="item.code"
          :label="item.name"
          :value="item.code"
        />
      </el-select>

      <!-- 基金类型 -->
      <el-select v-model="localFilters.fundTypes" @change="onChange" @clear="onChange" placeholder="基金类型" clearable multiple collapse-tags collapse-tags-tooltip style="width: 140px">
        <el-option
          v-for="item in fundTypes"
          :key="item.code"
          :label="item.name"
          :value="item.code"
        />
      </el-select>

      <!-- 份额类别 -->
      <el-select v-model="localFilters.categories" @change="onChange" @clear="onChange" placeholder="份额类别" clearable multiple collapse-tags collapse-tags-tooltip style="width: 130px">
        <el-option
          v-for="item in categories"
          :key="item.code"
          :label="item.name"
          :value="item.code"
        />
      </el-select>

      <!-- 份额货币 -->
      <el-select v-model="localFilters.currencies" @change="onChange" @clear="onChange" placeholder="份额货币" clearable multiple collapse-tags collapse-tags-tooltip style="width: 120px">
        <el-option
          v-for="item in currencies"
          :key="item.code"
          :label="item.name"
          :value="item.code"
        />
      </el-select>

      <!-- 搜索框 -->
      <el-input
        v-model="localFilters.search"
        @input="onChange"
        @clear="onChange"
        placeholder="搜索基金..."
        prefix-icon="Search"
        clearable
        style="width: 180px"
        :maxlength="20"
        show-word-limit
      />

      <!-- 操作按钮 -->
      <div class="filter-actions">
        <el-button type="primary" plain @click="resetFilters" size="default">
          <el-icon><Refresh /></el-icon>
        </el-button>
        <el-button type="success" @click="$emit('export')" size="default">
          <el-icon><Download /></el-icon>
          导出
        </el-button>
      </div>
    </div>
  </div>
</template>

<script>
import { reactive, watch, onMounted } from 'vue'
import { Download, Refresh } from '@element-plus/icons-vue'

export default {
  name: 'FundFilterBar',
  components: { Download, Refresh },
  props: {
    indices: { type: Array, default: () => [] },
    fundTypes: { type: Array, default: () => [] },
    categories: { type: Array, default: () => [] },
    currencies: { type: Array, default: () => [] },
    filters: { type: Object, required: true }
  },
  emits: ['filter-change', 'reset', 'export'],
  setup(props, { emit }) {
    const localFilters = reactive({
      indexCodes: [],
      fundTypes: [],
      categories: [],
      currencies: [],
      search: ''
    })

    // 初始化时同步外部 filters
    onMounted(() => {
      Object.assign(localFilters, props.filters)
    })

    // 同步外部 filters 变化（仅在外部重置时触发）
    watch(() => props.filters, (newVal) => {
      // 检查是否是重置操作（对比默认值）
      const isReset = JSON.stringify(newVal) === JSON.stringify({
        indexCodes: ['NASDAQ100'],
        fundTypes: ['场外'],
        categories: ['A'],
        currencies: ['人民币'],
        search: ''
      })
      if (isReset) {
        Object.assign(localFilters, newVal)
      }
    }, { deep: true })

    const onChange = () => {
      emit('filter-change', { ...localFilters })
    }

    const resetFilters = () => {
      localFilters.indexCodes = []
      localFilters.fundTypes = []
      localFilters.categories = []
      localFilters.currencies = []
      localFilters.search = ''
      emit('reset')
    }

    return {
      localFilters,
      onChange,
      resetFilters
    }
  }
}
</script>

<style scoped>
.filter-bar {
  background: white;
  border-radius: 12px;
  padding: 16px 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.filter-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}
</style>
