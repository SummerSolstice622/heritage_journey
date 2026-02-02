<template>
  <div class="holdings-page">
    <div class="main-container">
      <!-- 页面标题 -->
      <div class="page-header">
        <div class="header-left">
          <h1>我的持有基金</h1>
          <p class="page-desc">管理和追踪您的基金持仓</p>
        </div>
        <el-button type="primary" @click="showAddDialog">
          <el-icon><Plus /></el-icon>
          添加基金
        </el-button>
      </div>

      <!-- 汇总信息 -->
      <div class="summary-cards" v-if="summary">
        <div class="summary-card">
          <div class="label">总市值</div>
          <div class="value">¥{{ formatMoney(summary.total_value) }}</div>
        </div>
        <div class="summary-card">
          <div class="label">总成本</div>
          <div class="value">¥{{ formatMoney(summary.total_cost) }}</div>
        </div>
        <div class="summary-card">
          <div class="label">总盈亏</div>
          <div class="value" :class="summary.total_profit >= 0 ? 'positive' : 'negative'">
            {{ summary.total_profit >= 0 ? '+' : '' }}¥{{ formatMoney(summary.total_profit) }}
          </div>
        </div>
        <div class="summary-card">
          <div class="label">盈亏比例</div>
          <div class="value" :class="summary.total_profit_rate >= 0 ? 'positive' : 'negative'">
            {{ summary.total_profit_rate >= 0 ? '+' : '' }}{{ summary.total_profit_rate.toFixed(2) }}%
          </div>
        </div>
        <div class="summary-card" :class="{ 'highlight': dailyChange !== null }">
          <div class="label">日涨幅</div>
          <div class="value" :class="dailyChangeClass">
            <template v-if="dailyChange !== null">
              {{ dailyChange >= 0 ? '+' : '' }}{{ dailyChange.toFixed(2) }}%
            </template>
            <template v-else>-</template>
          </div>
        </div>
        <div class="summary-card" :class="{ 'highlight': dailyProfit !== null }">
          <div class="label">日盈亏</div>
          <div class="value" :class="dailyProfitClass">
            <template v-if="dailyProfit !== null">
              {{ dailyProfit >= 0 ? '+' : '' }}¥{{ formatMoney(dailyProfit) }}
            </template>
            <template v-else>-</template>
          </div>
        </div>
      </div>

      <!-- 资产走势图 -->
      <div class="chart-section">
        <div class="chart-header">
          <h3>资产走势</h3>
          <div class="time-range-selector">
            <el-radio-group v-model="timeRange" size="small" @change="onTimeRangeChange">
              <el-radio-button value="1M">近1月</el-radio-button>
              <el-radio-button value="3M">近3月</el-radio-button>
              <el-radio-button value="6M">近6月</el-radio-button>
              <el-radio-button value="1Y">近1年</el-radio-button>
              <el-radio-button value="custom">自定义</el-radio-button>
            </el-radio-group>
            <el-date-picker
              v-if="timeRange === 'custom'"
              v-model="customDateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              value-format="YYYY-MM-DD"
              size="small"
              style="margin-left: 12px; width: 240px;"
              @change="onCustomDateChange"
            />
            <el-button
              type="primary"
              size="small"
              style="margin-left: 12px"
              @click="saveSnapshot"
              :loading="savingSnapshot"
            >
              保存今日快照
            </el-button>
          </div>
        </div>
        <div class="chart-container" v-loading="chartLoading">
          <div ref="chartRef" class="chart"></div>
          <div v-if="!chartLoading && chartData.length === 0" class="no-data">
            暂无历史数据，请点击"保存今日快照"生成数据
          </div>
        </div>
      </div>

      <!-- 持有列表 -->
      <div class="holdings-section">
        <h3>持有明细</h3>
        <el-table :data="holdings" v-loading="loading" stripe :default-sort="{prop: 'current_value', order: 'descending'}">
          <el-table-column prop="fund_code" label="基金代码" width="100" sortable />
          <el-table-column prop="fund_name" label="基金名称" min-width="200" sortable />
          <el-table-column prop="shares" label="持有份额" width="120" sortable :sort-method="(a, b) => a.shares - b.shares">
            <template #default="{ row }">{{ formatNumber(row.shares, 2) }}</template>
          </el-table-column>
          <el-table-column prop="cost_price" label="成本价" width="100" sortable :sort-method="(a, b) => (a.cost_price || 0) - (b.cost_price || 0)">
            <template #default="{ row }">{{ formatNumber(row.cost_price, 4) }}</template>
          </el-table-column>
          <el-table-column prop="last_nav" label="最新净值" width="120" sortable :sort-method="(a, b) => (a.last_nav || 0) - (b.last_nav || 0)">
            <template #default="{ row }">{{ row.last_nav ? formatNumber(row.last_nav, 4) : '-' }}</template>
          </el-table-column>
          <el-table-column prop="last_nav_date" label="更新日期" width="120" sortable />
          <el-table-column label="近1日" width="100" sortable :sort-method="(a, b) => ((a.returns?.['1d'] || 0) - (b.returns?.['1d'] || 0)) * 100">
            <template #default="{ row }">
              <span :class="getReturnClass(row.returns, '1d')">
                {{ formatReturn(row.returns, '1d') }}
              </span>
            </template>
          </el-table-column>
          <el-table-column label="近1日盈亏" width="110" sortable :sort-method="(a, b) => getDailyProfit(a) - getDailyProfit(b)">
            <template #default="{ row }">
              <span :class="getDailyProfit(row) >= 0 ? 'positive' : 'negative'">
                {{ getDailyProfit(row) >= 0 ? '+' : '' }}¥{{ formatMoney(getDailyProfit(row)) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="current_value" label="市值" width="120" sortable :sort-method="(a, b) => (a.current_value || 0) - (b.current_value || 0)">
            <template #default="{ row }">¥{{ formatMoney(row.current_value) }}</template>
          </el-table-column>
          <el-table-column prop="profit" label="盈亏" width="120" sortable :sort-method="(a, b) => (a.profit || 0) - (b.profit || 0)">
            <template #default="{ row }">
              <span :class="row.profit >= 0 ? 'positive' : 'negative'">
                {{ row.profit >= 0 ? '+' : '' }}¥{{ formatMoney(row.profit) }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="profit_rate" label="盈亏率" width="100" sortable :sort-method="(a, b) => (a.profit_rate || 0) - (b.profit_rate || 0)">
            <template #default="{ row }">
              <span :class="row.profit_rate >= 0 ? 'positive' : 'negative'">
                {{ row.profit_rate >= 0 ? '+' : '' }}{{ formatNumber(row.profit_rate, 2) }}%
              </span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link size="small" @click="showEditDialog(row)">编辑</el-button>
              <el-button type="danger" link size="small" @click="onDeleteHolding(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>

    <!-- 添加/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="editingHolding ? '编辑持有基金' : '添加持有基金'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="基金代码" required>
          <el-input v-model="form.fund_code" :disabled="!!editingHolding" placeholder="请输入6位基金代码" @blur="onFetchFundInfo" />
        </el-form-item>
        <el-form-item label="基金名称">
          <el-input v-model="form.fund_name" placeholder="自动获取" disabled />
        </el-form-item>
        <el-form-item label="持有份额" required>
          <el-input-number v-model="form.shares" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="成本价" required>
          <el-input-number v-model="form.cost_price" :min="0" :precision="4" style="width: 100%" />
        </el-form-item>
        <el-form-item label="购买日期">
          <el-date-picker v-model="form.purchase_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveHolding" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, nextTick, watch, computed } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { useFundHoldings } from '@/fund/composables/useFundHoldings'
import { api } from '@/api'

export default {
  name: 'HoldingsPage',
  components: { Plus },
  setup() {
    // 使用 composable
    const {
      holdings,
      summary,
      loading,
      chartLoading,
      chartData,
      fetchHoldings,
      fetchChartData,
      fetchFundInfo,
      addHolding,
      updateHolding,
      deleteHolding,
      getDefaultForm
    } = useFundHoldings()

    const dialogVisible = ref(false)
    const editingHolding = ref(null)
    const saving = ref(false)
    const savingSnapshot = ref(false)
    const chartRef = ref(null)
    const dailyChange = ref(null)
    const dailyProfit = ref(null)
    let chart = null

    // 时间范围
    const timeRange = ref('1Y')
    const customDateRange = ref([])

    const form = ref(getDefaultForm())

    // 计算日期范围
    const getDateRange = () => {
      const now = new Date()
      let startDate = new Date()

      switch (timeRange.value) {
        case '1M':
          startDate.setMonth(now.getMonth() - 1)
          break
        case '3M':
          startDate.setMonth(now.getMonth() - 3)
          break
        case '6M':
          startDate.setMonth(now.getMonth() - 6)
          break
        case '1Y':
          startDate.setFullYear(now.getFullYear() - 1)
          break
        case 'custom':
          if (customDateRange.value && customDateRange.value.length === 2) {
            return {
              startDate: customDateRange.value[0],
              endDate: customDateRange.value[1]
            }
          }
          startDate.setFullYear(now.getFullYear() - 1)
          break
      }

      return {
        startDate: startDate.toISOString().split('T')[0],
        endDate: now.toISOString().split('T')[0]
      }
    }

    // 获取基金信息（带处理结果）
    const onFetchFundInfo = async () => {
      if (!form.value.fund_code || form.value.fund_code.length !== 6) return
      const result = await fetchFundInfo(form.value.fund_code)
      if (result) {
        form.value.fund_name = result.name || ''
      }
    }

    const showAddDialog = () => {
      editingHolding.value = null
      form.value = getDefaultForm()
      dialogVisible.value = true
    }

    const showEditDialog = (holding) => {
      editingHolding.value = holding
      form.value = {
        fund_code: holding.fund_code,
        fund_name: holding.fund_name,
        shares: holding.shares,
        cost_price: holding.cost_price,
        purchase_date: holding.purchase_date || ''
      }
      dialogVisible.value = true
    }

    const saveHolding = async () => {
      if (!form.value.fund_code || !form.value.shares || !form.value.cost_price) {
        ElMessage.warning('请填写必要信息')
        return
      }

      saving.value = true
      try {
        if (editingHolding.value) {
          await updateHolding(editingHolding.value.fund_code, {
            fund_name: form.value.fund_name,
            shares: form.value.shares,
            cost_price: form.value.cost_price,
            purchase_date: form.value.purchase_date
          })
          ElMessage.success('更新成功')
        } else {
          await addHolding(form.value)
          ElMessage.success('添加成功')
        }
        dialogVisible.value = false
        fetchHoldings()
      } catch (error) {
        console.error('保存失败:', error)
        ElMessage.error(error.response?.data?.detail || '保存失败')
      } finally {
        saving.value = false
      }
    }

    const onDeleteHolding = async (holding) => {
      try {
        await ElMessageBox.confirm(`确定要删除 ${holding.fund_name} 吗？`, '确认删除', {
          type: 'warning'
        })
        await deleteHolding(holding.fund_code)
        ElMessage.success('删除成功')
        fetchHoldings()
      } catch (error) {
        if (error !== 'cancel') {
          console.error('删除失败:', error)
          ElMessage.error('删除失败')
        }
      }
    }

    // 保存今日快照
    const saveSnapshot = async () => {
      savingSnapshot.value = true
      try {
        const response = await api.post('/fund/holdings/snapshots')
        if (response.data.success) {
          ElMessage.success(response.data.message || '快照保存成功')
          // 刷新图表数据
          await fetchChartData()
          nextTick(() => renderChart())
          // 刷新日涨幅和日盈亏
          await fetchDailyChange()
        } else {
          ElMessage.error('保存失败')
        }
      } catch (error) {
        console.error('保存快照失败:', error)
        ElMessage.error('保存快照失败')
      } finally {
        savingSnapshot.value = false
      }
    }

    const renderChart = () => {
      if (!chartRef.value) return

      if (chart) {
        chart.dispose()
      }

      if (chartData.value.length === 0) return

      chart = echarts.init(chartRef.value)

      const dates = chartData.value.map(s => s.date)
      const values = chartData.value.map(s => s.total_value)

      // 根据时间范围决定 X 轴格式
      const isMonthView = timeRange.value === '1M'

      const option = {
        tooltip: {
          trigger: 'axis',
          formatter: (params) => {
            const data = params[0]
            return `${data.axisValue}<br/>总市值: ¥${data.value.toFixed(2)}`
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          top: '10%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLabel: {
            formatter: (value) => {
              if (isMonthView) {
                return value.slice(5)  // MM-DD
              }
              return value.slice(0, 7)  // YYYY-MM
            }
          }
        },
        yAxis: {
          type: 'value',
          axisLabel: {
            formatter: (value) => '¥' + (value / 10000).toFixed(1) + 'w'
          }
        },
        series: [{
          name: '总市值',
          type: 'line',
          data: values,
          smooth: true,
          symbol: 'circle',
          symbolSize: 8,
          lineStyle: {
            color: '#6366f1',
            width: 2
          },
          itemStyle: {
            color: '#6366f1',
            borderColor: '#fff',
            borderWidth: 2
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(99, 102, 241, 0.25)' },
              { offset: 1, color: 'rgba(99, 102, 241, 0.02)' }
            ])
          }
        }]
      }

      chart.setOption(option)
    }

    const onTimeRangeChange = () => {
      if (timeRange.value !== 'custom') {
        fetchChartData()
        nextTick(() => renderChart())
      }
    }

    const onCustomDateChange = () => {
      if (customDateRange.value && customDateRange.value.length === 2) {
        fetchChartData()
        nextTick(() => renderChart())
      }
    }

    const handleResize = () => {
      if (chart) chart.resize()
    }

    const formatMoney = (value) => {
      if (value === null || value === undefined) return '0.00'
      return value.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
    }

    const formatNumber = (value, decimals = 2) => {
      if (value === null || value === undefined) return '-'
      return value.toFixed(decimals)
    }

    const formatReturn = (returns, period) => {
      if (!returns || returns[period] === undefined || returns[period] === null) return '-'
      const value = returns[period]
      return (value >= 0 ? '+' : '') + value.toFixed(2) + '%'
    }

    const getReturnClass = (returns, period) => {
      if (!returns || returns[period] === undefined || returns[period] === null) return ''
      const value = returns[period]
      if (value > 0) return 'positive'
      if (value < 0) return 'negative'
      return ''
    }

    // 计算近1日盈亏金额
    const getDailyProfit = (row) => {
      if (!row.shares || !row.last_nav || !row.returns?.['1d']) return 0
      return row.shares * row.last_nav * (row.returns['1d'] / 100)
    }

    // 计算日涨幅样式
    const dailyChangeClass = computed(() => {
      if (dailyChange.value === null) return ''
      if (dailyChange.value > 0) return 'positive'
      if (dailyChange.value < 0) return 'negative'
      return ''
    })

    // 计算日盈亏样式
    const dailyProfitClass = computed(() => {
      if (dailyProfit.value === null) return ''
      if (dailyProfit.value > 0) return 'positive'
      if (dailyProfit.value < 0) return 'negative'
      return ''
    })

    // 获取日涨幅
    const fetchDailyChange = async () => {
      try {
        const res = await api.get('/fund/holdings/daily-change')
        if (res.data.success && res.data.data.daily_change !== null) {
          dailyChange.value = res.data.data.daily_change
          dailyProfit.value = res.data.data.daily_profit
        }
      } catch (error) {
        console.error('获取日涨幅失败:', error)
      }
    }

    onMounted(() => {
      fetchHoldings()
      fetchChartData()
      fetchDailyChange()
      window.addEventListener('resize', handleResize)
    })

    // 监听图表数据变化，自动渲染
    watch(chartData, (newData) => {
      if (newData && newData.length > 0) {
        nextTick(() => renderChart())
      }
    }, { immediate: true })

    onUnmounted(() => {
      window.removeEventListener('resize', handleResize)
      if (chart) chart.dispose()
    })

    return {
      holdings,
      summary,
      loading,
      chartLoading,
      dialogVisible,
      editingHolding,
      saving,
      form,
      chartRef,
      chartData,
      timeRange,
      customDateRange,
      dailyChange,
      dailyProfit,
      dailyChangeClass,
      dailyProfitClass,
      onFetchFundInfo,
      showAddDialog,
      showEditDialog,
      saveHolding,
      onDeleteHolding,
      saveSnapshot,
      savingSnapshot,
      formatMoney,
      formatNumber,
      formatReturn,
      getReturnClass,
      getDailyProfit,
      onTimeRangeChange,
      onCustomDateChange
    }
  }
}
</script>

