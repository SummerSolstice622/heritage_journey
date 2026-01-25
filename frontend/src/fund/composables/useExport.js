import axios from 'axios'

const API_BASE = '/fund'

export function useExport() {
  const exportFunds = async (filters) => {
    try {
      const params = new URLSearchParams()

      // 指数支持多选
      if (filters.indexNames && filters.indexNames.length > 0) {
        params.append('index_names', filters.indexNames.join(','))
      }
      if (filters.fundType) params.append('fund_type', filters.fundType)
      if (filters.category) params.append('category', filters.category)
      if (filters.currency) params.append('currency', filters.currency)
      if (filters.isFeeder !== undefined && filters.isFeeder !== '') {
        params.append('is_feeder', filters.isFeeder)
      }
      if (filters.search) params.append('search', filters.search)
      if (filters.sortBy) params.append('sort_by', filters.sortBy)
      if (filters.sortOrder) params.append('sort_order', filters.sortOrder)

      const response = await axios.get(`${API_BASE}/export?${params}`, {
        responseType: 'blob'
      })

      // 创建下载链接
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', 'fund_list.xlsx')
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      console.error('Failed to export funds:', err)
      alert('导出失败: ' + (err.message || '未知错误'))
    }
  }

  return {
    exportFunds
  }
}
