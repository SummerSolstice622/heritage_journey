import { heritageAPI } from '../../api'

export function useExport() {
  const exportSites = async (filters) => {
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
      
      const response = await heritageAPI.exportSites(params)
      const blob = response.data
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = 'world_heritage_sites.xlsx'
      link.click()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('导出失败:', error)
      throw error
    }
  }

  return {
    exportSites
  }
}
