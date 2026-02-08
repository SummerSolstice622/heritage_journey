import axios from 'axios'

// 开发环境使用代理（相对路径），生产环境使用环境变量配置的 API 地址
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
  timeout: 60000  // 60秒超时，用于导入大文件
})

export const heritageAPI = {
  // 获取遗产列表
  getSites(params = {}) {
    return api.get('/heritage/sites', { params })
  },

  // 获取所有遗产（无分页，用于地图显示）
  getAllSites(params = {}) {
    return api.get('/heritage/sites/all', { params })
  },

  // 获取所有国家（支持按已访问筛选）
  getCountries(params = {}) {
    return api.get('/heritage/countries', { params })
  },

  // 获取所有类别（支持按国家筛选）
  getCategories(params = {}) {
    return api.get('/heritage/categories', { params })
  },

  // 获取所有年份（支持按国家筛选）
  getYears(params = {}) {
    return api.get('/heritage/years', { params })
  },

  // 获取所有到访年份（支持按国家、类别、列入年份筛选）
  getVisitYears(params = {}) {
    return api.get('/heritage/visit-years', { params })
  },

  // 添加/更新访问记录
  addVisit(uniqueNumber, visitDate = null) {
    return api.post(`/heritage/sites/${uniqueNumber}/visit`, { visit_date: visitDate })
  },

  // 取消访问记录
  removeVisit(uniqueNumber) {
    return api.delete(`/heritage/sites/${uniqueNumber}/visit`)
  },

  // 获取统计信息
  getStats() {
    return api.get('/heritage/stats')
  },

  // 获取按国家统计的遗产数据
  getCountryStats() {
    return api.get('/heritage/country-stats')
  },

  // 获取按年份统计的到访数据
  getVisitStatsByYear() {
    return api.get('/heritage/visit-stats-by-year')
  },

  // 获取按洲统计的遗产数据
  getContinentStats(visitedOnly = false) {
    return api.get('/heritage/continent-stats', { params: { visited_only: visitedOnly } })
  },

  // 导出国家统计到 xlsx
  exportCountryStats() {
    return api.get('/heritage/country-stats/export', {
      responseType: 'blob'
    })
  },

  // 导出洲际统计到 xlsx
  exportContinentStats() {
    return api.get('/heritage/continent-stats/export', {
      responseType: 'blob'
    })
  },

  // 导出遗产列表到 xlsx
  exportSites(params = {}) {
    return api.get('/heritage/export', {
      params,
      responseType: 'blob'
    })
  },

  // 健康检查
  health() {
    return api.get('/api/health')
  },

  // 清除缓存
  clearCache() {
    return api.post('/heritage/admin/cache/clear')
  },

  // 刷新数据
  refreshData() {
    return api.post('/heritage/admin/data/refresh')
  }
}

