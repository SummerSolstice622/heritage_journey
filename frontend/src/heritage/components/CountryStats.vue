<template>
  <div class="heritage-page">
    <!-- 顶部导航 -->
    <AppHeader 
      :stats="pageStats" 
      title="地区统计"
      subtitle="世界遗产地区分布统计"
      :show-actions="false"
    />

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 结果统计 -->
        <div class="result-bar">
          <div class="result-info">
            <el-select v-model="viewMode" style="width: 120px; margin-right: 16px;" @change="handleViewChange">
              <el-option label="按国家" value="country" />
              <el-option label="按洲际" value="continent" />
            </el-select>
            <span class="result-count">共 <strong>{{ currentStats.length }}</strong> 个{{ viewMode === 'country' ? '国家/地区' : '洲' }}拥有世界遗产</span>
            <el-button type="primary" size="small" @click="handleExport" style="margin-left: 16px;">
              <el-icon><Download /></el-icon>
              导出Excel
            </el-button>
          </div>
        </div>

        <!-- 统计表格 -->
        <div class="stats-table-wrapper">
          <el-table
            :data="sortedStats"
            stripe
            v-loading="loading"
            :default-sort="{ prop: 'total', order: 'descending' }"
            @sort-change="handleSortChange"
            style="width: 100%"
            max-height="calc(100vh - 360px)"
          >
            <el-table-column 
              :prop="viewMode === 'country' ? 'country' : 'continent'" 
              :label="viewMode === 'country' ? '国家/地区' : '洲'" 
              width="180"
              sortable="custom"
              fixed
            />
            <el-table-column 
              prop="total" 
              label="总数" 
              width="90"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge total">{{ row.total }}</span>
              </template>
            </el-table-column>
            <el-table-column 
              prop="cultural" 
              label="文化遗产" 
              width="100"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge cultural" v-if="row.cultural">{{ row.cultural }}</span>
                <span v-else class="zero">-</span>
              </template>
            </el-table-column>
            <el-table-column 
              prop="natural" 
              label="自然遗产" 
              width="100"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge natural" v-if="row.natural">{{ row.natural }}</span>
                <span v-else class="zero">-</span>
              </template>
            </el-table-column>
            <el-table-column 
              prop="mixed" 
              label="混合遗产" 
              width="100"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge mixed" v-if="row.mixed">{{ row.mixed }}</span>
                <span v-else class="zero">-</span>
              </template>
            </el-table-column>
            <el-table-column 
              v-if="viewMode === 'country'"
              prop="danger" 
              label="濒危遗产" 
              width="100"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge danger" v-if="row.danger">{{ row.danger }}</span>
                <span v-else class="zero">-</span>
              </template>
            </el-table-column>
            <el-table-column 
              v-if="viewMode === 'country'"
              prop="transboundary" 
              label="跨国遗产" 
              width="100"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge transboundary" v-if="row.transboundary">{{ row.transboundary }}</span>
                <span v-else class="zero">-</span>
              </template>
            </el-table-column>
            <el-table-column 
              prop="visited" 
              label="已到访" 
              width="100"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <span class="count-badge visited" v-if="row.visited">{{ row.visited }}</span>
                <span v-else class="zero">-</span>
              </template>
            </el-table-column>
            <el-table-column 
              prop="visited_percent" 
              label="到访率" 
              width="120"
              sortable="custom"
              align="center"
            >
              <template #default="{ row }">
                <el-progress 
                  :percentage="row.visited_percent" 
                  :stroke-width="12"
                  :show-text="true"
                  :color="getProgressColor(row.visited_percent)"
                />
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { Download } from '@element-plus/icons-vue'
import AppHeader from './AppHeader.vue'
import { heritageAPI } from '../../api'

