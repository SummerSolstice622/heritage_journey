import { ref, reactive, watch } from 'vue'
import { heritageAPI } from '../../api'

export function useSites() {
  const sites = ref([])
  const loading = ref(false)
  const pagination = ref(null)
  const byCategory = ref({})

  const filters = reactive({
    country: '',
    category: '',
    date_inscribed: '',
    visit_year: '',
    search: '',
    visited_only: false,
    transboundary: false,
    danger: false
  })

  const currentPage = ref(1)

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
        transboundary: filters.transboundary ? 'true' : undefined,
        danger: filters.danger ? 'true' : undefined,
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

  // 重置并获取
  const resetAndFetch = () => {
    currentPage.value = 1
    fetchSites()
  }

  // 设置过滤器
  const setFilters = (newFilters) => {
    Object.assign(filters, newFilters)
    resetAndFetch()
  }

  // 监听页码变化
  watch(currentPage, () => {
    fetchSites()
  })

  return {
    sites,
    loading,
    pagination,
    byCategory,
    filters,
    currentPage,
    fetchSites,
    resetAndFetch,
    setFilters
  }
}
