<template>
  <div class="app-wrapper">
    <!-- 顶部导航 -->
    <header class="app-header">
      <div class="container">
        <div class="header-content">
          <h1>世界遗产浏览器</h1>
          <div class="header-stats">
            <span v-if="stats">
              {{ stats.total_heritage_sites }} 处遗产 |
              {{ stats.visited_heritage_sites }} 处已到访 |
              {{ stats.total_countries }} 个国家
            </span>
          </div>
          <el-button @click="showImportDialog = true" size="small">
            <el-icon><Upload /></el-icon> 导入新数据
          </el-button>
        </div>
      </div>
    </header>

    <!-- 主要内容 -->
    <main class="app-main">
      <div class="container">
        <!-- 过滤和搜索 -->
        <div class="filter-bar card">
          <!-- 第一行：下拉框 + 搜索 -->
          <div class="filter-row">
            <el-select v-model="filters.country" @change="onCountryChange" placeholder="国家" clearable filterable style="width: 140px">
              <el-option
                v-for="country in countries"
                :key="country.country_zh"
                :label="country.country_zh"
                :value="country.country_zh"
              />
            </el-select>
            <el-select v-model="filters.category" @change="onCategoryChange" placeholder="类别" clearable style="width: 140px">
              <el-option label="所有类别" value="" />
              <el-option
                v-for="cat in categories"
                :key="cat"
                :label="cat === 'C' ? '文化遗产 (C)' : cat === 'N' ? '自然遗产 (N)' : '混合遗产 (C/N)'"
                :value="cat"
              />
            </el-select>
            <el-select v-model="filters.date_inscribed" @change="onDateInscribedChange" placeholder="列入年份" clearable style="width: 120px">
              <el-option v-for="year in years" :key="year" :label="String(year)" :value="year" />
            </el-select>
            <el-select v-model="filters.visit_year" @change="onVisitYearChange" placeholder="到访年份" clearable style="width: 120px">
              <el-option v-for="year in visitYears" :key="year" :label="String(year)" :value="year" />
            </el-select>
            <el-input
              v-model="filters.search"
              @keyup.enter="currentPage = 1"
              placeholder="搜索名称..."
              prefix-icon="Search"
              clearable
              style="width: 180px"
            />
          </div>

          <!-- 第二行：复选框组 + 导出 + 清除按钮 -->
          <div class="filter-row">
            <div class="filter-options">
              <el-checkbox v-model="filters.visited_only" @change="onVisitedChange">只显示已到访</el-checkbox>
              <el-checkbox v-model="filters.transboundary" @change="onTransboundaryChange">跨国遗产</el-checkbox>
              <el-checkbox v-model="filters.danger" @change="onDangerChange">濒危遗产</el-checkbox>
            </div>
            <el-button type="success" @click="exportSites" size="small">
              <el-icon><Download /></el-icon> 导出列表
            </el-button>
            <el-button type="primary" @click="resetFilters" size="small">清除</el-button>
          </div>
        </div>

        <!-- 过滤结果数量 + 视图切换 -->
        <div class="result-bar">
          <div class="filter-result">
            <span v-if="pagination">共找到 {{ pagination.total }} 处遗产</span>
            <span v-if="byCategory && Object.keys(byCategory).length" class="category-stats">
              (文化遗产: {{ byCategory['C'] || 0 }},
              自然遗产: {{ byCategory['N'] || 0 }},
              混合遗产: {{ byCategory['C/N'] || 0 }})
            </span>
          </div>
          <div class="view-tabs">
            <el-radio-group v-model="viewMode" size="small">
              <el-radio-button value="list" @click="switchToList">
                <el-icon><List /></el-icon> 列表
              </el-radio-button>
              <el-radio-button value="map" @click="switchToMap">
                <el-icon><Location /></el-icon> 地图
              </el-radio-button>
            </el-radio-group>
          </div>
        </div>

        <!-- 遗产列表 / 地图 -->
        <div v-if="viewMode === 'list'">
        <div v-if="loading" class="loading">
          <div class="spinner"></div>
          <p>加载中...</p>
        </div>

        <div v-else-if="sites.length === 0" class="empty-state">
          <h3>未找到遗产</h3>
          <p>请尝试调整过滤条件</p>
        </div>

        <div v-else class="grid grid-3">
          <SiteCard
            v-for="site in sites"
            :key="site.unique_number"
            :site="site"
            @toggle-visit="toggleVisit"
          />
        </div>
        </div>
        <div v-else class="map-container">
          <div ref="mapContainer" class="map"></div>
        </div>

        <!-- 分页 -->
        <div v-if="pagination && pagination.pages > 1" class="pagination">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="12"
            :total="pagination.total"
            layout="prev, pager, next, jumper"
          />
          <span class="page-info">共 {{ pagination.total }} 处</span>
        </div>
      </div>
    </main>

    <!-- 日期选择弹窗 -->
    <el-dialog v-model="showDatePicker" title="选择访问日期" width="360px" center>
      <p class="dialog-site-name">{{ selectedSite?.name_zh || selectedSite?.name_en }}</p>
      <el-date-picker
        v-model="selectedDate"
        type="date"
        placeholder="选择日期"
        format="YYYY/MM/DD"
        value-format="YYYY-MM-DD"
        style="width: 100%"
      />
      <template #footer>
        <el-button @click="closeDatePicker">取消</el-button>
        <el-button type="primary" @click="confirmVisit">确认</el-button>
      </template>
    </el-dialog>

    <!-- 取消到访确认弹窗 -->
    <el-dialog v-model="showUnvisitConfirm" title="取消到访标记" width="400px" center>
      <div class="unvisit-content">
        <p>确定要取消 "{{ selectedSite?.name_zh || selectedSite?.name_en }}" 的到访标记吗？</p>
        <p class="visit-info" v-if="selectedSite?.visit_date">
          当前访问日期: {{ selectedSite.visit_date }}
        </p>
      </div>
      <template #footer>
        <el-button @click="closeUnvisitConfirm">否，取消</el-button>
        <el-button type="danger" @click="confirmUnvisit">是，确认取消</el-button>
      </template>
    </el-dialog>

    <!-- 导入数据弹窗 -->
    <el-dialog v-model="showImportDialog" title="导入世界遗产数据" width="700px" destroy-on-close>
      <div v-loading="analyzing || importing" :element-loading-text="analyzing ? '正在分析文件...' : '正在导入...'" style="min-height: 300px;">
        <!-- 步骤1：上传文件 -->
        <div v-if="importStep === 1">
          <el-alert type="info" :closable="false" show-icon style="margin-bottom: 16px;">
            <template #title>
              Excel 下载：
              <el-link href="https://whc.unesco.org/en/list/xlsx/" target="_blank" type="primary">
                https://whc.unesco.org/en/list/xlsx/
              </el-link>
            </template>
          </el-alert>
          <el-upload
            drag
            accept=".xlsx"
            :auto-upload="false"
            :on-change="handleFileChange"
            :limit="1"
            :disabled="analyzing"
          >
            <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
            <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持 .xlsx 格式，建议上传最新的 UNESCO 世界遗产列表</div>
            </template>
          </el-upload>
        </div>

        <!-- 步骤2：显示差异摘要 -->
        <div v-else-if="importStep === 2">
          <el-alert type="info" :closable="false" show-icon style="margin-bottom: 16px;">
            分析完成，请确认以下变更：
          </el-alert>

          <!-- 统计摘要 -->
          <el-row :gutter="16" style="margin-bottom: 20px;">
            <el-col :span="8">
              <el-statistic title="将新增" :value="importSummary.to_add" />
            </el-col>
            <el-col :span="8">
              <el-statistic title="将更新" :value="importSummary.to_update" />
            </el-col>
            <el-col :span="8">
              <el-statistic title="将删除" :value="importSummary.to_delete" />
            </el-col>
          </el-row>

          <!-- 详细变更列表 -->
          <el-collapse v-model="activeCollapse">
            <el-collapse-item title="新增遗产（点击展开）" name="add" v-if="importAdditions.length">
              <el-table :data="importAdditions" max-height="200" size="small">
                <el-table-column prop="unique_number" label="编号" width="80" />
                <el-table-column prop="name_zh" label="中文名" />
                <el-table-column prop="name_en" label="英文名" />
              </el-table>
            </el-collapse-item>

            <el-collapse-item title="将更新的遗产（点击展开）" name="update" v-if="importUpdates.length">
              <el-table :data="importUpdates" max-height="200" size="small">
                <el-table-column prop="unique_number" label="编号" width="80" />
                <el-table-column prop="name_zh" label="名称" />
                <el-table-column prop="changed_fields" label="变更字段">
                  <template #default="{ row }">
                    <el-tag v-for="field in row.changed_fields" :key="field" size="small" type="info">
                      {{ field }}
                    </el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </el-collapse-item>

            <el-collapse-item title="将删除的遗产（点击展开）" name="delete" v-if="importDeletions.length">
              <el-table :data="importDeletions" max-height="200" size="small">
                <el-table-column prop="unique_number" label="编号" width="80" />
                <el-table-column prop="name_zh" label="中文名" />
                <el-table-column prop="name_en" label="英文名" />
              </el-table>
            </el-collapse-item>
          </el-collapse>
        </div>

        <!-- 步骤3：导入结果 -->
        <div v-else-if="importStep === 3">
          <el-result :icon="importResult.success ? 'success' : 'error'" :title="importResult.success ? '导入成功' : '导入失败'" :sub-title="importResult.message">
            <template #extra>
              <el-button type="primary" @click="closeImportDialog">完成</el-button>
            </template>
          </el-result>
        </div>
      </div>

      <template #footer>
        <el-button @click="cancelImport" v-if="importStep === 2" :disabled="importing">取消</el-button>
        <el-button type="primary" @click="confirmImport" v-if="importStep === 2">
          确认导入 ({{ importSummary.to_add + importSummary.to_update + importSummary.to_delete }} 项变更)
        </el-button>
      </template>
    </el-dialog>

    <!-- 底部 -->
    <footer class="app-footer">
      <p>世界遗产浏览器 | 数据来自 UNESCO 世界遗产列表</p>
    </footer>
  </div>
