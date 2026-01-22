<template>
  <div class="app-wrapper">
    <!-- 顶部导航 -->
    <header class="app-header">
      <div class="container">
        <div class="header-content">
          <h1>世界遗产浏览器</h1>
          <div class="header-stats">
            <span v-if="stats">
              {{ stats.total_sites }} 处遗产 |
              {{ stats.visited_sites }} 处已到访 |
              {{ stats.total_countries }} 个国家
            </span>
          </div>
        </div>
      </div>
    </header>

    <!-- 主要内容 -->
    <main class="app-main">
      <div class="container">
        <!-- 过滤和搜索 -->
        <div class="filter-bar card">
          <div class="filter-row">
            <div class="filter-item">
              <label>国家</label>
              <select v-model="filters.country" @change="onCountryChange">
                <option value="">所有国家</option>
                <option v-for="country in countries" :key="country.country_en" :value="country.country_en">
                  {{ country.country_zh || country.country_en }}
                </option>
              </select>
            </div>
            <div class="filter-item">
              <label>类别</label>
              <select v-model="filters.category" @change="onCategoryChange">
                <option value="">所有类别</option>
                <option v-for="cat in categories" :key="cat" :value="cat">
                  {{ cat === 'C' ? '文化遗产 (C)' : cat === 'N' ? '自然遗产 (N)' : '混合遗产 (C/N)' }}
                </option>
              </select>
            </div>
            <div class="filter-item">
              <label>列入年份</label>
              <select v-model="filters.date_inscribed" @change="onDateInscribedChange">
                <option value="">所有年份</option>
                <option v-for="year in years" :key="year" :value="year">
                  {{ year }}
                </option>
              </select>
            </div>
            <div class="filter-item">
              <label>到访年份</label>
              <select v-model="filters.visit_year" @change="onVisitYearChange">
                <option value="">所有年份</option>
                <option v-for="year in visitYears" :key="year" :value="year">
                  {{ year }}
                </option>
              </select>
            </div>
            <div class="filter-item">
              <label>搜索</label>
              <input
                v-model="filters.search"
                @keyup.enter="currentPage = 1"
                placeholder="输入名称..."
              />
            </div>
            <div class="filter-item checkbox-item">
              <label>
                <input type="checkbox" v-model="filters.visited_only" @change="onVisitedChange" />
                只显示已到访
              </label>
            </div>
            <button class="btn btn-sm" @click="resetFilters">清除</button>
          </div>
        </div>

        <!-- 过滤结果数量 -->
        <div class="filter-result">
          <span v-if="pagination">共找到 {{ pagination.total }} 处遗产</span>
          <span v-if="byCategory && Object.keys(byCategory).length" class="category-stats">
            (文化遗产: {{ byCategory['C'] || 0 }},
            自然遗产: {{ byCategory['N'] || 0 }},
            混合遗产: {{ byCategory['C/N'] || 0 }})
          </span>
        </div>

        <!-- 遗产列表 -->
        <div v-if="loading" class="loading">
          <div class="spinner"></div>
          <p>加载中...</p>
        </div>

        <div v-else-if="sites.length === 0" class="empty-state">
          <h3>未找到遗产</h3>
          <p>请尝试调整过滤条件</p>
        </div>

        <div v-else class="grid grid-3">
          <SiteCard
            v-for="site in sites"
            :key="site.unique_number"
            :site="site"
            @toggle-visit="toggleVisit"
          />
        </div>

        <!-- 分页 -->
        <div v-if="pagination && pagination.pages > 1" class="pagination">
          <button :disabled="currentPage === 1" @click="currentPage = 1">首页</button>
          <button :disabled="currentPage === 1" @click="currentPage--">上一页</button>
          <span class="page-info">第 {{ currentPage }} / {{ pagination.pages }} 页</span>
          <button :disabled="currentPage === pagination.pages" @click="currentPage++">下一页</button>
          <button :disabled="currentPage === pagination.pages" @click="currentPage = pagination.pages">末页</button>
        </div>
      </div>
    </main>

    <!-- 日期选择弹窗 -->
    <div v-if="showDatePicker" class="modal-overlay" @click="closeDatePicker">
      <div class="modal" @click.stop>
        <h3>选择访问日期</h3>
        <p>{{ selectedSite?.name_zh || selectedSite?.name_en }}</p>
        <input type="date" v-model="selectedDate" class="date-input" />
        <div class="modal-actions">
          <button class="btn" @click="closeDatePicker">取消</button>
          <button class="btn btn-primary" @click="confirmVisit">确认</button>
        </div>
      </div>
    </div>

    <!-- 取消到访确认弹窗 -->
    <div v-if="showUnvisitConfirm" class="modal-overlay" @click="closeUnvisitConfirm">
      <div class="modal modal-warning" @click.stop>
        <div class="modal-icon">
          <span class="icon">?</span>
        </div>
        <h3>取消到访标记</h3>
        <p>确定要取消 "{{ selectedSite?.name_zh || selectedSite?.name_en }}" 的到访标记吗？</p>
        <p class="visit-info" v-if="selectedSite?.visit_date">
          当前访问日期: {{ selectedSite.visit_date }}
        </p>
        <div class="modal-actions">
          <button class="btn" @click="closeUnvisitConfirm">否，取消</button>
          <button class="btn btn-danger" @click="confirmUnvisit">是，确认取消</button>
        </div>
      </div>
    </div>

    <!-- 底部 -->
    <footer class="app-footer">
      <p>世界遗产浏览器 | 数据来自 UNESCO 世界遗产列表</p>
    </footer>
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch } from 'vue'
import { heritageAPI } from './api'
import SiteCard from './components/SiteCard.vue'

