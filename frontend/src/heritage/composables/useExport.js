import { heritageAPI } from '../../api'

export function useExport() {
  const exportSites = async (filters) => {
    try {
      const params = {
        country: filters.country || undefined,
        category: filters.category || undefined,
        date_inscribed: filters.date_inscribed || undefined,
        search: filters.search || undefined,
        visited: filters.visited_only ? 'true' : undefined,
        visit_year: filters.visit_year || undefined,
        transboundary: filters.transboundary ? 'true' : undefined,
        danger: filters.danger ? 'true' : undefined
      }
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
