import axios from 'axios'

const API_BASE = '/fund'

export function useExport() {
  const exportFunds = async (filters) => {
    try {
      const params = new URLSearchParams()

      if (filters.indexCode) params.append('index_code', filters.indexCode)
      if (filters.fundType) params.append('fund_type', filters.fundType)
      if (filters.category) params.append('category', filters.category)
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
