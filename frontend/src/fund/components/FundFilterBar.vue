<template>
  <div class="filter-bar">
    <div class="filter-row">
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
        <el-button type="success" @click="$emit('export')" size="default">
          <el-icon><Download /></el-icon>
          导出
        </el-button>
      </div>
    </div>

    <!-- 第二行：自定义时间收益率 -->
    <div class="filter-row second-row">
      <span class="filter-label">收益率统计：</span>
      <PeriodReturnSelector
        :loading="periodReturnLoading"
        :has-result="hasPeriodReturn"
        @calculate="handleCalculatePeriodReturn"
        @clear="handleClearPeriodReturn"
      />
    </div>
  </div>
</template>

<script>
import { reactive, watch, onMounted, ref } from 'vue'
import { Download, Refresh } from '@element-plus/icons-vue'
import PeriodReturnSelector from './PeriodReturnSelector.vue'

export default {
  name: 'FundFilterBar',
  components: { Download, Refresh, PeriodReturnSelector },
  props: {
    indices: { type: Array, default: () => [] },
    fundTypes: { type: Array, default: () => [] },
    categories: { type: Array, default: () => [] },
    currencies: { type: Array, default: () => [] },
    filters: { type: Object, required: true },
    hideFundType: { type: Boolean, default: false },
    hideCategory: { type: Boolean, default: false },
    hideCurrency: { type: Boolean, default: false },
    periodReturnLoading: { type: Boolean, default: false },
    hasPeriodReturn: { type: Boolean, default: false }
  },
  emits: ['filter-change', 'reset', 'export', 'calculate-period-return', 'clear-period-return'],
  setup(props, { emit }) {
    const localFilters = reactive({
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
      localFilters.indexNames = props.filters.indexNames || []
      localFilters.fundType = props.filters.fundType || ''
      localFilters.category = props.filters.category || ''
      localFilters.currency = props.filters.currency || ''
      localFilters.isFeeder = props.filters.isFeeder || ''
      localFilters.search = props.filters.search || ''
    })

    // 同步外部 filters 变化（仅在外部重置时触发）
    watch(() => props.filters, (newVal) => {
      // 检查是否是重置操作（对比默认值）
      const isReset = JSON.stringify(newVal) === JSON.stringify({
        indexNames: ['纳斯达克100'],
        fundType: '场外',
        category: 'A',
        currency: '人民币',
        isFeeder: '',
        search: ''
      })
      if (isReset) {
        localFilters.indexNames = ['纳斯达克100']
        localFilters.fundType = '场外'
        localFilters.category = 'A'
        localFilters.currency = '人民币'
        localFilters.isFeeder = ''
        localFilters.search = ''
      }
    }, { deep: true })

    const onChange = () => {
      emit('filter-change', { ...localFilters })
    }

    const resetFilters = () => {
      localFilters.indexNames = []
      localFilters.fundType = ''
      localFilters.category = ''
      localFilters.currency = ''
      localFilters.isFeeder = ''
      localFilters.search = ''
      emit('reset')
    }

    // 时间段收益率
    const handleCalculatePeriodReturn = (params) => {
      emit('calculate-period-return', params)
    }

    const handleClearPeriodReturn = () => {
      emit('clear-period-return')
    }

    return {
      localFilters,
      onChange,
      onIndexChange,
      resetFilters,
      handleCalculatePeriodReturn,
      handleClearPeriodReturn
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

.filter-row.second-row {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.filter-label {
  font-size: 14px;
  color: #606266;
  white-space: nowrap;
}

.filter-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}
</style>
