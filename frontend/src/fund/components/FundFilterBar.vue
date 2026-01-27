<template>
  <div class="filter-bar">
    <div class="filter-row">
      <!-- QDII筛选 (始终显示) -->
      <el-select v-model="localFilters.isQdii" @change="onChange" placeholder="QDII" clearable style="width: 120px">
        <el-option label="QDII" value="true" />
        <el-option label="非QDII" value="false" />
      </el-select>

      <!-- 指数选择 (多选) -->
      <el-select v-model="localFilters.indexNames" @change="onIndexChange" @clear="onIndexChange" placeholder="指数" clearable multiple collapse-tags collapse-tags-tooltip style="width: 160px">
        <el-option
          v-for="item in indices"
          :key="item.name"
          :label="item.name"
          :value="item.name"
        />
      </el-select>

      <!-- 基金类型 (单选) - 可隐藏 -->
      <el-select v-if="!hideFundType" v-model="localFilters.fundType" @change="onChange" placeholder="基金类型" clearable style="width: 140px">
        <el-option
          v-for="item in fundTypes"
          :key="item.value"
          :label="item.label"
          :value="item.value"
        />
      </el-select>

      <!-- 份额类别 (单选) - 可隐藏 -->
      <el-select v-if="!hideCategory" v-model="localFilters.category" @change="onChange" placeholder="份额类别" clearable style="width: 130px">
        <el-option
          v-for="item in categories"
          :key="item.code"
          :label="item.name"
          :value="item.code"
        />
      </el-select>

      <!-- 份额货币 (单选) - 可隐藏 -->
      <el-select v-if="!hideCurrency" v-model="localFilters.currency" @change="onChange" placeholder="份额货币" clearable style="width: 120px">
        <el-option
          v-for="item in currencies"
          :key="item.code"
          :label="item.name"
          :value="item.code"
        />
      </el-select>

      <!-- 联接基金筛选 - 仅场外显示 -->
      <el-select v-if="!hideCategory" v-model="localFilters.isFeeder" @change="onChange" placeholder="联接基金" clearable style="width: 120px">
        <el-option label="仅联接" value="true" />
        <el-option label="排除联接" value="false" />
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
      </div>
    </div>
  </div>
</template>

<script>
import { reactive, watch, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'

export default {
  name: 'FundFilterBar',
  components: { Refresh },
  props: {
    indices: { type: Array, default: () => [] },
    fundTypes: { type: Array, default: () => [] },
    categories: { type: Array, default: () => [] },
    currencies: { type: Array, default: () => [] },
    filters: { type: Object, required: true },
    hideFundType: { type: Boolean, default: false },
    hideCategory: { type: Boolean, default: false },
    hideCurrency: { type: Boolean, default: false }
  },
  emits: ['filter-change', 'reset', 'export'],
  setup(props, { emit }) {
    const localFilters = reactive({
      isQdii: 'true',  // 默认QDII
      indexNames: [],
      fundType: '',
      category: '',
      currency: '',
      isFeeder: '',
      search: ''
    })

    // 指数变化时的特殊处理 - 清空不兼容的份额类别
    const onIndexChange = () => {
      if (localFilters.category) {
        const validCodes = props.categories.map(c => c.code)
        if (!validCodes.includes(localFilters.category)) {
          localFilters.category = ''
        }
      }
      onChange()
    }

    // 初始化时同步外部 filters
    onMounted(() => {
      localFilters.isQdii = props.filters.isQdii || 'true'
      localFilters.indexNames = props.filters.indexNames || []
      localFilters.fundType = props.filters.fundType || ''
      localFilters.category = props.filters.category || ''
      localFilters.currency = props.filters.currency || ''
      localFilters.isFeeder = props.filters.isFeeder || ''
      localFilters.search = props.filters.search || ''
    })

    // 同步外部 filters 变化（当父组件重置或切换页面时）
    watch(() => props.filters, (newVal) => {
      localFilters.isQdii = newVal.isQdii || 'true'
      localFilters.indexNames = newVal.indexNames || []
      localFilters.fundType = newVal.fundType || ''
      localFilters.category = newVal.category || ''
      localFilters.currency = newVal.currency || ''
      localFilters.isFeeder = newVal.isFeeder || ''
      localFilters.search = newVal.search || ''
    }, { deep: true })

    const onChange = () => {
      emit('filter-change', { ...localFilters })
    }

    const resetFilters = () => {
      localFilters.isQdii = 'true'  // 重置为QDII
      localFilters.indexNames = []
      localFilters.fundType = ''
      localFilters.category = ''
      localFilters.currency = ''
      localFilters.isFeeder = ''
      localFilters.search = ''
      emit('reset')
    }

    return {
      localFilters,
      onChange,
      onIndexChange,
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
