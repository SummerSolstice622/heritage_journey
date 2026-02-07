<template>
  <div class="index-stats-page">
    <!-- 顶部导航 -->
    <HeaderCard title="指数统计" subtitle="纳斯达克、标普500等指数分析">
    </HeaderCard>

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 指数选择和日期范围 -->
        <div class="control-bar">
          <div class="control-row">
            <!-- 指数选择 -->
            <el-select
              v-model="selectedIndex"
              @change="onIndexChange"
              placeholder="选择指数"
              style="width: 200px"
            >
              <el-option
                v-for="index in availableIndices"
                :key="index.symbol"
                :label="`${index.name} (${index.display})`"
                :value="index.symbol"
              />
            </el-select>

            <!-- 日期范围选择 -->
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              @change="onDateRangeChange"
              style="width: 300px"
            />

            <!-- 快速时间范围选择 -->
            <div class="quick-range-buttons">
              <el-button
                v-for="range in quickRanges"
                :key="range.value"
                :type="isRangeSelected(range) ? 'primary' : 'info'"
                text
                size="small"
                @click="setQuickRange(range)"
              >
                {{ range.label }}
              </el-button>
            </div>

            <!-- 刷新按钮 -->
            <el-button
              type="primary"
              :loading="loading"
              @click="fetchData"
              size="default"
            >
              <el-icon><Refresh /></el-icon> 刷新
            </el-button>
          </div>
        </div>

        <!-- 关键数据卡片 -->
        <div v-if="statsData" class="stats-cards">
          <div class="stat-card">
            <div class="stat-label">当前点位</div>
            <div class="stat-value">{{ formatNumber(statsData.current_price) }}</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">历史最高</div>
            <div class="stat-value">{{ formatNumber(statsData.max_price) }}</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">历史最低</div>
            <div class="stat-value">{{ formatNumber(statsData.min_price) }}</div>
          </div>
          <div class="stat-card">
            <div class="stat-label">距最高点回撤</div>
            <div class="stat-value" :class="statsData.current_drawdown > 20 ? 'danger' : ''">
              {{ statsData.current_drawdown.toFixed(2) }}%
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-label">最大回撤</div>
            <div class="stat-value">{{ statsData.max_drawdown.toFixed(2) }}%</div>
          </div>
          <div class="stat-card">
            <div
              class="stat-value"
              :class="statsData.price_change_pct > 0 ? 'positive' : 'negative'"
            >
              {{ statsData.price_change_pct.toFixed(2) }}%
            </div>
            <div class="stat-label">期间收益率</div>
          </div>
        </div>

        <!-- 加载状态 -->
        <div v-if="loading" class="loading">
          <div class="spinner"></div>
          <p>加载中...</p>
        </div>

        <template v-else-if="statsData">
          <!-- 历年收益率表格 -->
          <div class="table-section">
            <h3>历年收益率</h3>
            <el-table :data="statsData.yearly_stats" stripe style="width: 100%">
              <el-table-column prop="year" label="年份" width="80" />
              <el-table-column prop="start_price" label="开盘点位" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.start_price) }}
                </template>
              </el-table-column>
              <el-table-column prop="end_price" label="收盘点位" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.end_price) }}
                </template>
              </el-table-column>
              <el-table-column prop="high" label="年度最高" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.high) }}
                </template>
              </el-table-column>
              <el-table-column prop="low" label="年度最低" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.low) }}
                </template>
              </el-table-column>
              <el-table-column prop="return_pct" label="年度收益率" width="120">
                <template #default="{ row }">
                  <span :class="row.return_pct > 0 ? 'positive' : 'negative'">
                    {{ row.return_pct.toFixed(2) }}%
                  </span>
                </template>
              </el-table-column>
            </el-table>
          </div>

          <!-- 历月收益率表格（可选） -->
          <div v-if="showMonthlyStats" class="table-section">
            <h3>历月收益率</h3>
            <el-table
              :data="statsData.monthly_stats"
              stripe
              style="width: 100%; max-height: 400px"
            >
              <el-table-column prop="year_month" label="年月" width="100" />
              <el-table-column prop="start_price" label="开盘点位" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.start_price) }}
                </template>
              </el-table-column>
              <el-table-column prop="end_price" label="收盘点位" width="120">
                <template #default="{ row }">
                  {{ formatNumber(row.end_price) }}
                </template>
              </el-table-column>
              <el-table-column prop="return_pct" label="月度收益率" width="120">
                <template #default="{ row }">
                  <span :class="row.return_pct > 0 ? 'positive' : 'negative'">
                    {{ row.return_pct.toFixed(2) }}%
                  </span>
                </template>
              </el-table-column>
            </el-table>
            <el-button
              link
              text
              size="small"
              @click="showMonthlyStats = false"
              style="margin-top: 10px"
            >
              隐藏月度数据
            </el-button>
          </div>
          <div v-else class="table-section">
            <el-button
              link
              text
              size="small"
              @click="showMonthlyStats = true"
            >
              显示月度数据
            </el-button>
          </div>

          <!-- 收盘点位折线图 -->
          <div class="chart-section">
            <h3>收盘点位走势</h3>
            <div id="priceChart" class="chart"></div>
          </div>
        </template>

        <div v-else-if="!loading" class="empty-state">
          <h3>请选择指数和日期范围</h3>
          <p>然后点击"刷新"按钮加载数据</p>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import HeaderCard from '../components/HeaderCard.vue'
import { fundAPI } from '../api.js'
import { Refresh } from '@element-plus/icons-vue'

