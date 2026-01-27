<template>
  <div class="heritage-page">
    <!-- 顶部导航 -->
    <AppHeader 
      :stats="pageStats" 
      title="到访统计"
      subtitle="历年世界遗产到访趋势"
      :show-actions="false"
    />

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 结果统计 -->
        <div class="result-bar">
          <div class="result-info">
            <span class="result-count">到访累计统计</span>
          </div>
        </div>

        <!-- 图表区域 - 年度趋势 -->
        <div class="chart-container" v-loading="loading">
          <div ref="chartRef" class="chart"></div>
        </div>

        <!-- 数据表格 -->
        <div class="stats-table-wrapper">
          <el-table 
            :data="sortedStats" 
            stripe 
            style="width: 100%"
            :default-sort="{ prop: 'year', order: 'descending' }"
            @sort-change="handleSortChange"
          >
            <el-table-column prop="year" label="年份" width="100" sortable="custom" />
            <el-table-column prop="total" label="当年到访" width="120" sortable="custom" align="center">
              <template #default="{ row }">
                <span :class="getCellClass(row.total)">{{ row.total }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="cultural" label="文化遗产" width="120" sortable="custom" align="center">
              <template #default="{ row }">
                <span :class="getCellClass(row.cultural)">{{ row.cultural || '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="natural" label="自然遗产" width="120" sortable="custom" align="center">
              <template #default="{ row }">
                <span :class="getCellClass(row.natural)">{{ row.natural || '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="mixed" label="混合遗产" width="120" sortable="custom" align="center">
              <template #default="{ row }">
                <span :class="getCellClass(row.mixed)">{{ row.mixed || '-' }}</span>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import AppHeader from './AppHeader.vue'
import { heritageAPI } from '../../api'

export default {
  name: 'VisitStats',
  components: {
    AppHeader
  },
  setup() {
    const visitStats = ref([])
    const loading = ref(false)
    const chartRef = ref(null)
    const sortProp = ref('year')
    const sortOrder = ref('descending')
    let chart = null

    // 为 AppHeader 提供统计数据 - 调用真实的stats接口
    const pageStats = ref({
      total_heritage_sites: 0,
      visited_heritage_sites: 0,
      total_countries: 0,
      by_category: { C: 0, N: 0, M: 0 }
    })

    const fetchStats = async () => {
      try {
        const response = await heritageAPI.getStats()
        if (response.data?.data) {
          pageStats.value = response.data.data
        }
      } catch (error) {
        console.error('获取统计信息失败:', error)
      }
    }

    const fetchVisitStats = async () => {
      loading.value = true
      try {
        const response = await heritageAPI.getVisitStatsByYear()
        visitStats.value = response.data?.data || []
        nextTick(() => {
          initChart()
        })
      } catch (error) {
        console.error('获取到访统计失败:', error)
        visitStats.value = []
      } finally {
        loading.value = false
      }
    }

    // 排序后的数据
    const sortedStats = computed(() => {
      const data = [...visitStats.value]
      if (!sortProp.value) return data
      
      data.sort((a, b) => {
        let valA = a[sortProp.value]
        let valB = b[sortProp.value]
        return sortOrder.value === 'ascending' ? valA - valB : valB - valA
      })
      
      return data
    })

    const handleSortChange = ({ prop, order }) => {
      sortProp.value = prop
      sortOrder.value = order || 'descending'
    }

    // 根据数值返回单元格样式类
    const getCellClass = (value) => {
      if (!value || value === 0) return 'cell-zero'
      if (value >= 20) return 'cell-high'
      if (value >= 10) return 'cell-medium'
      if (value >= 5) return 'cell-low'
      return 'cell-normal'
    }

    const initChart = () => {
      if (!chartRef.value || visitStats.value.length === 0) return

      if (chart) {
        chart.dispose()
      }

      chart = echarts.init(chartRef.value)
      
      const years = visitStats.value.map(item => item.year)
      const cumulativeTotal = visitStats.value.map(item => item.cumulative_total)
      const cultural = visitStats.value.map(item => item.cultural)
      const natural = visitStats.value.map(item => item.natural)
      const mixed = visitStats.value.map(item => item.mixed)

      const option = {
        title: {
          text: '世界遗产到访统计',
          left: 'center'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross',
            crossStyle: {
              color: '#999'
            }
          }
        },
        legend: {
          data: ['累计到访', '文化遗产', '自然遗产', '混合遗产'],
          top: 30
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: years,
          axisPointer: {
            type: 'shadow'
          }
        },
        yAxis: [
          {
            type: 'value',
            name: '累计数量',
            position: 'left'
          },
          {
            type: 'value',
            name: '当年数量',
            position: 'right'
          }
        ],
        series: [
          {
            name: '累计到访',
            type: 'line',
            yAxisIndex: 0,
            data: cumulativeTotal,
            smooth: true,
            lineStyle: {
              width: 3,
              color: '#409eff'
            },
            itemStyle: {
              color: '#409eff'
            },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
                { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
              ])
            }
          },
          {
            name: '文化遗产',
            type: 'bar',
            yAxisIndex: 1,
            data: cultural,
            itemStyle: {
              color: '#e6a23c'
            }
          },
          {
            name: '自然遗产',
            type: 'bar',
            yAxisIndex: 1,
            data: natural,
            itemStyle: {
              color: '#67c23a'
            }
          },
          {
            name: '混合遗产',
            type: 'bar',
            yAxisIndex: 1,
            data: mixed,
            itemStyle: {
              color: '#909399'
            }
          }
        ]
      }

      chart.setOption(option)
    }

    const handleResize = () => {
      if (chart) {
        chart.resize()
      }
    }

    onMounted(() => {
      fetchStats()
      fetchVisitStats()
      window.addEventListener('resize', handleResize)
    })

    onUnmounted(() => {
      window.removeEventListener('resize', handleResize)
      if (chart) {
        chart.dispose()
      }
    })

    return {
      visitStats,
      sortedStats,
      loading,
      pageStats,
      chartRef,
      handleSortChange,
      getCellClass
    }
  }
}
</script>

<style scoped>
.heritage-page {
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 60px);
}

.page-main {
  padding-bottom: 40px;
}

.container {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.result-bar {
  padding: 12px 0;
  border-bottom: 1px solid #e2e8f0;
  margin-bottom: 20px;
}

.result-count {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.chart-container {
  margin-bottom: 24px;
}

.chart {
  width: 100%;
  height: 450px;
}

.stats-table-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.stats-table-wrapper .el-table {
  max-width: 800px;
}

/* 单元格背景色 */
.cell-zero {
  color: #c0c4cc;
}

.cell-normal {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-weight: 500;
}

.cell-low {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-weight: 500;
  background-color: rgba(64, 158, 255, 0.15);
  color: #409eff;
}

.cell-medium {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-weight: 500;
  background-color: rgba(230, 162, 60, 0.15);
  color: #e6a23c;
}

.cell-high {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-weight: 500;
  background-color: rgba(103, 194, 58, 0.15);
  color: #67c23a;
}
</style>
