import { ref, reactive, watch } from 'vue'
import { heritageAPI } from '../../api'

export function useSites(initialPageSize = 12) {
  const sites = ref([])
  const allSites = ref([])  // 地图模式下用的所有数据
  const loading = ref(false)
  const pagination = ref(null)
  const byCategory = ref({})
  const pageSize = ref(initialPageSize)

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
      const params = {
        page: currentPage.value,
        limit: pageSize.value
      }
      
      // 只添加有值的参数
      if (filters.country) params.country = filters.country
      if (filters.category) params.category = filters.category
      if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
      if (filters.search) params.search = filters.search
      if (filters.visit_year) params.visit_year = filters.visit_year
      
      // Boolean 参数 - 只有为 true 时才传递
      if (filters.visited_only) params.visited = true
      if (filters.transboundary) params.transboundary = true
      if (filters.danger) params.danger = true
      
      const response = await heritageAPI.getSites(params)
      sites.value = response.data.data
      pagination.value = response.data.pagination
      byCategory.value = response.data.by_category || {}
    } catch (error) {
      console.error('获取遗产列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  // 获取所有遗产（用于地图显示）
  const fetchAllSites = async () => {
    loading.value = true
    try {
      const params = {}
      
      // 只添加有值的参数
      if (filters.country) params.country = filters.country
      if (filters.category) params.category = filters.category
      if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
      if (filters.search) params.search = filters.search
      if (filters.visit_year) params.visit_year = filters.visit_year
      
      // Boolean 参数 - 只有为 true 时才传递
      if (filters.visited_only) params.visited = true
      if (filters.transboundary) params.transboundary = true
      if (filters.danger) params.danger = true
      
      const response = await heritageAPI.getAllSites(params)
      allSites.value = response.data.data
    } catch (error) {
      console.error('获取所有遗产失败:', error)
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

  // 设置每页数量
  const setPageSize = (size) => {
    pageSize.value = size
    currentPage.value = 1  // 重置到第一页
  }

  // 监听页码变化
  watch(currentPage, () => {
    fetchSites()
  })

  return {
    sites,
    allSites,
    loading,
    pagination,
    byCategory,
    filters,
    currentPage,
    fetchSites,
    fetchAllSites,
    resetAndFetch,
    setFilters,
    setPageSize
  }
}
