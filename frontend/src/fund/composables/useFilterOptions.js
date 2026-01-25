import { ref } from 'vue'
import axios from 'axios'

const API_BASE = '/fund'

export function useFilterOptions() {
  const indices = ref([])
  const fundTypes = ref([])
  const categories = ref([])
  const currencies = ref([])
  const loading = ref(false)
  const error = ref(null)

  const fetchFilterOptions = async () => {
    loading.value = true
    error.value = null

    try {
      const response = await axios.get(`${API_BASE}/filter-options`)

      if (response.data.success) {
        indices.value = response.data.indices
        fundTypes.value = response.data.fund_types
        categories.value = response.data.categories
        currencies.value = response.data.currencies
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

  return {
    indices,
    fundTypes,
    categories,
    currencies,
    loading,
    error,
    fetchFilterOptions
  }
}
