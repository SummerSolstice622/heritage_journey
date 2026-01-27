import { ref, reactive, watch } from 'vue'
import axios from 'axios'

const API_BASE = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:5001') + '/fund'

export function useFunds() {
  const funds = ref([])
  const loading = ref(false)
  const error = ref(null)
  const currentPageType = ref('exchange')  // 保存当前页面类型

  const pagination = ref({
    page: 1,
    limit: 20,
    total: 0,
    pages: 0
  })

  const stats = ref(null)

  // 筛选条件 - 指数多选，其他单选
  const filters = reactive({
    isQdii: 'true',  // QDII筛选 (多选) - 默认QDII
    indexNames: ['纳斯达克100'],  // 指数名称列表 (多选) - 默认选中纳斯达克100
    fundType: '',              // 基金类型 (单选) - 由 App.vue 根据页面类型设置
    category: '',              // 份额类别 (单选) - 由 App.vue 根据页面类型设置
    currency: '',              // 份额货币 (单选) - 由 App.vue 根据页面类型设置
    isFeeder: '',              // 是否联接基金 (''=全部, 'true'=仅联接, 'false'=排除联接)
    search: '',
    sortBy: 'name',
    sortOrder: 'asc',
  })

  const currentPage = ref(1)

  // pageType: 'exchange' = 场内, 'otc' = 场外（含LOF）
  const fetchFunds = async (pageType = null) => {
    // 使用传入的 pageType 或保存的 currentPageType
    const type = pageType || currentPageType.value
    if (pageType) {
      currentPageType.value = pageType
    }
    
    loading.value = true
    error.value = null

    try {
      const params = new URLSearchParams({
        page: currentPage.value,
        limit: pagination.value.limit,
        sort_by: filters.sortBy,
        sort_order: filters.sortOrder
      })

      // QDII筛选
      if (filters.isQdii) {
        params.append('is_qdii', filters.isQdii)
      }

      // 指数名称多选用逗号分隔
      if (filters.indexNames.length > 0) {
        params.append('index_names', filters.indexNames.join(','))
      }

      // 根据页面类型处理基金类型筛选
      if (type === 'exchange') {
        // 场内基金：只有场内
        params.append('fund_type', '场内')
      } else {
        // 场外基金（含LOF）：传 LOF,场外 或用户选择
        if (filters.fundType) {
          params.append('fund_type', filters.fundType)
        } else {
          params.append('fund_type', 'LOF,场外')  // 默认包含 LOF 和场外
        }
        // 场外才传类别和货币
        if (filters.category) {
          params.append('category', filters.category)
        }
        if (filters.currency) {
          params.append('currency', filters.currency)
        }
        // 联接基金筛选
        if (filters.isFeeder) {
          params.append('is_feeder', filters.isFeeder)
        }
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

  const resetAndFetch = (pageType = 'exchange') => {
    currentPageType.value = pageType
    filters.isQdii = 'true'  // 默认QDII
    filters.indexNames = ['纳斯达克100']  // 默认选中纳斯达克100

    if (pageType === 'exchange') {
      // 场内基金
      filters.fundType = '场内'
      filters.category = ''
      filters.currency = ''
      filters.isFeeder = ''
    } else {
      // 场外基金（含LOF）
      filters.fundType = ''  // 允许选择 LOF 或场外
      filters.category = 'A'
      filters.currency = '人民币'
      filters.isFeeder = ''
    }

    filters.search = ''
    filters.sortBy = 'name'
    filters.sortOrder = 'asc'
    currentPage.value = 1
    fetchFunds(pageType)
  }

  // 监听分页变化
  watch(currentPage, (newPage, oldPage) => {
    // 如果页码超出范围，先调整到有效范围再请求
    if (pagination.value.pages > 0 && newPage > pagination.value.pages) {
      currentPage.value = pagination.value.pages
      return
    }
    // 如果页码有效且有变化，才请求（使用保存的 pageType）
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
    currentPageType,
    fetchFunds,
    resetAndFetch
  }
}