</template>

<script>
import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { heritageAPI, importAPI } from './api'
import SiteCard from './components/SiteCard.vue'
import { Download, UploadFilled } from '@element-plus/icons-vue'

export default {
  name: 'App',
  components: { SiteCard },
  setup() {
    const sites = ref([])
    const mapSites = ref([])  // 用于地图显示的完整数据
    const countries = ref([])
    const categories = ref([])
    const years = ref([])
    const visitYears = ref([])
    const stats = ref(null)
    const loading = ref(false)
    const currentPage = ref(1)
    const pagination = ref(null)
    const byCategory = ref({})
    const viewMode = ref('list')  // 'list' or 'map'
    const mapContainer = ref(null)
    let map = null

    // 日期弹窗相关
    const showDatePicker = ref(false)
    const showUnvisitConfirm = ref(false)
    const selectedSite = ref(null)
    const selectedDate = ref('')

    // 导入相关
    const showImportDialog = ref(false)
    const importStep = ref(1)
    const importFile = ref(null)
    const importSummary = ref({ to_add: 0, to_update: 0, to_delete: 0 })
    const importAdditions = ref([])
    const importUpdates = ref([])
    const importDeletions = ref([])
    const importing = ref(false)
    const analyzing = ref(false)
    const importResult = ref({ success: false, message: '' })
    const activeCollapse = ref(['add', 'update', 'delete'])

    const filters = reactive({
      country: '',
      category: '',
      date_inscribed: '',
      visit_year: '',
      search: '',
      visited_only: false,
      transboundary: false,
      danger: false
    })

    // 获取遗产列表
    const fetchSites = async () => {
      loading.value = true
      try {
        const response = await heritageAPI.getSites({
          country: filters.country || undefined,
          category: filters.category || undefined,
          date_inscribed: filters.date_inscribed || undefined,
          search: filters.search || undefined,
          visited: filters.visited_only ? 'true' : undefined,
          visit_year: filters.visit_year || undefined,
          transboundary: filters.transboundary ? 'true' : undefined,
          danger: filters.danger ? 'true' : undefined,
          page: currentPage.value,
          limit: 12
        })
        sites.value = response.data.data
        pagination.value = response.data.pagination
        byCategory.value = response.data.by_category || {}
      } catch (error) {
        console.error('获取遗产列表失败:', error)
      } finally {
        loading.value = false
      }
    }

    // 获取国家列表（支持按所有条件筛选）
    const fetchCountries = async () => {
      try {
        const params = {}
        if (filters.category) params.category = filters.category
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        if (filters.search) params.search = filters.search
        if (filters.visited_only) params.visited = 'true'
        if (filters.visit_year) params.visit_year = filters.visit_year
        if (filters.transboundary) params.transboundary = 'true'
        if (filters.danger) params.danger = 'true'
        const response = await heritageAPI.getCountries(params)
        countries.value = response.data.data
      } catch (error) {
        console.error('获取国家列表失败:', error)
      }
    }

    // 获取类别列表（支持按所有条件筛选）
    const fetchCategories = async () => {
      try {
        const params = {}
        if (filters.country) params.country = filters.country
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        if (filters.search) params.search = filters.search
        if (filters.visited_only) params.visited = 'true'
        if (filters.visit_year) params.visit_year = filters.visit_year
        if (filters.transboundary) params.transboundary = 'true'
        if (filters.danger) params.danger = 'true'
        const response = await heritageAPI.getCategories(params)
        categories.value = response.data.data
      } catch (error) {
        console.error('获取类别列表失败:', error)
      }
    }

    // 获取年份列表（支持按所有条件筛选）
    const fetchYears = async () => {
      try {
        const params = {}
        if (filters.country) params.country = filters.country
        if (filters.category) params.category = filters.category
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        if (filters.search) params.search = filters.search
        if (filters.visited_only) params.visited = 'true'
        if (filters.visit_year) params.visit_year = filters.visit_year
        if (filters.transboundary) params.transboundary = 'true'
        if (filters.danger) params.danger = 'true'
        const response = await heritageAPI.getYears(params)
        years.value = response.data.data
      } catch (error) {
        console.error('获取年份列表失败:', error)
      }
    }

    // 获取到访年份列表（支持按所有条件筛选）
    const fetchVisitYears = async () => {
      try {
        const params = {}
        if (filters.country) params.country = filters.country
        if (filters.category) params.category = filters.category
        if (filters.date_inscribed) params.date_inscribed = filters.date_inscribed
        if (filters.search) params.search = filters.search
        if (filters.transboundary) params.transboundary = 'true'
        if (filters.danger) params.danger = 'true'
        const response = await heritageAPI.getVisitYears(params)
        visitYears.value = response.data.data
      } catch (error) {
        console.error('获取到访年份列表失败:', error)
      }
    }

    // 获取统计信息
    const fetchStats = async () => {
      try {
        const response = await heritageAPI.getStats()
        stats.value = response.data.data
      } catch (error) {
        console.error('获取统计信息失败:', error)
      }
    }

    // 获取所有遗产用于地图显示
    const fetchAllSitesForMap = async () => {
      try {
        const response = await heritageAPI.getAllSites({
          country: filters.country || undefined,
          category: filters.category || undefined,
          date_inscribed: filters.date_inscribed || undefined,
          search: filters.search || undefined,
          visited: filters.visited_only ? 'true' : undefined,
          visit_year: filters.visit_year || undefined,
          transboundary: filters.transboundary ? 'true' : undefined,
          danger: filters.danger ? 'true' : undefined
        })
        mapSites.value = response.data.data
      } catch (error) {
        console.error('获取地图数据失败:', error)
        mapSites.value = []
      }
    }

    // 国家变化时更新其他下拉框选项（不清空任何已选条件）
    const onCountryChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 类别变化时更新其他下拉框选项（不清空任何已选条件）
    const onCategoryChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 列入年份变化时更新其他下拉框选项（不清空任何已选条件）
    const onDateInscribedChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      console.log('[date_inscribed change] visit_year:', filters.visit_year, 'date_inscribed:', filters.date_inscribed)
      fetchCountries()
      fetchCategories()
      fetchVisitYears()
      fetchSites()
    }

    // 到访复选框变化时更新下拉框选项（不清空任何已选条件）
    const onVisitedChange = () => {
      currentPage.value = 1
      // 不清空任何 filters
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 跨国遗产复选框变化时更新其他下拉框选项（不清空任何已选条件）
    const onTransboundaryChange = () => {
      currentPage.value = 1
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 濒危遗产复选框变化时更新其他下拉框选项（不清空任何已选条件）
    const onDangerChange = () => {
      currentPage.value = 1
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 到访年份变化时更新其他下拉框选项（不清空任何已选条件）
    const onVisitYearChange = () => {
      currentPage.value = 1
      // 选择到访年份后自动勾选"只显示已到访"
      if (filters.visit_year) {
        filters.visited_only = true
      }
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchSites()
    }

    // 打开日期选择器
    const openDatePicker = (uniqueNumber) => {
      const site = sites.value.find(s => s.unique_number === uniqueNumber)
      selectedSite.value = site
      selectedDate.value = site?.visit_date || ''
      showDatePicker.value = true
    }

    // 关闭日期选择器
    const closeDatePicker = () => {
      showDatePicker.value = false
      selectedSite.value = null
      selectedDate.value = ''
    }

    // 确认访问
    const confirmVisit = async () => {
      if (!selectedDate.value) {
        alert('请选择访问日期')
        return
      }

      try {
        await heritageAPI.addVisit(selectedSite.value.unique_number, selectedDate.value)
        if (selectedSite.value) {
          selectedSite.value.visit_date = selectedDate.value
        }
        await fetchStats()
        closeDatePicker()
      } catch (error) {
        console.error('保存访问记录失败:', error)
      }
    }

    // 取消访问
    const removeVisit = async (uniqueNumber) => {
      try {
        await heritageAPI.removeVisit(uniqueNumber)
        const site = sites.value.find(s => s.unique_number === uniqueNumber)
        if (site) {
          site.visit_date = null
        }
        await fetchStats()
      } catch (error) {
        console.error('取消访问失败:', error)
      }
    }

    // 统一处理访问切换
    const toggleVisit = (uniqueNumber) => {
      const site = sites.value.find(s => s.unique_number === uniqueNumber)
      if (site?.visit_date) {
        selectedSite.value = site
        showUnvisitConfirm.value = true
      } else {
        openDatePicker(uniqueNumber)
      }
    }

    // 关闭取消确认弹窗
    const closeUnvisitConfirm = () => {
      showUnvisitConfirm.value = false
      selectedSite.value = null
    }

    // 确认取消到访
    const confirmUnvisit = async () => {
      if (selectedSite.value) {
        await removeVisit(selectedSite.value.unique_number)
        closeUnvisitConfirm()
      }
    }

    // 重置过滤
    const resetFilters = () => {
      filters.country = ''
      filters.category = ''
      filters.date_inscribed = ''
      filters.visit_year = ''
      filters.search = ''
      filters.visited_only = false
      filters.transboundary = false
      filters.danger = false
      currentPage.value = 1
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchSites()
    }

    // 导出遗产列表
    const exportSites = async () => {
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
        alert('导出失败，请重试')
      }
    }

    // 导入相关函数
    const handleFileChange = (file) => {
      importFile.value = file.raw
      analyzeFile()
    }

    const analyzeFile = async () => {
      if (!importFile.value) return

      analyzing.value = true
      try {
        const response = await importAPI.analyze(importFile.value)
        if (response.data.success) {
          importSummary.value = response.data.data.summary
          importAdditions.value = response.data.data.additions
          importUpdates.value = response.data.data.updates
          importDeletions.value = response.data.data.deletions
          importStep.value = 2
        }
      } catch (error) {
        console.error('分析文件失败:', error)
        importResult.value = {
          success: false,
          message: error.response?.data?.error || '分析文件失败，请重试'
        }
        importStep.value = 3
      } finally {
        analyzing.value = false
      }
    }

    const confirmImport = async () => {
      if (!importFile.value) return

      importing.value = true
      try {
        const changes = {
          add_unique_numbers: importAdditions.value.map(a => a.unique_number),
          update_unique_numbers: importUpdates.value.map(u => u.unique_number),
          delete_unique_numbers: importDeletions.value.map(d => d.unique_number)
        }

        const response = await importAPI.confirm(importFile.value, changes)
        if (response.data.success) {
          importResult.value = {
            success: true,
            message: response.data.data.message
          }
          importStep.value = 3

          // 刷新数据
          fetchSites()
          fetchStats()
        }
      } catch (error) {
        importResult.value = {
          success: false,
          message: error.response?.data?.error || '导入失败，请重试'
        }
        importStep.value = 3
      } finally {
        importing.value = false
      }
    }

    const cancelImport = () => {
      showImportDialog.value = false
      resetImportState()
    }

    const closeImportDialog = () => {
      showImportDialog.value = false
      resetImportState()
    }

    const resetImportState = () => {
      importStep.value = 1
      importFile.value = null
      importSummary.value = { to_add: 0, to_update: 0, to_delete: 0 }
      importAdditions.value = []
      importUpdates.value = []
      importDeletions.value = []
      importing.value = false
      importResult.value = { success: false, message: '' }
    }

    // 监听
    watch(currentPage, () => {
      if (viewMode.value === 'list') fetchSites()
    })
    watch(() => [filters.country, filters.category, filters.date_inscribed, filters.visit_year, filters.search, filters.visited_only, filters.transboundary, filters.danger], async () => {
      // 触发下拉框联动更新
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()

      if (viewMode.value === 'list') {
        fetchSites()
      } else {
        await fetchAllSitesForMap()  // 获取地图数据
        if (map) addSiteMarkers()     // 刷新标记
      }
    })

    // 初始化地图
    const initMap = () => {
      if (!mapContainer.value) return

      // 销毁已存在的地图
      if (map) {
        map.remove()
      }

      // 创建地图
      map = L.map(mapContainer.value).setView([20, 0], 2)

      // 添加 OpenStreetMap 图层
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
      }).addTo(map)

      // 添加遗产标记
      addSiteMarkers()
    }

    // 添加遗产标记到地图
    const addSiteMarkers = () => {
      if (!map) return

      // 清除现有标记
      map.eachLayer((layer) => {
        if (layer instanceof L.Marker) {
          map.removeLayer(layer)
        }
      })

      // 为每个遗产添加标记（使用 mapSites 获取完整数据）
      mapSites.value.forEach(site => {
        if (site.longitude && site.latitude) {
          const color = site.visit_date ? 'green' : 'blue'
          const marker = L.marker([site.latitude, site.longitude])
            .addTo(map)
            .bindPopup(`
              <div style="min-width: 200px;">
                <h4 style="margin: 0 0 8px; font-weight: bold;">${site.name_zh || site.name_en}</h4>
                <p style="margin: 0 0 4px; font-size: 12px;">${site.country_zh || site.country_en}</p>
                <p style="margin: 0; font-size: 12px;">${site.category === 'C' ? '文化遗产' : site.category === 'N' ? '自然遗产' : '混合遗产'} | ${site.date_inscribed}</p>
                ${site.visit_date ? `<p style="margin: 8px 0 0; color: green; font-size: 12px;">✓ 已到访: ${site.visit_date}</p>` : ''}
              </div>
            `)
        }
      })
    }

    // 切换到地图视图
    const switchToMap = async () => {
      viewMode.value = 'map'
      // 先获取所有数据用于地图
      await fetchAllSitesForMap()
      nextTick(() => {
        initMap()
      })
    }

    // 切换到列表视图
    const switchToList = () => {
      viewMode.value = 'list'
    }

    onMounted(() => {
      fetchSites()
      fetchCountries()
      fetchCategories()
      fetchYears()
      fetchVisitYears()
      fetchStats()
    })

    return {
      sites, mapSites, countries, categories, years, visitYears, stats, loading, currentPage, pagination, byCategory,
      filters, showDatePicker, showUnvisitConfirm, selectedSite, selectedDate,
      viewMode, mapContainer,
      fetchSites, fetchCountries, fetchCategories, fetchYears, fetchVisitYears, fetchStats, fetchAllSitesForMap,
      onCountryChange, onCategoryChange, onDateInscribedChange, onVisitedChange, onTransboundaryChange, onDangerChange, onVisitYearChange, openDatePicker, closeDatePicker,
      confirmVisit, closeUnvisitConfirm, confirmUnvisit, toggleVisit, resetFilters, exportSites,
      switchToList, switchToMap, initMap, addSiteMarkers,
      // 导入相关
      showImportDialog, importStep, importSummary, importAdditions, importUpdates, importDeletions, importing, analyzing, importResult, activeCollapse,
      handleFileChange, analyzeFile, confirmImport, cancelImport, closeImportDialog
    }
  }
}
</script>

