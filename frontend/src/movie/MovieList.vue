<template>
  <div class="movie-page">
    <!-- 顶部导航 -->
    <HeaderCard title="观影列表" subtitle="记录我看过的电影">
      <template #stats v-if="stats">
        <div class="stat-item">
          <span class="stat-value">{{ stats.total || 0 }}</span>
          <span class="stat-label">部</span>
        </div>
      </template>
    </HeaderCard>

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
            <el-select v-model="filters.decade" @change="fetchRecords" placeholder="出品年代" clearable style="width: 130px">
              <el-option v-for="d in decades" :key="d" :label="d" :value="d" />
            </el-select>
            <el-select v-model="filters.vote_count_min" @change="fetchRecords" placeholder="评分人数" clearable style="width: 130px">
              <el-option v-for="v in voteCountOptions" :key="v.value" :label="v.label" :value="v.value" />
            </el-select>
            <el-input v-model="filters.search" @input="onSearch" placeholder="搜索电影名" clearable style="width: 160px">
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-select v-model="filters.sort_by" @change="fetchRecords" placeholder="排序" style="width: 140px">
              <el-option v-for="s in sortOptions" :key="s.value" :label="s.label" :value="s.value" />
            </el-select>
            <div class="rating-filter">
              <span class="rating-label">评分</span>
              <el-slider
                v-model="ratingRange"
                range
                :min="0"
                :max="10"
                :step="0.5"
                :marks="ratingMarks"
                :tooltip-formatter="(val) => val + '分'"
                @input="onRatingChange"
                style="width: 200px"
              />
              <el-button
                v-if="ratingRange[0] !== 0 || ratingRange[1] !== 10"
                type="info"
                link
                size="small"
                @click="clearRatingFilter"
              >
                重置
              </el-button>
            </div>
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
import { ref, reactive, onMounted, watch } from 'vue'
import { Search } from '@element-plus/icons-vue'
import MovieCard from './components/MovieCard.vue'
import HeaderCard from '../components/HeaderCard.vue'
import { movieAPI } from '../api.js'

export default {
  name: 'MovieList',
  components: { MovieCard, HeaderCard, Search },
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
      month: '',
      decade: '',
      rating_min: null,
      rating_max: null,
      vote_count_min: null,
      search: '',
      sort_by: 'watched_date'
    })

    const ratingRange = ref([0, 10])

    const ratingMarks = {
      0: '0',
      5: '5',
      10: '10'
    }

    const decades = [
      '1920s', '1930s', '1940s', '1950s', '1960s',
      '1970s', '1980s', '1990s', '2000s', '2010s', '2020s'
    ]

    const voteCountOptions = [
      { value: 100, label: '100+人' },
      { value: 500, label: '500+人' },
      { value: 1000, label: '1000+人' },
      { value: 5000, label: '5000+人' },
      { value: 10000, label: '1万+人' },
      { value: 50000, label: '5万+人' },
      { value: 100000, label: '10万+人' }
    ]

    const sortOptions = [
      { value: 'watched_date', label: '观看日期' },
      { value: 'release_date', label: '出品年份' },
      { value: 'vote_average', label: '评分' },
      { value: 'vote_count', label: '评分人数' }
    ]

    let searchTimer = null
    const onSearch = () => {
      if (searchTimer) clearTimeout(searchTimer)
      searchTimer = setTimeout(() => {
        fetchRecords()
      }, 300)
    }

    const onRatingChange = () => {
      filters.rating_min = ratingRange.value[0]
      filters.rating_max = ratingRange.value[1]
      fetchRecords()
    }

    const clearRatingFilter = () => {
      ratingRange.value = [0, 10]
      filters.rating_min = null
      filters.rating_max = null
      fetchRecords()
    }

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
          years.value = res.data.data.filter(y => y)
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
          month: filters.month || undefined,
          decade: filters.decade || undefined,
          rating_min: filters.rating_min || undefined,
          rating_max: filters.rating_max || undefined,
          vote_count_min: filters.vote_count_min || undefined,
          search: filters.search || undefined,
          sort_by: filters.sort_by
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
      decades,
      voteCountOptions,
      sortOptions,
      ratingRange,
      ratingMarks,
      onSearch,
      onRatingChange,
      clearRatingFilter,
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
  align-items: center;
}

.rating-filter {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rating-label {
  font-size: 14px;
  color: var(--light-text, #64748b);
  white-space: nowrap;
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
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

/* 电影卡片在flex容器中的样式 */
.grid > :deep(.movie-card) {
  flex: 1 1 320px;
  min-width: 320px;
}
</style>