export default {
  name: 'App',
  components: { SiteCard },
  setup() {
    const sites = ref([])
    const countries = ref([])
    const categories = ref([])
    const years = ref([])
    const visitYears = ref([])
    const stats = ref(null)
    const loading = ref(false)
    const currentPage = ref(1)
    const pagination = ref(null)
    const byCategory = ref({})

    // 日期弹窗相关
    const showDatePicker = ref(false)
    const showUnvisitConfirm = ref(false)
    const selectedSite = ref(null)
    const selectedDate = ref('')

    const filters = reactive({
      country: '',
      category: '',
      date_inscribed: '',
      visit_year: '',
      search: '',
      visited_only: false
    })

    // 获取遗产列表
    const fetchSites = async () => {
      loading.value = true
      try {
        const response = await heritageAPI.getSites({
          country: filters.country || undefined,
          category: filters.category || undefined,
          date_inscribed: filters.date_inscribed || undefined,
          search: filters.search || undefined,
          visited: filters.visited_only ? 'true' : undefined,
          visit_year: filters.visit_year || undefined,
          page: currentPage.value,
          limit: 12
        })
        sites.value = response.data.data
        pagination.value = response.data.pagination
        byCategory.value = response.data.by_category || {}
      } catch (error) {
        console.error('获取遗产列表失败:', error)
      } finally {
        loading.value = false
      }
    }

    // 获取国家列表（支持按所有条件筛选）
    const fetchCountries = async () => {
      try {
        const params = {}
        if (filters.visited_only) params.visited = 'true'
        if (filters.visit_year) params.visit_year = filters.visit_year
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        const response = await heritageAPI.getCountries(params)
        countries.value = response.data.data
      } catch (error) {
        console.error('获取国家列表失败:', error)
      }
    }

    // 获取类别列表（支持按所有条件筛选）
    const fetchCategories = async () => {
      try {
        const params = {}
        if (filters.country) params.country = filters.country
        if (filters.visited_only) params.visited = 'true'
        if (filters.visit_year) params.visit_year = filters.visit_year
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        const response = await heritageAPI.getCategories(params)
        categories.value = response.data.data
      } catch (error) {
        console.error('获取类别列表失败:', error)
      }
    }

    // 获取年份列表（支持按所有条件筛选）
    const fetchYears = async () => {
      try {
        const params = {}
        if (filters.country) params.country = filters.country
        if (filters.category) params.category = filters.category
        if (filters.visited_only) params.visited = 'true'
        if (filters.visit_year) params.visit_year = filters.visit_year
        const response = await heritageAPI.getYears(params)
        years.value = response.data.data
      } catch (error) {
        console.error('获取年份列表失败:', error)
      }
    }

    // 获取到访年份列表（支持按所有条件筛选）
    const fetchVisitYears = async () => {
      try {
        const params = {}
        if (filters.country) params.country = filters.country
        if (filters.category) params.category = filters.category
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        const response = await heritageAPI.getVisitYears(params)
        visitYears.value = response.data.data
      } catch (error) {
        console.error('获取到访年份列表失败:', error)
      }
    }

    // 获取统计信息
    const fetchStats = async () => {
      try {
        const response = await heritageAPI.getStats()
        stats.value = response.data.data
      } catch (error) {
        console.error('获取统计信息失败:', error)
      }
    }

    // 国家变化时更新其他下拉框选项（不清空任何已选条件）
    const onCountryChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 类别变化时更新其他下拉框选项（不清空任何已选条件）
    const onCategoryChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 列入年份变化时更新其他下拉框选项（不清空任何已选条件）
    const onDateInscribedChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchCountries()
      fetchCategories()
      fetchVisitYears()
      fetchSites()
    }

    // 到访复选框变化时更新下拉框选项（不清空任何已选条件）
    const onVisitedChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 到访年份变化时更新其他下拉框选项（不清空任何已选条件）
    const onVisitYearChange = () => {
      currentPage.value = 1
      // 选择到访年份后自动勾选"只显示已到访"
      if (filters.visit_year) {
        filters.visited_only = true
      }
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchSites()
    }

    // 打开日期选择器
    const openDatePicker = (uniqueNumber) => {
      const site = sites.value.find(s => s.unique_number === uniqueNumber)
      selectedSite.value = site
      selectedDate.value = site?.visit_date || ''
      showDatePicker.value = true
    }

    // 关闭日期选择器
    const closeDatePicker = () => {
      showDatePicker.value = false
      selectedSite.value = null
      selectedDate.value = ''
    }

    // 确认访问
    const confirmVisit = async () => {
      if (!selectedDate.value) {
        alert('请选择访问日期')
        return
      }

      try {
        await heritageAPI.addVisit(selectedSite.value.unique_number, selectedDate.value)
        if (selectedSite.value) {
          selectedSite.value.visit_date = selectedDate.value
        }
        await fetchStats()
        closeDatePicker()
      } catch (error) {
        console.error('保存访问记录失败:', error)
      }
    }

    // 取消访问
    const removeVisit = async (uniqueNumber) => {
      try {
        await heritageAPI.removeVisit(uniqueNumber)
        const site = sites.value.find(s => s.unique_number === uniqueNumber)
        if (site) {
          site.visit_date = null
        }
        await fetchStats()
      } catch (error) {
        console.error('取消访问失败:', error)
      }
    }

    // 统一处理访问切换
    const toggleVisit = (uniqueNumber) => {
      const site = sites.value.find(s => s.unique_number === uniqueNumber)
      if (site?.visit_date) {
        selectedSite.value = site
        showUnvisitConfirm.value = true
      } else {
        openDatePicker(uniqueNumber)
      }
    }

    // 关闭取消确认弹窗
    const closeUnvisitConfirm = () => {
      showUnvisitConfirm.value = false
      selectedSite.value = null
    }

    // 确认取消到访
    const confirmUnvisit = async () => {
      if (selectedSite.value) {
        await removeVisit(selectedSite.value.unique_number)
        closeUnvisitConfirm()
      }
    }

    // 重置过滤
    const resetFilters = () => {
      filters.country = ''
      filters.category = ''
      filters.date_inscribed = ''
      filters.visit_year = ''
      filters.search = ''
      filters.visited_only = false
      currentPage.value = 1
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 监听
    watch(currentPage, fetchSites)
    watch(() => [filters.country, filters.category, filters.date_inscribed, filters.visit_year, filters.search, filters.visited_only], () => {
      fetchSites()
    })

    onMounted(() => {
      fetchSites()
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchStats()
    })

    return {
      sites, countries, categories, years, visitYears, stats, loading, currentPage, pagination, byCategory,
      filters, showDatePicker, showUnvisitConfirm, selectedSite, selectedDate,
      fetchSites, fetchCountries, fetchCategories, fetchYears, fetchVisitYears, fetchStats,
      onCountryChange, onCategoryChange, onDateInscribedChange, onVisitedChange, onVisitYearChange, openDatePicker, closeDatePicker,
      confirmVisit, closeUnvisitConfirm, confirmUnvisit, toggleVisit, resetFilters
    }
  }
}
</script>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.app-header {
  background: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 30px 0;
  margin-bottom: 40px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.header-content h1 {
  font-size: 32px;
  color: var(--dark-text);
}

.header-stats {
  font-size: 16px;
  color: #718096;
}

.app-main {
  flex: 1;
  padding-bottom: 40px;
}

.filter-bar {
  margin-bottom: 30px;
}

.filter-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  align-items: flex-end;
}