// 导入管理 API
export const importAPI = {
  // 分析上传的文件
  analyze(file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/heritage/admin/import/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  // 确认执行导入
  confirm(file, changes) {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('changes', JSON.stringify(changes))
    return api.post('/heritage/admin/import/confirm', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

// 基金收益率 API
export const fundAPI = {
  // 获取指定时间段收益率
  getPeriodReturn(fundCode, startDate, endDate) {
    return api.get(`/fund/period-return/${fundCode}`, {
      params: { start_date: startDate, end_date: endDate }
    })
  },

  // 批量获取时间段收益率
  getBatchPeriodReturn(fundCodes, startDate, endDate) {
    return api.get('/fund/period-return-batch', {
      params: {
        fund_codes: fundCodes.join(','),
        start_date: startDate,
        end_date: endDate
      }
    })
  },

  // 获取年度收益率
  getYearReturn(fundCode, year) {
    return api.get(`/fund/year-return/${fundCode}`, {
      params: { year }
    })
  },

  // 获取月度收益率
  getMonthReturn(fundCode, year, month) {
    return api.get(`/fund/month-return/${fundCode}`, {
      params: { year, month }
    })
  },

  // ==================== 指数统计相关 ====================

  // 获取支持的指数列表
  getIndexList() {
    return api.get('/fund/index/list')
  },

  // 获取指数历史数据
  getIndexData(symbol, startDate = null, endDate = null) {
    return api.get('/fund/index/data', {
      params: { symbol, start_date: startDate, end_date: endDate }
    })
  },

  // 获取指数统计信息
  getIndexStats(symbol, startDate = null, endDate = null) {
    return api.get('/fund/index/stats', {
      params: { symbol, start_date: startDate, end_date: endDate }
    })
  }
}

// 观影记录 API
export const movieAPI = {
  // 获取观影记录列表
  getRecords(params = {}) {
    return api.get('/movie/records', { params })
  },

  // 获取所有观影年份（支持联动筛选）
  getYears(params = {}) {
    return api.get('/movie/years', { params })
  },

  // 获取所有观影月份（支持联动筛选）
  getMonths(params = {}) {
    return api.get('/movie/months', { params })
  },

  // 获取所有出品年代（支持联动筛选）
  getDecades(params = {}) {
    return api.get('/movie/decades', { params })
  },

  // 获取所有电影主题/类型（支持联动筛选）
  getGenres(params = {}) {
    return api.get('/movie/genres', { params })
  },

  // 获取观影统计
  getStats() {
    return api.get('/movie/stats')
  },

  // 获取电影详情
  getMovieDetail(tmdbId) {
    return api.get(`/movie/records/${tmdbId}`)
  },

  // 更新观影日期
  updateWatchedDate(tmdbId, oldDate, newDate) {
    return api.put(`/movie/records/${tmdbId}/date`, { watched_date: newDate }, {
      params: { old_date: oldDate }
    })
  },

  // 删除观影记录
  deleteRecord(tmdbId, watchedDate) {
    return api.delete(`/movie/records/${tmdbId}`, {
      params: { watched_date: watchedDate }
    })
  },

  // 添加观影记录
  addRecord(tmdbId, watchedDate, rating = null, review = '') {
    return api.post('/movie/records', {
      tmdb_id: tmdbId,
      watched_date: watchedDate,
      rating,
      review
    })
  },

  // 搜索TMDB电影
  searchMovies(query, page = 1) {
    return api.get('/movie/search', { params: { query, page } })
  },

  // 按ID获取电影详情
  getMovieById(tmdbId) {
    return api.get('/movie/movie-detail', { params: { id: tmdbId } })
  },

  // 从TMDB添加电影
  addMovieFromTmdb(tmdbId) {
    return api.post(`/movie/movies/${tmdbId}/add`)
  },

  // 导出观影记录
  exportRecords(params = {}) {
    return api.get('/movie/export', {
      params,
      responseType: 'blob'
    })
  },

  // 获取观影统计数据
  getStatistics(params = {}) {
    return api.get('/movie/statistics', { params })
  },

  // 获取历年观影统计（单独接口）
  getStatisticsYearly() {
    return api.get('/movie/statistics-yearly')
  },

  // 获取那些 watched_date 为 null 的观影记录
  getRecordsWithNullDates() {
    return api.get('/movie/records-with-null-dates')
  },

  // ======== 电影管理 API ========
  // 从TMDB刷新电影信息
  refreshMoviesFromTMDB(data) {
    return api.post('/movie/refresh-from-tmdb', data)
  },

  // 确认并执行电影数据更新
  confirmTMDBUpdate(data) {
    return api.post('/movie/confirm-tmdb-update', data)
  },

  // ======== 影院管理 API ========
  // 获取影院列表
  getCinemas(params = {}) {
    // 如果没有指定 limit，则默认使用 10000 以获取所有影院
    const finalParams = { limit: 10000, ...params }
    return api.get('/movie/cinemas', { params: finalParams })
  },

  // 创建影院
  createCinema(data) {
    return api.post('/movie/cinemas', data)
  },

  // 获取影院详情
  getCinema(cinemaId) {
    return api.get(`/movie/cinemas/${cinemaId}`)
  },

  // 更新影院信息
  updateCinema(cinemaId, data) {
    return api.put(`/movie/cinemas/${cinemaId}`, data)
  },

  // 删除影院
  deleteCinema(cinemaId) {
    return api.delete(`/movie/cinemas/${cinemaId}`)
  },

  // ======== 影院观影记录 API ========
  // 创建影院观影记录
  createCinemaRecord(data) {
    return api.post('/movie/cinema-records', data)
  },

  // 获取影院观影记录
  getCinemaRecords(params = {}) {
    return api.get('/movie/cinema-records', { params })
  },

  // 更新影院观影记录
  updateCinemaRecord(recordId, data) {
    return api.put(`/movie/cinema-records/${recordId}`, data)
  },

  // 删除影院观影记录
  deleteCinemaRecord(recordId) {
    return api.delete(`/movie/cinema-records/${recordId}`)
  }
}
