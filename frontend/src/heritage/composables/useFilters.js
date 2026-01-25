import { ref } from 'vue'
import { heritageAPI } from '../../api'

export function useFilters(onFilterChange) {
  const countries = ref([])
  const categories = ref([])
  const years = ref([])
  const visitYears = ref([])

  const fetchCountries = async (params = {}) => {
    try {
      const response = await heritageAPI.getCountries(params)
      countries.value = response.data.data
    } catch (error) {
      console.error('获取国家列表失败:', error)
    }
  }

  const fetchCategories = async (params = {}) => {
    try {
      const response = await heritageAPI.getCategories(params)
      categories.value = response.data.data
    } catch (error) {
      console.error('获取类别列表失败:', error)
    }
  }

  const fetchYears = async (params = {}) => {
    try {
      const response = await heritageAPI.getYears(params)
      years.value = response.data.data
    } catch (error) {
      console.error('获取年份列表失败:', error)
    }
  }

  const fetchVisitYears = async (params = {}) => {
    try {
      const response = await heritageAPI.getVisitYears(params)
      visitYears.value = response.data.data
    } catch (error) {
      console.error('获取到访年份列表失败:', error)
    }
  }

  // 获取联动数据
  const fetchFilterOptions = (filters) => {
    const params = {}
    if (filters.category) params.category = filters.category
    if (filters.country) params.country = filters.country
    if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
    if (filters.search) params.search = filters.search
    if (filters.visit_year) params.visit_year = filters.visit_year
    
    // Boolean 参数 - 只有为 true 时才传递
    if (filters.visited_only) params.visited = true
    if (filters.transboundary) params.transboundary = true
    if (filters.danger) params.danger = true

    fetchCountries(params)
    fetchCategories(params)
    fetchYears(params)
    fetchVisitYears(params)
  }

  // 处理过滤条件变化
  const handleFilterChange = ({ trigger, ...filters }) => {
    if (trigger) {
      fetchFilterOptions(filters)
    }
    onFilterChange?.(filters)
  }

  // 重置过滤条件
  const handleReset = () => {
    fetchFilterOptions({})
    onFilterChange?.({})
  }

  return {
    countries,
    categories,
    years,
    visitYears,
    fetchFilterOptions,
    handleFilterChange,
    handleReset
  }
}
