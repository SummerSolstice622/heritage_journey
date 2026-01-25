import { ref } from 'vue'
import { heritageAPI } from '../../api'

export function useStats() {
  const stats = ref(null)

  const fetchStats = async () => {
    try {
      const response = await heritageAPI.getStats()
      stats.value = response.data.data
    } catch (error) {
      console.error('获取统计信息失败:', error)
    }
  }

  return {
    stats,
    fetchStats
  }
}