<!-- 全局样式：防止弹窗导致页面抖动 -->
<style>
html, body {
  overflow-y: scroll !important;
  margin-right: calc(100vw - 100%);  /* 始终保留滚动条宽度，防止抖动 */
}
</style>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.app-header {
  background: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 30px 0;
  margin-bottom: 40px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.header-content h1 {
  font-size: 32px;
  color: var(--dark-text);
}

.header-stats {
  font-size: 16px;
  color: #718096;
}

.app-main {
  flex: 1;
  padding-bottom: 40px;
}

.filter-bar {
  margin-bottom: 30px;
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.filter-row .el-select {
  margin-right: 0;
}

.dialog-site-name {
  font-size: 16px;
  font-weight: 500;
  color: var(--dark-text);
  margin-bottom: 16px;
}

.unvisit-content {
  text-align: center;
}

.visit-info {
  background: #f8f9fa;
  padding: 8px 12px;
  border-radius: 6px;
  color: #6c757d;
  font-size: 14px;
  margin-top: 12px;
}

.page-info {
  display: flex;
  align-items: center;
  min-width: 100px;
  text-align: center;
  font-weight: 500;
  color: var(--dark-text);
  margin-left: 16px;
}

.app-footer {
  background: white;
  text-align: center;
  padding: 20px;
  margin-top: 40px;
  color: #718096;
  border-top: 1px solid var(--border-color);
}

.filter-result {
  margin-bottom: 20px;
  font-size: 15px;
  color: #4a5568;
  font-weight: 500;
}

.category-stats {
  font-weight: normal;
  color: #4a5568;
  margin-left: 4px;
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 15px;
  }

  .filter-row {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-row .el-select,
  .filter-row .el-input {
    width: 100% !important;
  }
}

.view-tabs {
  margin-bottom: 20px;
}

.result-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-options {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 8px 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid var(--border-color);
}

.filter-options .el-checkbox {
  margin-right: 0;
}

.map-container {
  height: 600px;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.map {
  height: 100%;
  width: 100%;
  z-index: 1;
}

/* 确保 Leaflet 弹窗样式正确 */
:deep(.leaflet-popup-content-wrapper) {
  border-radius: 8px;
}

:deep(.leaflet-popup-content) {
  margin: 12px 16px;
}
</style>