export default {
  name: 'IndexStats',
  components: { HeaderCard, Refresh },
  setup() {
    const selectedIndex = ref('')
    const availableIndices = ref([])
    const dateRange = ref([])
    const statsData = ref(null)
    const loading = ref(false)
    const showMonthlyStats = ref(false)
    const priceChartInstance = ref(null)

    const quickRanges = [
      { value: 'ytd', label: '今年以来', getDates: () => {
        const now = new Date()
        const start = new Date(now.getFullYear(), 0, 1)
        return [start, now]
      }},
      { value: '1y', label: '最近1年', getDates: () => {
        const now = new Date()
        const start = new Date(now.setFullYear(now.getFullYear() - 1))
        return [start, new Date()]
      }},
      { value: '3y', label: '最近3年', getDates: () => {
        const now = new Date()
        const start = new Date(now.setFullYear(now.getFullYear() - 3))
        return [start, new Date()]
      }},
      { value: '5y', label: '最近5年', getDates: () => {
        const now = new Date()
        const start = new Date(now.setFullYear(now.getFullYear() - 5))
        return [start, new Date()]
      }}
    ]

    const isRangeSelected = (range) => {
      if (!dateRange.value || dateRange.value.length !== 2) return false
      const dates = range.getDates()
      return (
        dateRange.value[0].toDateString() === dates[0].toDateString() &&
        dateRange.value[1].toDateString() === dates[1].toDateString()
      )
    }

    const setQuickRange = (range) => {
      const [start, end] = range.getDates()
      dateRange.value = [start, end]
      onDateRangeChange()
    }

    const formatNumber = (num) => {
      if (!num) return '0'
      return num.toFixed(2)
    }

    const onIndexChange = () => {
      fetchData()
    }

    const onDateRangeChange = () => {
      if (selectedIndex.value && dateRange.value.length === 2) {
        fetchData()
      }
    }

    const formatDate = (date) => {
      return date.toISOString().split('T')[0]
    }

    const fetchData = async () => {
      if (!selectedIndex.value) {
        ElMessage.warning('请选择指数')
        return
      }

      if (!dateRange.value || dateRange.value.length !== 2) {
        ElMessage.warning('请选择日期范围')
        return
      }

      loading.value = true
      try {
        const startDate = formatDate(dateRange.value[0])
        const endDate = formatDate(dateRange.value[1])

        const res = await fundAPI.getIndexStats(selectedIndex.value, startDate, endDate)

        if (res.data.success) {
          statsData.value = res.data.data
          renderPriceChart()
        } else {
          ElMessage.error(res.data.error || '获取数据失败')
          statsData.value = null
        }
      } catch (error) {
        console.error('获取指数数据失败:', error)
        ElMessage.error('获取数据失败')
      } finally {
        loading.value = false
      }
    }

    const renderPriceChart = () => {
      if (!statsData.value || !statsData.value.data) return

      const chartDom = document.getElementById('priceChart')
      if (!chartDom) return

      if (!priceChartInstance.value) {
        priceChartInstance.value = echarts.init(chartDom)
      }

      const dates = statsData.value.data.map(item => item.date)
      const prices = statsData.value.data.map(item => item.price)

      const option = {
        title: { show: false },
        tooltip: { trigger: 'axis' },
        grid: {
          left: '60px',
          right: '40px',
          top: '20px',
          bottom: '60px',
          containLabel: false
        },
        xAxis: {
          type: 'category',
          data: dates,
          axisLabel: {
            interval: Math.floor(dates.length / 10),
            rotate: 45
          }
        },
        yAxis: {
          type: 'value',
          name: '点位'
        },
        series: [
          {
            data: prices,
            type: 'line',
            smooth: true,
            itemStyle: { color: '#6366f1' },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(99, 102, 241, 0.3)' },
                { offset: 1, color: 'rgba(99, 102, 241, 0)' }
              ])
            }
          }
        ]
      }

      priceChartInstance.value.setOption(option)
    }

    const initializeData = async () => {
      try {
        const res = await fundAPI.getIndexList()
        if (res.data.success) {
          availableIndices.value = res.data.data
          if (availableIndices.value.length > 0) {
            selectedIndex.value = availableIndices.value[0].symbol
          }
        }
      } catch (error) {
        console.error('获取指数列表失败:', error)
      }

      // 设置默认日期范围（最近1年）
      const now = new Date()
      const oneYearAgo = new Date(now.getFullYear() - 1, now.getMonth(), now.getDate())
      dateRange.value = [oneYearAgo, now]
    }

    onMounted(() => {
      initializeData()
    })

    return {
      selectedIndex,
      availableIndices,
      dateRange,
      statsData,
      loading,
      showMonthlyStats,
      quickRanges,
      isRangeSelected,
      setQuickRange,
      formatNumber,
      onIndexChange,
      onDateRangeChange,
      fetchData
    }
  }
}
</script>

<style scoped>
.index-stats-page {
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 60px);
}

.page-main {
  padding-bottom: 40px;
}

.container {
  background: transparent;
  padding: 0;
  max-width: 100%;
}

.control-bar {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.control-row {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
}

.quick-range-buttons {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.quick-range-buttons :deep(.el-button) {
  padding: 4px 12px;
  font-size: 12px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: white;
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.stat-label {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
}

.stat-value.positive {
  color: #10b981;
}

.stat-value.negative {
  color: #ef4444;
}

.stat-value.danger {
  color: #f59e0b;
}

.loading,
.empty-state {
  padding: 60px 20px;
  text-align: center;
  color: #64748b;
  background: white;
  border-radius: 12px;
  margin: 20px 0;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e2e8f0;
  border-top-color: #6366f1;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.table-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.table-section h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.chart-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.chart-section h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.chart {
  width: 100%;
  height: 400px;
}

.positive {
  color: #10b981;
}

.negative {
  color: #ef4444;
}
</style>
