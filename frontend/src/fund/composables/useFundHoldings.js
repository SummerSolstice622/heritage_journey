/**
 * 基金持仓 composable
 * 封装基金持仓相关的 API 调用
 */
import { ref } from 'vue'
import { api } from '@/api'

export function useFundHoldings() {
  const holdings = ref([])
  const summary = ref(null)
  const loading = ref(false)
  const chartData = ref([])
  const chartLoading = ref(false)

  /**
   * 获取所有持仓基金
   */
  const fetchHoldings = async () => {
    loading.value = true
    try {
      const response = await api.get('/fund/holdings')
      if (response.data.success) {
        holdings.value = response.data.data
        summary.value = response.data.summary
      }
    } catch (error) {
      console.error('获取持有基金失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  /**
   * 获取图表数据（快照历史）
   */
  const fetchChartData = async (startDate = '', endDate = '') => {
    chartLoading.value = true
    try {
      const params = {}
      if (startDate) params.start_date = startDate
      if (endDate) params.end_date = endDate

      const response = await api.get('/fund/holdings/snapshots', { params })
      if (response.data.success) {
        chartData.value = response.data.data || []
      }
    } catch (error) {
      console.error('获取图表数据失败:', error)
      chartData.value = []
    } finally {
      chartLoading.value = false
    }
  }

  /**
   * 获取基金信息
   */
  const fetchFundInfo = async (fundCode) => {
    if (!fundCode || fundCode.length !== 6) return null
    try {
      const response = await api.get(`/fund/nav/${fundCode}`)
      if (response.data.success) {
        return response.data
      }
      return null
    } catch (error) {
      console.error('获取基金信息失败:', error)
      return null
    }
  }

  /**
   * 添加持仓
   */
  const addHolding = async (formData) => {
    const response = await api.post('/fund/holdings', formData)
    return response.data
  }

  /**
   * 更新持仓
   */
  const updateHolding = async (fundCode, formData) => {
    const response = await api.put(`/fund/holdings/${fundCode}`, formData)
    return response.data
  }

  /**
   * 删除持仓
   */
  const deleteHolding = async (fundCode) => {
    const response = await api.delete(`/fund/holdings/${fundCode}`)
    return response.data
  }

  /**
   * 获取默认表单数据
   */
  const getDefaultForm = () => ({
    fund_code: '',
    fund_name: '',
    shares: 0,
    cost_price: 0,
    purchase_date: ''
  })

  return {
    // state
    holdings,
    summary,
    loading,
    chartData,
    chartLoading,

    // methods
    fetchHoldings,
    fetchChartData,
    fetchFundInfo,
    addHolding,
    updateHolding,
    deleteHolding,
    getDefaultForm
  }
}
