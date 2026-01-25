import { ref, reactive, watch } from 'vue'
import axios from 'axios'

const API_BASE = '/fund'

// 指数到基金类型的映射 - 某些指数只有特定类型的基金
const INDEX_TO_FUND_TYPES = {
  'MSUSA50': ['场内'],  // 美国50只有场内ETF
}

// 默认的基金类型选项
const DEFAULT_FUND_TYPES = ['场内', '场外', 'LOF']

export function useFunds() {
  const funds = ref([])
  const loading = ref(false)
  const error = ref(null)

  const pagination = ref({
    page: 1,
    limit: 20,
    total: 0,
    pages: 0
  })

  const stats = ref(null)

  // 筛选条件
  const filters = reactive({
    indexCodes: ['NASDAQ100'],      // 指数代码列表 (多选) - 默认选中纳斯达克100
    fundTypes: ['场外'],       // 基金类型列表 (多选) - 默认场外
    categories: ['A'],      // 份额类别列表 (多选) - 默认A类
    currencies: ['人民币'],  // 份额货币列表 (多选) - 默认人民币
    search: '',
    sortBy: 'name',
    sortOrder: 'asc',
  })

  const currentPage = ref(1)

  const fetchFunds = async () => {
    loading.value = true
    error.value = null

    try {
      const params = new URLSearchParams({
        page: currentPage.value,
        limit: pagination.value.limit,
        sort_by: filters.sortBy,
        sort_order: filters.sortOrder
      })

      // 多选用逗号分隔
      if (filters.indexCodes.length > 0) {
        params.append('index_codes', filters.indexCodes.join(','))
      }
      if (filters.fundTypes.length > 0) {
        params.append('fund_types', filters.fundTypes.join(','))
      }
      if (filters.categories.length > 0) {
        params.append('categories', filters.categories.join(','))
      }
      if (filters.currencies.length > 0) {
        params.append('currencies', filters.currencies.join(','))
      }
      if (filters.search) {
        params.append('search', filters.search)
      }

      const response = await axios.get(`${API_BASE}/funds?${params}`)

      if (response.data.success) {
        funds.value = response.data.data
        pagination.value = response.data.pagination
        stats.value = response.data.stats
      } else {
        error.value = response.data.message || '获取基金列表失败'
      }
    } catch (err) {
      error.value = err.message || '网络错误'
      console.error('Failed to fetch funds:', err)
    } finally {
      loading.value = false
    }
  }

  const resetAndFetch = () => {
    filters.indexCodes = ['NASDAQ100']  // 默认选中纳斯达克100
    filters.fundTypes = ['场外']  // 默认场外
    filters.categories = ['A']  // 默认A类
    filters.currencies = ['人民币']  // 默认人民币
    filters.search = ''
    filters.sortBy = 'name'
    filters.sortOrder = 'asc'
    currentPage.value = 1
    fetchFunds()
  }

  // 监听分页变化
  watch(currentPage, (newPage, oldPage) => {
    // 如果页码超出范围，先调整到有效范围再请求
    if (pagination.value.pages > 0 && newPage > pagination.value.pages) {
      currentPage.value = pagination.value.pages
      return
    }
    // 如果页码有效且有变化，才请求
    if (newPage !== oldPage) {
      fetchFunds()
    }
  })

  return {
    funds,
    loading,
    error,
    pagination,
    stats,
    filters,
    currentPage,
    fetchFunds,
    resetAndFetch
  }
}
