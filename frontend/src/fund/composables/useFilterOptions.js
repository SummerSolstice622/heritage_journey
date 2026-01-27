import { ref, computed } from 'vue'
import axios from 'axios'

const API_BASE = '/fund'

export function useFilterOptions() {
  const indices = ref([])
  const fundTypes = ref([])
  const allCategories = ref([])
  const allCurrencies = ref([])
  const availableCategories = ref([])
  const availableCurrencies = ref([])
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

  // 根据基金类型获取筛选选项
  const fetchFilterOptions = async (fundType = '') => {
    loading.value = true
    error.value = null

    try {
      const params = new URLSearchParams()
      if (fundType) {
        params.append('fund_type', fundType)
      }
      // 传递QDII筛选条件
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
        allCategories.value = response.data.categories
        allCurrencies.value = response.data.currencies
        availableCategories.value = response.data.categories.map(c => c.code)
        availableCurrencies.value = response.data.currencies.map(c => c.code)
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

  // 获取可用的份额类别
  const fetchAvailableCategories = async () => {
    try {
      const params = new URLSearchParams()
      if (currentFilters.value.indexNames.length > 0) {
        params.append('index_names', currentFilters.value.indexNames.join(','))
      }
      if (currentFilters.value.fundType) {
        params.append('fund_type', currentFilters.value.fundType)
      }
      if (currentFilters.value.currency) {
        params.append('currency', currentFilters.value.currency)
      }
      
      const response = await axios.get(`${API_BASE}/available-categories?${params}`)
      if (response.data.success) {
        availableCategories.value = response.data.categories
      }
    } catch (err) {
      console.error('Failed to fetch available categories:', err)
    }
  }

  // 获取可用的货币类型
  const fetchAvailableCurrencies = async () => {
    try {
      const params = new URLSearchParams()
      if (currentFilters.value.indexNames.length > 0) {
        params.append('index_names', currentFilters.value.indexNames.join(','))
      }
      if (currentFilters.value.fundType) {
        params.append('fund_type', currentFilters.value.fundType)
      }
      if (currentFilters.value.category) {
        params.append('category', currentFilters.value.category)
      }
      
      const response = await axios.get(`${API_BASE}/available-currencies?${params}`)
      if (response.data.success) {
        availableCurrencies.value = response.data.currencies
      }
    } catch (err) {
      console.error('Failed to fetch available currencies:', err)
    }
  }

  // 过滤后的份额类别
  const categories = computed(() => {
    return allCategories.value.filter(c => availableCategories.value.includes(c.code))
  })

  // 过滤后的货币
  const currencies = computed(() => {
    return allCurrencies.value.filter(c => availableCurrencies.value.includes(c.code))
  })

  // 更新筛选条件并刷新联动选项
  const updateFilters = async (filters) => {
    const oldFilters = { ...currentFilters.value }
    currentFilters.value.isQdii = filters.isQdii || 'true'
    currentFilters.value.indexNames = filters.indexNames || []
    currentFilters.value.fundType = filters.fundType || ''
    currentFilters.value.category = filters.category || ''
    currentFilters.value.currency = filters.currency || ''

    const qdiiChanged = oldFilters.isQdii !== currentFilters.value.isQdii
    const indexChanged = JSON.stringify(oldFilters.indexNames) !== JSON.stringify(currentFilters.value.indexNames)
    const typeChanged = oldFilters.fundType !== currentFilters.value.fundType
    const categoryChanged = oldFilters.category !== currentFilters.value.category
    const currencyChanged = oldFilters.currency !== currentFilters.value.currency

    // QDII变化时重新获取筛选选项（指数列表会变）
    if (qdiiChanged) {
      await fetchFilterOptions()
    }

    if (indexChanged || typeChanged || currencyChanged) {
      await fetchAvailableCategories()
    }
    
    if (indexChanged || typeChanged || categoryChanged) {
      await fetchAvailableCurrencies()
    }
  }

  return {
    indices,
    fundTypes,
    categories,
    currencies,
    allCategories,
    allCurrencies,
    availableCategories,
    availableCurrencies,
    loading,
    error,
    currentFilters,
    fetchFilterOptions,
    updateFilters,
    fetchAvailableCategories,
    fetchAvailableCurrencies
  }
}
