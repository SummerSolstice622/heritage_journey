<template>
  <div class="fund-table">
    <el-table
      :data="funds"
      v-loading="loading"
      stripe
      style="width: 100%"
      :default-sort="{ prop: 'name', order: 'ascending' }"
      @sort-change="handleSortChange"
    >
      <!-- 基金代码 -->
      <el-table-column prop="code" label="基金代码" width="100" sortable="custom">
        <template #default="{ row }">
          <span class="fund-code">{{ row.code }}</span>
        </template>
      </el-table-column>

      <!-- 基金名称 -->
      <el-table-column prop="name" label="基金名称" min-width="200" sortable="custom">
        <template #default="{ row }">
          <div class="fund-name">
            <span>{{ row.name }}</span>
            <el-tag v-if="!hideFundType && row.fund_type" size="small" type="info">{{ row.fund_type }}</el-tag>
            <el-tag v-if="!hideCurrency && row.currency" size="small" type="warning">{{ row.currency }}</el-tag>
          </div>
          <div v-if="row.index_name" class="fund-index">{{ row.index_name }}</div>
        </template>
      </el-table-column>

      <!-- 基金费率 -->
      <el-table-column prop="fund_rate" label="费率" width="80" sortable="custom">
        <template #default="{ row }">
          <span v-if="row.fund_rate !== null && row.fund_rate !== undefined" class="fund-rate">
            {{ (row.fund_rate * 100).toFixed(1) }}%
          </span>
          <span v-else class="no-data">-</span>
        </template>
      </el-table-column>

      <!-- 基金类别（场外隐藏） -->
      <el-table-column v-if="!hideCategory" prop="category" label="类别" width="80" sortable="custom">
        <template #default="{ row }">
          <el-tag size="small">{{ row.category }}</el-tag>
        </template>
      </el-table-column>

      <!-- 最新净值 -->
      <el-table-column prop="last_nav" label="最新净值" width="100" sortable="custom">
        <template #default="{ row }">
          <span class="nav-value">{{ formatNumber(row.last_nav) }}</span>
        </template>
      </el-table-column>

      <!-- 近1年收益率 -->
      <el-table-column
        prop="return_1y"
        label="近1年"
        width="100"
        sortable="custom"
        :sort-method="(a, b) => sortReturns(a, b, '1Y')"
      >
        <template #default="{ row }">
          <span :class="getReturnClass(row.returns, '1Y')">
            {{ formatReturn(row.returns, '1Y') }}
          </span>
        </template>
      </el-table-column>

      <!-- 近6月收益率 -->
      <el-table-column
        prop="return_6m"
        label="近6月"
        width="100"
        sortable="custom"
        :sort-method="(a, b) => sortReturns(a, b, '6M')"
      >
        <template #default="{ row }">
          <span :class="getReturnClass(row.returns, '6M')">
            {{ formatReturn(row.returns, '6M') }}
          </span>
        </template>
      </el-table-column>

      <!-- 近3月收益率 -->
      <el-table-column
        prop="return_3m"
        label="近3月"
        width="100"
        sortable="custom"
        :sort-method="(a, b) => sortReturns(a, b, '3M')"
      >
        <template #default="{ row }">
          <span :class="getReturnClass(row.returns, '3M')">
            {{ formatReturn(row.returns, '3M') }}
          </span>
        </template>
      </el-table-column>

      <!-- 近1月收益率 -->
      <el-table-column
        prop="return_1m"
        label="近1月"
        width="100"
        sortable="custom"
        :sort-method="(a, b) => sortReturns(a, b, '1M')"
      >
        <template #default="{ row }">
          <span :class="getReturnClass(row.returns, '1M')">
            {{ formatReturn(row.returns, '1M') }}
          </span>
        </template>
      </el-table-column>

      <!-- 自定义时间段收益率（动态列） -->
      <el-table-column
        v-if="periodReturnLabel"
        prop="period_return"
        :label="periodReturnLabel"
        width="120"
        sortable="custom"
        :sort-method="(a, b) => sortPeriodReturn(a, b)"
      >
        <template #default="{ row }">
          <span v-if="row.period_return !== undefined" :class="getPeriodReturnClass(row.period_return)">
            {{ formatPeriodReturn(row.period_return) }}
          </span>
          <span v-else class="no-data">-</span>
        </template>
      </el-table-column>

      <!-- 最新净值日期 -->
      <el-table-column prop="last_nav_date" label="更新日期" width="120" sortable="custom">
      </el-table-column>
    </el-table>

    <!-- 空状态 -->
    <div v-if="!loading && funds.length === 0" class="empty-state">
      <h3>未找到基金</h3>
      <p>请尝试调整过滤条件</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'FundTable',
  props: {
    funds: { type: Array, default: () => [] },
    loading: { type: Boolean, default: false },
    sortBy: { type: String, default: 'name' },
    sortOrder: { type: String, default: 'asc' },
    hideFundType: { type: Boolean, default: false },
    hideCategory: { type: Boolean, default: false },
    hideCurrency: { type: Boolean, default: false },
    periodReturnLabel: { type: String, default: '' }
  },
  emits: ['sort'],
  setup(props, { emit }) {
    const formatNumber = (value) => {
      if (value === null || value === undefined) return '-'
      return value.toFixed(4)
    }

    // 将大写 period 转换为小写 (1Y -> 1y, 6M -> 6m, etc)
    const toLowerPeriod = (period) => {
      const match = period.match(/^(\d+)([YMD])$/)
      if (match) {
        return match[1].toLowerCase() + match[2].toLowerCase()
      }
      return period.toLowerCase()
    }

    const formatReturn = (returns, period) => {
      const lowerPeriod = toLowerPeriod(period)
      if (!returns || returns[lowerPeriod] === undefined || returns[lowerPeriod] === null) return '-'
      const value = returns[lowerPeriod]
      return (value >= 0 ? '+' : '') + value.toFixed(2) + '%'
    }

    const getReturnClass = (returns, period) => {
      const lowerPeriod = toLowerPeriod(period)
      if (!returns || returns[lowerPeriod] === undefined || returns[lowerPeriod] === null) return ''
      const value = returns[lowerPeriod]
      if (value > 0) return 'positive'
      if (value < 0) return 'negative'
      return ''
    }

    const sortReturns = (a, b, period) => {
      const lowerPeriod = toLowerPeriod(period)
      const valueA = a.returns?.[lowerPeriod] || 0
      const valueB = b.returns?.[lowerPeriod] || 0
      return valueA - valueB
    }

    const handleSortChange = ({ prop, order }) => {
      const sortBy = prop || 'name'
      const sortOrder = order === 'ascending' ? 'asc' : 'desc'
      emit('sort', sortBy, sortOrder)
    }

    // 自定义时间段收益率格式化
    const formatPeriodReturn = (value) => {
      if (value === null || value === undefined) return '-'
      return (value >= 0 ? '+' : '') + value.toFixed(2) + '%'
    }

    const getPeriodReturnClass = (value) => {
      if (value === null || value === undefined) return ''
      if (value > 0) return 'positive'
      if (value < 0) return 'negative'
      return ''
    }

    const sortPeriodReturn = (a, b) => {
      const valueA = a.period_return ?? 0
      const valueB = b.period_return ?? 0
      return valueA - valueB
    }

    return {
      formatNumber,
      formatReturn,
      getReturnClass,
      sortReturns,
      handleSortChange,
      formatPeriodReturn,
      getPeriodReturnClass,
      sortPeriodReturn
    }
  }
}
</script>

<style scoped>
.fund-table {
  margin-bottom: 20px;
  overflow-x: auto;
}

.fund-table :deep(.el-table) {
  min-width: 100%;
}

.fund-code {
  font-weight: 600;
  color: var(--primary-color);
}

.fund-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.fund-index {
  font-size: 12px;
  color: #718096;
  margin-top: 4px;
}

.nav-value {
  font-family: 'SF Mono', 'Monaco', monospace;
  font-weight: 500;
}

.fund-rate {
  color: #909399;
  font-size: 13px;
}

.no-data {
  color: #c0c4cc;
}

.positive {
  color: #f56c6c;
  font-weight: 600;
}

.negative {
  color: #67c23a;
  font-weight: 600;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
}

.empty-state h3 {
  color: #4a5568;
  margin-bottom: 8px;
}

.empty-state p {
  color: #a0aec0;
}
</style>
