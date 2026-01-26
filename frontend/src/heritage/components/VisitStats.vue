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

        <!-- 图表区域 -->
        <div class="chart-container" v-loading="loading">
          <div ref="chartRef" class="chart"></div>
        </div>

        <!-- 数据表格 -->
        <div class="stats-table-wrapper">
          <el-table :data="visitStats" stripe style="width: 100%">
            <el-table-column prop="year" label="年份" width="100" />
            <el-table-column prop="total" label="当年到访" width="100" />
            <el-table-column prop="cultural" label="文化遗产" width="100" />
            <el-table-column prop="natural" label="自然遗产" width="100" />
            <el-table-column prop="mixed" label="混合遗产" width="100" />
            <el-table-column prop="cumulative_total" label="累计到访" width="100" />
            <el-table-column prop="cumulative_cultural" label="累计文化" width="100" />
            <el-table-column prop="cumulative_natural" label="累计自然" width="100" />
            <el-table-column prop="cumulative_mixed" label="累计混合" width="100" />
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
    let chart = null

    // 为 AppHeader 提供统计数据
    const pageStats = computed(() => {
      if (!visitStats.value || visitStats.value.length === 0) {
        return {
          total_heritage_sites: 0,
          visited_heritage_sites: 0,
          total_countries: 0,
          by_category: { C: 0, N: 0, M: 0 }
        }
      }
      const latest = visitStats.value[visitStats.value.length - 1]
      return {
        total_heritage_sites: 0,
        visited_heritage_sites: latest?.cumulative_total || 0,
        total_countries: 0,
        by_category: {
          C: latest?.cumulative_cultural || 0,
          N: latest?.cumulative_natural || 0,
          M: latest?.cumulative_mixed || 0
        }
      }
    })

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
      loading,
      pageStats,
      chartRef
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
  max-width: 1000px;
}
</style>
