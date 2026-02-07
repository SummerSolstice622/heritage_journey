<template>
  <div class="statistics-page">
    <!-- 顶部导航 -->
    <HeaderCard title="观影统计" subtitle="数据分析与可视化">
    </HeaderCard>

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 三个图表并排显示 -->
        <div class="charts-grid">
          <!-- 按年份统计 -->
          <div class="chart-container">
            <h3>历年观影统计</h3>
            <div id="yearChart" class="chart"></div>
          </div>

          <!-- 按出品年代统计 -->
          <div class="chart-container">
            <h3>按出品年代统计</h3>
            <div id="decadeChart" class="chart"></div>
          </div>

          <!-- 按评分统计 -->
          <div class="chart-container">
            <h3>按评分区间统计</h3>
            <div id="ratingChart" class="chart"></div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import HeaderCard from '../components/HeaderCard.vue'
import { movieAPI } from '../api.js'

export default {
  name: 'Statistics',
  components: { HeaderCard },
  setup() {
    const yearChartInstance = ref(null)
    const decadeChartInstance = ref(null)
    const ratingChartInstance = ref(null)

    const initCharts = async () => {
      try {
        const res = await movieAPI.getStatistics()
        if (res.data.success) {
          const stats = res.data.data
          renderYearChart(stats.by_year)
          renderDecadeChart(stats.by_decade)
          renderRatingChart(stats.by_rating)
        }
      } catch (error) {
        console.error('获取统计数据失败:', error)
      }
    }

    const renderYearChart = (data) => {
      const chartDom = document.getElementById('yearChart')
      yearChartInstance.value = echarts.init(chartDom)

      // 按年份排序（从早到晚）
      const sortedData = [...data].sort((a, b) => a.year - b.year)
      const years = sortedData.map(item => String(item.year))
      const counts = sortedData.map(item => item.count)

      const option = {
        title: { show: false },
        tooltip: { trigger: 'axis' },
        grid: {
          left: 50,
          right: 50,
          top: 20,
          bottom: 60,
          containLabel: false
        },
        xAxis: {
          type: 'category',
          data: years,
          axisLabel: {
            interval: Math.floor(years.length / 10) || 0,  // 自动调整间隔显示
            rotate: 45,
            fontSize: 12,
            margin: 8
          }
        },
        yAxis: {
          type: 'value',
          name: '电影数',
          axisLabel: { margin: 8 }
        },
        series: [{
          data: counts,
          type: 'bar',
          itemStyle: {
            color: '#6366f1',
            borderRadius: [4, 4, 0, 0]
          },
          label: {
            show: counts.length <= 20,  // 数据少于20条时显示标签
            position: 'top',
            fontSize: 11
          }
        }]
      }

      // 根据数据量动态调整容器宽度和高度
      const containerWidth = Math.max(600, years.length * 40)
      chartDom.style.minWidth = containerWidth + 'px'
      chartDom.style.minHeight = '400px'
      yearChartInstance.value.setOption(option)
    }

    const renderDecadeChart = (data) => {
      const chartDom = document.getElementById('decadeChart')
      decadeChartInstance.value = echarts.init(chartDom)

      // 按年代排序（从早到晚）
      const sortedData = [...data].sort((a, b) => {
        const aStart = parseInt(a.decade.substring(0, 4))
        const bStart = parseInt(b.decade.substring(0, 4))
        return aStart - bStart
      })
      const decades = sortedData.map(item => item.decade)
      const counts = sortedData.map(item => item.count)

      const option = {
        title: { show: false },
        tooltip: { trigger: 'axis' },
        grid: {
          left: 80,
          right: 50,
          top: 20,
          bottom: 40,
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: decades,
          axisLabel: {
            interval: 0,
            rotate: 45,
            fontSize: 12,
            margin: 8
          }
        },
        yAxis: {
          type: 'value',
          name: '电影数',
          axisLabel: { margin: 8 }
        },
        series: [{
          data: counts,
          type: 'bar',
          itemStyle: {
            color: '#10b981',
            borderRadius: [4, 4, 0, 0]
          },
          label: {
            show: counts.length <= 20,
            position: 'top',
            fontSize: 11
          }
        }]
      }

      const containerWidth = Math.max(600, decades.length * 50)
      chartDom.style.minWidth = containerWidth + 'px'
      chartDom.style.minHeight = '400px'
      decadeChartInstance.value.setOption(option)
    }

    const renderRatingChart = (data) => {
      const chartDom = document.getElementById('ratingChart')
      ratingChartInstance.value = echarts.init(chartDom)

      // 按评分范围排序
      const sortedData = [...data].sort((a, b) => {
        const aStart = parseFloat(a.range.split('-')[0])
        const bStart = parseFloat(b.range.split('-')[0])
        return aStart - bStart
      })
      const ranges = sortedData.map(item => item.range)
      const counts = sortedData.map(item => item.count)

      const option = {
        title: { show: false },
        tooltip: { trigger: 'axis' },
        grid: {
          left: 50,
          right: 50,
          top: 20,
          bottom: 40,
          containLabel: false
        },
        xAxis: {
          type: 'category',
          data: ranges,
          axisLabel: {
            interval: 0,
            fontSize: 12,
            margin: 8
          }
        },
        yAxis: {
          type: 'value',
          name: '电影数',
          axisLabel: { margin: 8 }
        },
        series: [{
          data: counts,
          type: 'bar',
          itemStyle: {
            color: '#f59e0b',
            borderRadius: [4, 4, 0, 0]
          },
          label: {
            show: counts.length <= 20,
            position: 'top',
            fontSize: 11
          }
        }]
      }

      chartDom.style.minWidth = '600px'
      chartDom.style.minHeight = '400px'
      ratingChartInstance.value.setOption(option)
    }

    onMounted(() => {
      initCharts()
      // 响应式处理
      window.addEventListener('resize', () => {
        yearChartInstance.value?.resize()
        decadeChartInstance.value?.resize()
        ratingChartInstance.value?.resize()
      })
    })

    return {
      yearChartInstance,
      decadeChartInstance,
      ratingChartInstance
    }
  }
}
</script>

<style scoped>
.statistics-page {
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

.charts-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
  margin-top: 24px;
}

.chart-container {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow-x: auto;
}

.chart-container h3 {
  margin: 0 0 16px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.chart {
  width: 100%;
  min-height: 400px;
  display: flex;
  justify-content: flex-start;
}
</style>
