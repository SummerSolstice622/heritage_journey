import axios from 'axios'
import * as XLSX from 'xlsx'

const API_BASE = '/fund'

export function useExport() {
  const exportFunds = async (filters, funds = null) => {
    try {
      let fundsData = funds
      
      // 如果没有传入基金数据，从后端获取
      if (!fundsData) {
        const params = new URLSearchParams()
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
        params.append('page', '1')
        params.append('limit', '10000')
        
        const response = await axios.get(`${API_BASE}/funds?${params}`)
        fundsData = response.data.data
      }

      // 构建表头
      const headers = ['基金代码', '基金名称', '基金类型', '跟踪指数', '类别', '份额货币', '成立时间', '费率', '最新净值', '更新日期', '近1年', '近6月', '近3月', '近1月']
      
      // 如果有自定义时间段收益，添加该列
      if (filters.periodReturnLabel) {
        headers.push(filters.periodReturnLabel)
      }

      // 构建数据行
      const rows = fundsData.map(fund => {
        const returns = fund.returns || {}
        const row = [
          fund.code,
          fund.name,
          fund.fund_type,
          fund.index_name || '',
          fund.category || '',
          fund.currency || '',
          fund.establish_date || '',
          fund.fund_rate ? (fund.fund_rate * 100).toFixed(2) + '%' : '-',
          fund.last_nav ? fund.last_nav.toFixed(4) : '-',
          fund.last_nav_date || '',
          formatReturn(returns['1y']),
          formatReturn(returns['6m']),
          formatReturn(returns['3m']),
          formatReturn(returns['1m']),
        ]
        
        // 添加自定义时间段收益
        if (filters.periodReturnLabel && filters.periodReturnData) {
          const periodReturn = filters.periodReturnData[fund.code]
          row.push(periodReturn !== undefined ? formatReturn(periodReturn) : '-')
        }
        
        return row
      })

      // 创建工作簿
      const wb = XLSX.utils.book_new()
      const ws = XLSX.utils.aoa_to_sheet([headers, ...rows])
      
      // 设置列宽
      ws['!cols'] = [
        { wch: 12 }, // 基金代码
        { wch: 35 }, // 基金名称
        { wch: 10 }, // 基金类型
        { wch: 18 }, // 跟踪指数
        { wch: 8 },  // 类别
        { wch: 10 }, // 份额货币
        { wch: 12 }, // 成立时间
        { wch: 10 }, // 费率
        { wch: 12 }, // 最新净值
        { wch: 12 }, // 更新日期
        { wch: 10 }, // 近1年
        { wch: 10 }, // 近6月
        { wch: 10 }, // 近3月
        { wch: 10 }, // 近1月
      ]
      if (filters.periodReturnLabel) {
        ws['!cols'].push({ wch: 15 })
      }
      
      XLSX.utils.book_append_sheet(wb, ws, '基金列表')
      
      // 生成文件名
      const parts = []
      if (filters.indexNames && filters.indexNames.length > 0) {
        parts.push(filters.indexNames.join('_'))
      }
      if (filters.fundType) parts.push(filters.fundType)
      if (filters.category) parts.push(filters.category + '类')
      if (filters.currency) parts.push(filters.currency)
      const filename = parts.length > 0 ? `基金列表_${parts.join('_')}.xlsx` : 'fund_list.xlsx'
      
      // 导出文件
      XLSX.writeFile(wb, filename)
    } catch (err) {
      console.error('Failed to export funds:', err)
      alert('导出失败: ' + (err.message || '未知错误'))
    }
  }

  return {
    exportFunds
  }
}

function formatReturn(value) {
  if (value === null || value === undefined) return '-'
  return (value >= 0 ? '+' : '') + value.toFixed(2) + '%'
}