export default {
  name: 'CountryStats',
  components: {
    AppHeader,
    Download
  },
  setup() {
    const countryStats = ref([])
    const continentStats = ref([])
    const loading = ref(false)
    const sortProp = ref('total')
    const sortOrder = ref('descending')
    const viewMode = ref('country')

    // 当前显示的数据
    const currentStats = computed(() => {
      return viewMode.value === 'country' ? countryStats.value : continentStats.value
    })

    // 为 AppHeader 提供统计数据
    const pageStats = computed(() => {
      const stats = currentStats.value
      if (!stats || stats.length === 0) {
        return {
          total_heritage_sites: 0,
          visited_heritage_sites: 0,
          total_countries: 0,
          by_category: { C: 0, N: 0, M: 0 }
        }
      }
      const totalHeritage = stats.reduce((sum, c) => sum + (c.total || 0), 0)
      const visitedHeritage = stats.reduce((sum, c) => sum + (c.visited || 0), 0)
      return {
        total_heritage_sites: totalHeritage,
        visited_heritage_sites: visitedHeritage,
        total_countries: countryStats.value.length,
        by_category: {
          C: stats.reduce((sum, c) => sum + (c.cultural || 0), 0),
          N: stats.reduce((sum, c) => sum + (c.natural || 0), 0),
          M: stats.reduce((sum, c) => sum + (c.mixed || 0), 0)
        }
      }
    })

    const fetchCountryStats = async () => {
      loading.value = true
      try {
        const response = await heritageAPI.getCountryStats()
        countryStats.value = response.data?.data || []
      } catch (error) {
        console.error('获取国家统计失败:', error)
        countryStats.value = []
      } finally {
        loading.value = false
      }
    }

    const fetchContinentStats = async () => {
      loading.value = true
      try {
        const response = await heritageAPI.getContinentStats(false)
        continentStats.value = response.data?.data || []
      } catch (error) {
        console.error('获取洲际统计失败:', error)
        continentStats.value = []
      } finally {
        loading.value = false
      }
    }

    const handleViewChange = () => {
      if (viewMode.value === 'continent' && continentStats.value.length === 0) {
        fetchContinentStats()
      }
    }

    const sortedStats = computed(() => {
      const data = [...currentStats.value]
      if (!sortProp.value) return data
      
      data.sort((a, b) => {
        let valA = a[sortProp.value]
        let valB = b[sortProp.value]
        
        // 字符串比较
        if (typeof valA === 'string') {
          valA = valA.localeCompare ? valA : String(valA)
          valB = valB.localeCompare ? valB : String(valB)
          return sortOrder.value === 'ascending' 
            ? valA.localeCompare(valB) 
            : valB.localeCompare(valA)
        }
        
        // 数字比较
        return sortOrder.value === 'ascending' 
          ? valA - valB 
          : valB - valA
      })
      
      return data
    })

    const handleSortChange = ({ prop, order }) => {
      sortProp.value = prop
      sortOrder.value = order || 'descending'
    }

    const getProgressColor = (percent) => {
      if (percent >= 80) return '#67c23a'
      if (percent >= 50) return '#409eff'
      if (percent >= 20) return '#e6a23c'
      return '#909399'
    }

    // 导出Excel
    const handleExport = async () => {
      try {
        if (viewMode.value === 'continent') {
          // 导出洲际统计
          const response = await heritageAPI.exportContinentStats()
          const blob = response.data
          const url = window.URL.createObjectURL(blob)
          const link = document.createElement('a')
          link.href = url
          link.download = '世界遗产洲际统计.xlsx'
          link.click()
          window.URL.revokeObjectURL(url)
        } else {
          // 导出国家统计
          const response = await heritageAPI.exportCountryStats()
          const blob = response.data
          const url = window.URL.createObjectURL(blob)
          const link = document.createElement('a')
          link.href = url
          link.download = '世界遗产国家统计.xlsx'
          link.click()
          window.URL.revokeObjectURL(url)
        }
      } catch (error) {
        console.error('导出失败:', error)
      }
    }

    onMounted(() => {
      fetchCountryStats()
    })

    return {
      countryStats,
      continentStats,
      currentStats,
      loading,
      pageStats,
      sortedStats,
      viewMode,
      handleViewChange,
      handleSortChange,
      getProgressColor,
      handleExport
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
  padding: 16px 0;
  margin-bottom: 16px;
  border-bottom: 1px solid #e2e8f0;
}

.result-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.result-count {
  color: var(--light-text);
  font-size: 14px;
}

.result-count strong {
  color: var(--primary-color);
  font-size: 18px;
  margin: 0 4px;
}

.stats-table-wrapper {
  margin-top: 16px;
}

.count-badge {
  display: inline-block;
  min-width: 32px;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
  text-align: center;
}

.count-badge.total {
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
}

.count-badge.cultural {
  background: rgba(230, 162, 60, 0.1);
  color: #e6a23c;
}

.count-badge.natural {
  background: rgba(103, 194, 58, 0.1);
  color: #67c23a;
}

.count-badge.mixed {
  background: rgba(144, 147, 153, 0.1);
  color: #909399;
}

.count-badge.danger {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

.count-badge.transboundary {
  background: rgba(64, 158, 255, 0.1);
  color: #409eff;
}

.count-badge.visited {
  background: rgba(103, 194, 58, 0.15);
  color: #67c23a;
}

.zero {
  color: #c0c4cc;
}

:deep(.el-progress__text) {
  font-size: 12px !important;
}
</style>
