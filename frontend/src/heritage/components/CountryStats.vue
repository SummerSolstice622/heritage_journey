<template>
  <div class="heritage-page">
    <!-- 顶部导航 -->
    <AppHeader :stats="pageStats" />

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 结果统计 -->
        <div class="result-bar">
          <div class="result-info">
            <span class="result-count">共 <strong>{{ countryStats.length }}</strong> 个国家/地区拥有世界遗产</span>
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
              prop="country" 
              label="国家/地区" 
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

    <!-- 底部 -->
    <AppFooter />
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import AppHeader from './AppHeader.vue'
import AppFooter from './AppFooter.vue'
import { heritageAPI } from '../../api'

export default {
  name: 'CountryStats',
  components: {
    AppHeader,
    AppFooter
  },
  setup() {
    const countryStats = ref([])
    const loading = ref(false)
    const sortProp = ref('total')
    const sortOrder = ref('descending')

    // 为 AppHeader 提供统计数据
    const pageStats = computed(() => {
      const totalHeritage = countryStats.value.reduce((sum, c) => sum + c.total, 0)
      const visitedHeritage = countryStats.value.reduce((sum, c) => sum + c.visited, 0)
      return {
        total_heritage_sites: totalHeritage,
        visited_heritage_sites: visitedHeritage,
        total_countries: countryStats.value.length,
        by_category: {
          C: countryStats.value.reduce((sum, c) => sum + c.cultural, 0),
          N: countryStats.value.reduce((sum, c) => sum + c.natural, 0),
          M: countryStats.value.reduce((sum, c) => sum + c.mixed, 0)
        }
      }
    })

    const fetchCountryStats = async () => {
      loading.value = true
      try {
        const response = await heritageAPI.getCountryStats()
        countryStats.value = response.data.data
      } catch (error) {
        console.error('获取国家统计失败:', error)
      } finally {
        loading.value = false
      }
    }

    const sortedStats = computed(() => {
      const data = [...countryStats.value]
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

    onMounted(() => {
      fetchCountryStats()
    })

    return {
      countryStats,
      loading,
      pageStats,
      sortedStats,
      handleSortChange,
      getProgressColor
    }
  }
}
</script>

<style scoped>
.heritage-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.page-main {
  flex: 1;
  padding-bottom: 40px;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
}

.result-bar {
  background: white;
  border-radius: 12px;
  padding: 16px 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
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
  background: white;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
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
