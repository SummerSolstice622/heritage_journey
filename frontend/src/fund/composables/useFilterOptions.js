import { ref, computed } from 'vue'
import axios from 'axios'

const API_BASE = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:5001') + '/fund'

export function useFilterOptions() {
  const indices = ref([])
  const fundTypes = ref([])
  const categories = ref([])
  const currencies = ref([])
  const loading = ref(false)
  const error = ref(null)

  // 当前筛选条件
  const currentFilters = ref({
    isQdii: 'true',
    indexNames: [],
    fundType: '',
    category: '',
    currency: ''
  })

  // 根据基金类型获取初始筛选选项
  const fetchFilterOptions = async (fundType = '') => {
    loading.value = true
    error.value = null

    try {
      const params = new URLSearchParams()
      if (fundType) {
        params.append('fund_type', fundType)
      }
      if (currentFilters.value.isQdii) {
        params.append('is_qdii', currentFilters.value.isQdii)
      }

      const response = await axios.get(`${API_BASE}/filter-options?${params}`)

      if (response.data.success) {
        indices.value = [...response.data.indices, { name: '其他' }]
        const types = response.data.fund_types || []
        fundTypes.value = types.map(t => ({
          value: t.code || t.value || t,
          label: t.name || t.label || t
        }))
        categories.value = response.data.categories || []
        currencies.value = response.data.currencies || []
      } else {
        error.value = response.data.message || '获取筛选选项失败'
      }
    } catch (err) {
      error.value = err.message || '网络错误'
      console.error('Failed to fetch filter options:', err)
    } finally {
      loading.value = false
    }
  }

  // 获取联动筛选选项（类似世界遗产的实现）
  const fetchLinkedFilterOptions = async () => {
    try {
      const params = new URLSearchParams()
      if (currentFilters.value.isQdii) {
        params.append('is_qdii', currentFilters.value.isQdii)
      }
      if (currentFilters.value.indexNames.length > 0) {
        params.append('index_names', currentFilters.value.indexNames.join(','))
      }
      if (currentFilters.value.fundType) {
        params.append('fund_type', currentFilters.value.fundType)
      }
      if (currentFilters.value.category) {
        params.append('category', currentFilters.value.category)
      }
      if (currentFilters.value.currency) {
        params.append('currency', currentFilters.value.currency)
      }
      
      const response = await axios.get(`${API_BASE}/linked-filter-options?${params}`)
      if (response.data.success) {
        indices.value = [...response.data.indices, { name: '其他' }]
        const types = response.data.fund_types || []
        fundTypes.value = types.map(t => ({
          value: t.code || t.value || t,
          label: t.name || t.label || t
        }))
        categories.value = response.data.categories || []
        currencies.value = response.data.currencies || []
      }
    } catch (err) {
      console.error('Failed to fetch linked filter options:', err)
    }
  }

  // 更新筛选条件并刷新联动选项
  const updateFilters = async (filters) => {
    currentFilters.value.isQdii = filters.isQdii || 'true'
    currentFilters.value.indexNames = filters.indexNames || []
    currentFilters.value.fundType = filters.fundType || ''
    currentFilters.value.category = filters.category || ''
    currentFilters.value.currency = filters.currency || ''

    // 调用联动 API 更新所有选项
    await fetchLinkedFilterOptions()
    
    // 检查当前选中的类别和货币是否仍然可用
    const availableCategories = categories.value.map(c => c.code)
    const availableCurrencies = currencies.value.map(c => c.code)
    
    if (currentFilters.value.category && !availableCategories.includes(currentFilters.value.category)) {
      currentFilters.value.category = ''
    }
    if (currentFilters.value.currency && !availableCurrencies.includes(currentFilters.value.currency)) {
      currentFilters.value.currency = ''
    }
  }

  return {
    indices,
    fundTypes,
    categories,
    currencies,
    loading,
    error,
    currentFilters,
    fetchFilterOptions,
    updateFilters,
    fetchLinkedFilterOptions
  }
}