<style scoped>
.holdings-page {
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 60px);
}

.main-container {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e2e8f0;
}

.header-left h1 {
  margin: 0 0 4px 0;
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
}

.page-desc {
  margin: 0;
  font-size: 14px;
  color: #64748b;
}

.summary-cards {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.summary-card {
  background: #f8fafc;
  border-radius: 8px;
  padding: 16px 20px;
  border: 1px solid #e2e8f0;
}

.summary-card.highlight {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-color: #7dd3fc;
}

.summary-card .label {
  font-size: 13px;
  color: #64748b;
  margin-bottom: 6px;
}

.summary-card .value {
  font-size: 22px;
  font-weight: 600;
  color: #1e293b;
}

.chart-section {
  margin-bottom: 24px;
}

.chart-section h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.time-range-selector {
  display: flex;
  align-items: center;
}

.chart-container {
  position: relative;
  background: #fafbfc;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  padding: 16px;
}

.chart {
  width: 100%;
  height: 320px;
}

.no-data {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #94a3b8;
  font-size: 14px;
}

.holdings-section {
  margin-top: 24px;
}

.holdings-section h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.positive {
  color: #ef4444;  /* 红色 - 正收益 */
}

.negative {
  color: #10b981;  /* 绿色 - 负收益 */
}
</style>
