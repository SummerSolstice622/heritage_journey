<template>
  <div class="custom-return-view">
    <!-- 控制面板 -->
    <div class="control-panel">
      <div class="granularity-selector">
        <span class="label">收益粒度：</span>
        <el-radio-group v-model="granularity" @change="onGranularityChange">
          <el-radio-button label="year">按年</el-radio-button>
          <el-radio-button label="month">按月</el-radio-button>
          <el-radio-button label="day">按日</el-radio-button>
        </el-radio-group>
      </div>

      <div class="range-selector">
        <span class="label">时间范围：</span>
        <!-- 年选择器 -->
        <template v-if="granularity === 'year'">
          <el-select v-model="startYear" placeholder="起始年份" style="width: 100px">
            <el-option v-for="y in yearOptions" :key="y" :label="y" :value="y" />
          </el-select>
          <span class="separator">至</span>
          <el-select v-model="endYear" placeholder="结束年份" style="width: 100px">
            <el-option v-for="y in yearOptions" :key="y" :label="y" :value="y" />
          </el-select>
        </template>
        <!-- 月选择器 -->
        <template v-else-if="granularity === 'month'">
          <el-date-picker
            v-model="startMonth"
            type="month"
            placeholder="起始月份"
            value-format="YYYY-MM"
            style="width: 130px"
          />
          <span class="separator">至</span>
          <el-date-picker
            v-model="endMonth"
            type="month"
            placeholder="结束月份"
            value-format="YYYY-MM"
            style="width: 130px"
          />
        </template>
        <!-- 日选择器 -->
        <template v-else>
          <el-date-picker
            v-model="startDate"
            type="date"
            placeholder="起始日期"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
          <span class="separator">至</span>
          <el-date-picker
            v-model="endDate"
            type="date"
            placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 140px"
          />
        </template>
      </div>

      <el-button type="primary" @click="calculateReturns" :loading="loading" :disabled="!isValidRange">
        <el-icon><TrendCharts /></el-icon>
        计算收益
      </el-button>

      <el-button type="success" @click="exportData" :disabled="!hasData">
        <el-icon><Download /></el-icon>
        导出
      </el-button>
    </div>

    <!-- 范围提示 -->
    <div class="range-hint" v-if="rangeHint">
      <el-icon><InfoFilled /></el-icon>
      {{ rangeHint }}
    </div>

    <!-- 数据表格 -->
    <div class="table-container" v-loading="loading">
      <el-table 
        v-if="hasData" 
        :data="tableData" 
        stripe 
        :max-height="500"
        style="width: 100%"
      >
        <el-table-column prop="code" label="基金代码" width="100" fixed />
        <el-table-column prop="name" label="基金名称" min-width="200" fixed show-overflow-tooltip />
        
        <!-- 动态时间列 -->
        <el-table-column 
          v-for="col in periodColumns" 
          :key="col.key"
          :prop="col.key"
          :label="col.label"
          width="90"
          align="center"
        >
          <template #default="{ row }">
            <span :class="getReturnClass(row[col.key])">
              {{ formatReturn(row[col.key]) }}
            </span>
          </template>
        </el-table-column>

        <!-- 总收益列 -->
        <el-table-column 
          prop="total_return" 
          label="总收益" 
          width="100" 
          align="center"
          fixed="right"
        >
          <template #default="{ row }">
            <span :class="getReturnClass(row.total_return)" class="total-return">
              {{ formatReturn(row.total_return) }}
            </span>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-else description="请选择时间范围后点击计算收益" />
    </div>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { TrendCharts, Download, InfoFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'
import { fundAPI } from '../../api'

export default {
  name: 'CustomReturnView',
  components: { TrendCharts, Download, InfoFilled },
  props: {
    funds: { type: Array, default: () => [] },
    isExchange: { type: Boolean, default: false }
  },
  emits: ['export'],
  setup(props) {
    const granularity = ref('year')
    const loading = ref(false)
    
    // 年选择
    const currentYear = new Date().getFullYear()
    const startYear = ref(currentYear - 4)
    const endYear = ref(currentYear)
    const yearOptions = computed(() => {
      const years = []
      for (let y = currentYear; y >= currentYear - 15; y--) {
        years.push(y)
      }
      return years
    })

    // 月选择
    const startMonth = ref('')
    const endMonth = ref('')

    // 日选择
    const startDate = ref('')
    const endDate = ref('')

    // 表格数据
    const tableData = ref([])
    const periodColumns = ref([])

    // 范围提示
    const rangeHint = computed(() => {
      if (granularity.value === 'year') {
        const count = endYear.value - startYear.value + 1
        if (count > 10) return '年粒度最多支持10年，请调整范围'
        return `将显示 ${count} 年的收益数据`
      } else if (granularity.value === 'month') {
        if (!startMonth.value || !endMonth.value) return ''
        const start = new Date(startMonth.value + '-01')
        const end = new Date(endMonth.value + '-01')
        const months = (end.getFullYear() - start.getFullYear()) * 12 + (end.getMonth() - start.getMonth()) + 1
        if (months > 12) return '月粒度最多支持12个月，请调整范围'
        if (months < 1) return '结束月份必须大于等于起始月份'
        return `将显示 ${months} 个月的收益数据`
      } else {
        if (!startDate.value || !endDate.value) return ''
        const start = new Date(startDate.value)
        const end = new Date(endDate.value)
        const days = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1
        if (days > 20) return '日粒度最多支持20天，请调整范围'
        if (days < 1) return '结束日期必须大于等于起始日期'
        return `将显示 ${days} 天的收益数据`
      }
    })

    const isValidRange = computed(() => {
      if (granularity.value === 'year') {
        const count = endYear.value - startYear.value + 1
        return count >= 1 && count <= 10
      } else if (granularity.value === 'month') {
        if (!startMonth.value || !endMonth.value) return false
        const start = new Date(startMonth.value + '-01')
        const end = new Date(endMonth.value + '-01')
        const months = (end.getFullYear() - start.getFullYear()) * 12 + (end.getMonth() - start.getMonth()) + 1
        return months >= 1 && months <= 12
      } else {
        if (!startDate.value || !endDate.value) return false
        const start = new Date(startDate.value)
        const end = new Date(endDate.value)
        const days = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1
        return days >= 1 && days <= 20
      }
    })

    const hasData = computed(() => tableData.value.length > 0)

    const onGranularityChange = () => {
      // 清空数据
      tableData.value = []
      periodColumns.value = []
    }

    // 计算收益
    const calculateReturns = async () => {
      if (!isValidRange.value || props.funds.length === 0) return

      loading.value = true
      tableData.value = []

      try {
        const fundCodes = props.funds.map(f => f.code)
        let periods = []
        
        if (granularity.value === 'year') {
          // 生成年份列表
          for (let y = startYear.value; y <= endYear.value; y++) {
            periods.push({
              key: `year_${y}`,
              label: `${y}年`,
              startDate: `${y}-01-01`,
              endDate: `${y}-12-31`
            })
          }
        } else if (granularity.value === 'month') {
          // 生成月份列表
          const start = new Date(startMonth.value + '-01')
          const end = new Date(endMonth.value + '-01')
          let current = new Date(start)
          while (current <= end) {
            const y = current.getFullYear()
            const m = current.getMonth() + 1
            const monthStr = `${y}-${String(m).padStart(2, '0')}`
            const lastDay = new Date(y, m, 0).getDate()
            periods.push({
              key: `month_${monthStr}`,
              label: `${m}月`,
              startDate: `${monthStr}-01`,
              endDate: `${monthStr}-${lastDay}`
            })
            current.setMonth(current.getMonth() + 1)
          }
        } else {
          // 生成日期列表
          const start = new Date(startDate.value)
          const end = new Date(endDate.value)
          let current = new Date(start)
          while (current <= end) {
            const dateStr = current.toISOString().split('T')[0]
            const prevDate = new Date(current)
            prevDate.setDate(prevDate.getDate() - 1)
            const prevDateStr = prevDate.toISOString().split('T')[0]
            periods.push({
              key: `day_${dateStr}`,
              label: dateStr.slice(5),  // MM-DD
              startDate: prevDateStr,
              endDate: dateStr
            })
            current.setDate(current.getDate() + 1)
          }
        }

        periodColumns.value = periods

        // 批量计算每个时间段的收益率
        const fundData = {}
        props.funds.forEach(f => {
          fundData[f.code] = {
            code: f.code,
            name: f.name,
            total_return: null
          }
          periods.forEach(p => {
            fundData[f.code][p.key] = null
          })
        })

        // 并行请求每个时间段
        const promises = periods.map(async (period) => {
          try {
            const response = await fundAPI.getBatchPeriodReturn(
              fundCodes,
              period.startDate,
              period.endDate
            )
            if (response.data.success) {
              return { period, data: response.data.data }
            }
          } catch (e) {
            console.error(`计算 ${period.label} 失败:`, e)
          }
          return { period, data: {} }
        })

        const results = await Promise.all(promises)

        // 合并结果
        results.forEach(({ period, data }) => {
          for (const [code, result] of Object.entries(data)) {
            if (fundData[code] && result.success) {
              // 有分红用累计净值收益率，没有分红用单位净值收益率
              if (result.has_dividends && result.ac_nav_return_rate) {
                fundData[code][period.key] = result.ac_nav_return_rate
              } else {
                fundData[code][period.key] = result.return_rate
              }
            }
          }
        })

        // 计算总收益（直接用起始到结束的收益率，不复利计算）
        const startDateStr = granularity.value === 'year' ? `${startYear.value}-01-01`
          : granularity.value === 'month' ? `${startMonth.value}-01`
          : startDate.value
        const endDateStr = granularity.value === 'year' ? `${endYear.value}-12-31`
          : granularity.value === 'month' ? `${endMonth.value}-${new Date(endMonth.value.split('-')[0], endMonth.value.split('-')[1], 0).getDate()}`
          : endDate.value

        const totalResponse = await fundAPI.getBatchPeriodReturn(fundCodes, startDateStr, endDateStr)
        if (totalResponse.data.success) {
          for (const [code, result] of Object.entries(totalResponse.data.data)) {
            if (fundData[code] && result.success) {
              if (result.has_dividends && result.ac_nav_return_rate) {
                fundData[code].total_return = result.ac_nav_return_rate
              } else {
                fundData[code].total_return = result.return_rate
              }
            }
          }
        }

        tableData.value = Object.values(fundData)

      } catch (error) {
        console.error('计算收益失败:', error)
        ElMessage.error('计算收益失败')
      } finally {
        loading.value = false
      }
    }

    // 格式化收益率
    const formatReturn = (value) => {
      if (value === null || value === undefined) return '-'
      const sign = value >= 0 ? '+' : ''
      return `${sign}${value.toFixed(2)}%`
    }

    const getReturnClass = (value) => {
      if (value === null || value === undefined) return ''
      return value >= 0 ? 'positive' : 'negative'
    }

    // 导出数据
    const exportData = () => {
      if (!hasData.value) return

      const headers = ['基金代码', '基金名称']
      periodColumns.value.forEach(col => headers.push(col.label))
      headers.push('总收益')

      const rows = tableData.value.map(row => {
        const r = [row.code, row.name]
        periodColumns.value.forEach(col => {
          const val = row[col.key]
          r.push(val !== null && val !== undefined ? `${val.toFixed(2)}%` : '-')
        })
        const total = row.total_return
        r.push(total !== null && total !== undefined ? `${total.toFixed(2)}%` : '-')
        return r
      })

      const ws = XLSX.utils.aoa_to_sheet([headers, ...rows])
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, '自定义收益')
      
      const granularityName = { year: '年', month: '月', day: '日' }[granularity.value]
      const filename = `基金${granularityName}收益_${new Date().toISOString().slice(0, 10)}.xlsx`
      XLSX.writeFile(wb, filename)
    }

    return {
      granularity,
      loading,
      startYear,
      endYear,
      yearOptions,
      startMonth,
      endMonth,
      startDate,
      endDate,
      tableData,
      periodColumns,
      rangeHint,
      isValidRange,
      hasData,
      onGranularityChange,
      calculateReturns,
      formatReturn,
      getReturnClass,
      exportData
    }
  }
}
</script>

<style scoped>
.custom-return-view {
  margin-top: 16px;
}

.control-panel {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 16px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 8px;
}

.granularity-selector,
.range-selector {
  display: flex;
  align-items: center;
  gap: 8px;
}

.label {
  font-size: 14px;
  color: #64748b;
  white-space: nowrap;
}

.separator {
  color: #94a3b8;
  padding: 0 4px;
}

.range-hint {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #64748b;
  margin-bottom: 12px;
}

.range-hint .el-icon {
  color: #3b82f6;
}

.table-container {
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  overflow: hidden;
}

.positive {
  color: #10b981;
}

.negative {
  color: #ef4444;
}

.total-return {
  font-weight: 600;
}

:deep(.el-table th) {
  background: #f8fafc !important;
}
</style>
