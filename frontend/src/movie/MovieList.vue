<template>
  <div class="movie-page">
    <!-- 顶部导航 -->
    <div class="page-header">
      <div class="header-content">
        <h1 class="page-title">观影列表</h1>
        <p class="page-subtitle">记录我看过的电影</p>
      </div>
      <div class="header-stats">
        <div class="stat-item">
          <span class="stat-value">{{ stats.total || 0 }}</span>
          <span class="stat-label">部</span>
        </div>
      </div>
    </div>

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 过滤控件 -->
        <div class="filter-bar">
          <div class="filter-row">
            <el-select v-model="filters.year" @change="fetchRecords" placeholder="观看年份" clearable style="width: 130px">
              <el-option v-for="year in years" :key="year" :label="String(year)" :value="year" />
            </el-select>
            <el-select v-model="filters.month" @change="fetchRecords" placeholder="观看月份" clearable style="width: 110px">
              <el-option v-for="m in monthOptions" :key="m.value" :label="m.label" :value="m.value" />
            </el-select>
          </div>
        </div>

        <!-- 结果统计 -->
        <div class="result-bar">
          <span class="result-count">共 {{ pagination.total }} 部</span>
        </div>

        <!-- 电影列表 -->
        <div v-if="loading" class="loading">
          <div class="spinner"></div>
          <p>加载中...</p>
        </div>

        <div v-else-if="records.length === 0" class="empty-state">
          <h3>暂无观影记录</h3>
          <p>请尝试调整过滤条件</p>
        </div>

        <div v-else class="grid grid-3">
          <MovieCard
            v-for="record in records"
            :key="`${record.tmdb_id}-${record.watched_date}`"
            :record="record"
          />
        </div>

        <!-- 分页 -->
        <div class="pagination-bar" v-if="pagination.pages > 1">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pagination.limit"
            :total="pagination.total"
            layout="prev, pager, next"
            @current-change="fetchRecords"
          />
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import MovieCard from './components/MovieCard.vue'
import { movieAPI } from '../api.js'

export default {
  name: 'MovieList',
  components: { MovieCard },
  setup() {
    const loading = ref(false)
    const records = ref([])
    const years = ref([])
    const stats = ref({ total: 0 })
    const currentPage = ref(1)
    const pagination = reactive({
      page: 1,
      limit: 20,
      total: 0,
      pages: 0
    })

    const filters = reactive({
      year: '',
      month: ''
    })

    const monthOptions = [
      { value: '01', label: '1月' },
      { value: '02', label: '2月' },
      { value: '03', label: '3月' },
      { value: '04', label: '4月' },
      { value: '05', label: '5月' },
      { value: '06', label: '6月' },
      { value: '07', label: '7月' },
      { value: '08', label: '8月' },
      { value: '09', label: '9月' },
      { value: '10', label: '10月' },
      { value: '11', label: '11月' },
      { value: '12', label: '12月' }
    ]

    const fetchYears = async () => {
      try {
        const res = await movieAPI.getYears()
        if (res.data.success) {
          years.value = res.data.data
        }
      } catch (error) {
        console.error('获取年份失败:', error)
      }
    }

    const fetchStats = async () => {
      try {
        const res = await movieAPI.getStats()
        if (res.data.success) {
          stats.value = res.data.data
        }
      } catch (error) {
        console.error('获取统计失败:', error)
      }
    }

    const fetchRecords = async () => {
      loading.value = true
      try {
        const params = {
          page: currentPage.value,
          limit: pagination.limit,
          year: filters.year || undefined,
          month: filters.month || undefined
        }
        const res = await movieAPI.getRecords(params)
        if (res.data.success) {
          records.value = res.data.data
          Object.assign(pagination, res.data.pagination)
        }
      } catch (error) {
        console.error('获取观影记录失败:', error)
      } finally {
        loading.value = false
      }
    }

    onMounted(() => {
      fetchYears()
      fetchStats()
      fetchRecords()
    })

    return {
      loading,
      records,
      years,
      stats,
      currentPage,
      pagination,
      filters,
      monthOptions,
      fetchRecords
    }
  }
}
</script>

<style scoped>
.movie-page {
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 60px);
}

.page-header {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  flex-direction: column;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: var(--dark-text, #1e293b);
  margin: 0;
}

.page-subtitle {
  font-size: 14px;
  color: var(--light-text, #64748b);
  margin: 4px 0 0 0;
}

.header-stats {
  display: flex;
  gap: 24px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 32px;
  font-weight: 600;
  color: var(--primary-color, #6366f1);
}

.stat-label {
  font-size: 14px;
  color: var(--light-text, #64748b);
  margin-left: 4px;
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

.filter-bar {
  margin-bottom: 16px;
}

.filter-row {
  display: flex;
  gap: 12px;
}

.result-bar {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 16px;
}

.result-count {
  font-size: 14px;
  color: var(--light-text, #64748b);
}

.loading,
.empty-state {
  padding: 60px 20px;
  text-align: center;
  color: var(--light-text, #64748b);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color, #e2e8f0);
  border-top-color: var(--primary-color, #6366f1);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.pagination-bar {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}

/* 网格布局 - 与遗产列表一致 */
.grid {
  display: grid;
  gap: 20px;
}

.grid-3 {
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
}
</style>