.filter-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-item label {
  font-size: 14px;
  font-weight: 500;
  color: var(--dark-text);
}

.checkbox-item {
  flex-direction: row;
  align-items: center;
}

.checkbox-item label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.checkbox-item input[type="checkbox"] {
  width: 18px;
  height: 18px;
}

.page-info {
  display: flex;
  align-items: center;
  min-width: 100px;
  text-align: center;
  font-weight: 500;
  color: var(--dark-text);
}

.app-footer {
  background: white;
  text-align: center;
  padding: 20px;
  margin-top: 40px;
  color: #718096;
  border-top: 1px solid var(--border-color);
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: white;
  padding: 24px;
  border-radius: 12px;
  min-width: 320px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
}

.modal h3 {
  margin: 0 0 8px;
  color: var(--dark-text);
}

.modal p {
  color: #718096;
  margin-bottom: 16px;
}

.date-input {
  width: 100%;
  padding: 12px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 16px;
  margin-bottom: 16px;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.modal-warning {
  text-align: center;
}

.modal-icon {
  width: 60px;
  height: 60px;
  background: #fef3cd;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.modal-icon .icon {
  font-size: 28px;
  color: #856404;
  font-weight: bold;
}

.modal-warning h3 {
  color: #856404;
}

.visit-info {
  background: #f8f9fa;
  padding: 8px 12px;
  border-radius: 6px;
  color: #6c757d;
  font-size: 14px;
}

.btn-danger {
  background: #dc3545;
  color: white;
  border-color: #dc3545;
}

.btn-danger:hover {
  background: #c82333;
  border-color: #bd2130;
}

.filter-result {
  margin-bottom: 20px;
  font-size: 15px;
  color: #4a5568;
  font-weight: 500;
}

.category-stats {
  font-weight: normal;
  color: #4a5568;
  margin-left: 4px;
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 15px;
  }

  .filter-row {
    grid-template-columns: 1fr;
  }
}
</style>
