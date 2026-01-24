import axios from 'axios'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000
})

export const heritageAPI = {
  // 获取遗产列表
  getSites(params = {}) {
    return api.get('/sites', { params })
  },

  // 获取所有遗产（无分页，用于地图显示）
  getAllSites(params = {}) {
    return api.get('/sites/all', { params })
  },

  // 获取所有国家（支持按已访问筛选）
  getCountries(params = {}) {
    return api.get('/countries', { params })
  },

  // 获取所有类别（支持按国家筛选）
  getCategories(params = {}) {
    return api.get('/categories', { params })
  },

  // 获取所有年份（支持按国家筛选）
  getYears(params = {}) {
    return api.get('/years', { params })
  },

  // 获取所有到访年份（支持按国家、类别、列入年份筛选）
  getVisitYears(params = {}) {
    return api.get('/visit-years', { params })
  },

  // 添加/更新访问记录
  addVisit(uniqueNumber, visitDate = null) {
    return api.post(`/sites/${uniqueNumber}/visit`, { visit_date: visitDate })
  },

  // 取消访问记录
  removeVisit(uniqueNumber) {
    return api.delete(`/sites/${uniqueNumber}/visit`)
  },

  // 获取已到访列表
  getVisitedSites(params = {}) {
    return api.get('/visited', { params })
  },

  // 获取统计信息
  getStats() {
    return api.get('/stats')
  },

  // 健康检查
  health() {
    return api.get('/health')
  }
}

// 导入管理 API
export const importAPI = {
  // 分析上传的文件
  analyze(file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/admin/import/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  // 确认执行导入
  confirm(file, changes) {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('changes', JSON.stringify(changes))
    return api.post('/admin/import/confirm', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}
