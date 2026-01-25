<template>
  <div class="heritage-page">
    <!-- 顶部导航 -->
    <AppHeader 
      :stats="stats" 
      @open-import="showImportDialog = true" 
      @open-settings="showSettingsDialog = true"
    />

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 过滤控件 -->
        <FilterBar
          :countries="countries"
          :categories="categories"
          :years="years"
          :visit-years="visitYears"
          :filters="filters"
          @filter-change="handleFilterChange"
          @reset="handleReset"
          @search="onSearch"
          @export="handleExport"
        />

        <!-- 结果统计和视图切换 -->
        <ResultBar
          :pagination="pagination"
          :by-category="byCategory"
          :view-mode="viewMode"
          @switch-view="switchView"
        />

        <!-- 遗产列表 / 地图 -->
        <SiteView
          :sites="viewMode === 'map' ? allSites : sites"
          :loading="loading"
          :view-mode="viewMode"
          :description-lines="displaySettings.descriptionLines"
          @toggle-visit="toggleVisit"
        />

        <!-- 分页 -->
        <PaginationBar
          v-model="currentPage"
          :pagination="pagination"
        />
      </div>
    </main>

    <!-- 日期选择弹窗 -->
    <DatePickerDialog
      v-model="showDatePicker"
      :site="selectedSite"
      @confirm="confirmVisit"
    />

    <!-- 取消到访确认弹窗 -->
    <UnvisitConfirmDialog
      v-model="showUnvisitConfirm"
      :site="selectedSite"
      @confirm="confirmUnvisit"
    />

    <!-- 导入数据弹窗 -->
    <ImportDialog
      v-model="showImportDialog"
      @imported="onImportComplete"
    />

    <!-- 设置弹窗 -->
    <SettingsDialog
      v-model="showSettingsDialog"
      @settings-change="onSettingsChange"
    />

    <!-- 底部 -->
    <AppFooter />
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import AppHeader from './components/AppHeader.vue'
import AppFooter from './components/AppFooter.vue'
import FilterBar from './components/common/FilterBar.vue'
import ResultBar from './components/common/ResultBar.vue'
import SiteView from './components/SiteView.vue'
import PaginationBar from './components/common/PaginationBar.vue'
import DatePickerDialog from './components/dialogs/DatePickerDialog.vue'
import UnvisitConfirmDialog from './components/dialogs/UnvisitConfirmDialog.vue'
import ImportDialog from './components/dialogs/ImportDialog.vue'
import SettingsDialog, { getDisplaySettings } from './components/dialogs/SettingsDialog.vue'

import { useSites } from './composables/useSites'
import { useFilters } from './composables/useFilters'
import { useVisit } from './composables/useVisit'
import { useStats } from './composables/useStats'
import { useExport } from './composables/useExport'

export default {
  name: 'HeritageApp',
  components: {
    AppHeader,
    AppFooter,
    FilterBar,
    ResultBar,
    SiteView,
    PaginationBar,
    DatePickerDialog,
    UnvisitConfirmDialog,
    ImportDialog,
    SettingsDialog
  },
  setup() {
    const viewMode = ref('list')
    const showImportDialog = ref(false)
    const showSettingsDialog = ref(false)
    
    // 显示设置
    const displaySettings = reactive(getDisplaySettings())

    // Composables - 传入初始 pageSize
    const { sites, loading, pagination, byCategory, filters, currentPage, fetchSites, resetAndFetch, setFilters, setPageSize, allSites, fetchAllSites } = useSites(displaySettings.pageSize)
    const { countries, categories, years, visitYears, fetchFilterOptions, handleFilterChange: onFilterChange, handleReset: onFilterReset } = useFilters((newFilters) => {
      // 当过滤器变化时，更新 filters 并重新获取
      setFilters(newFilters)
      // 如果当前是地图模式，也需要重新获取地图数据
      if (viewMode.value === 'map') {
        fetchAllSites()
      }
    })
    
    // 包装 handleFilterChange 和 handleReset
    const handleFilterChange = (newFilters) => {
      onFilterChange(newFilters)
    }
    
    const handleReset = () => {
      // 重置 filters 为默认值
      Object.assign(filters, {
        country: '',
        category: '',
        date_inscribed: '',
        visit_year: '',
        search: '',
        visited_only: false,
        transboundary: false,
        danger: false
      })
      onFilterReset()
      // 如果当前是地图模式，也需要重新获取地图数据
      if (viewMode.value === 'map') {
        fetchAllSites()
      }
    }
    const { stats, fetchStats } = useStats()
    const { exportSites: doExport } = useExport()
    const {
      showDatePicker, showUnvisitConfirm, selectedSite,
      toggleVisit, confirmVisit, confirmUnvisit
    } = useVisit(() => fetchStats())

    // 搜索
    const onSearch = () => {
      fetchSites()
    }

    // 导出
    const handleExport = () => {
      doExport(filters)
    }

    // 切换视图
    const switchView = (mode) => {
      viewMode.value = mode
      // 地图模式下获取所有数据
      if (mode === 'map') {
        fetchAllSites()
      }
    }

    // 导入完成
    const onImportComplete = () => {
      fetchSites()
      fetchStats()
    }

    // 设置变更
    const onSettingsChange = (newSettings) => {
      Object.assign(displaySettings, newSettings)
      if (newSettings.pageSize) {
        setPageSize(newSettings.pageSize)
        fetchSites()
      }
    }

    // 初始化
    onMounted(() => {
      fetchSites()
      fetchFilterOptions({})
      fetchStats()
    })

    return {
      // 共享状态
      sites, loading, pagination, byCategory, filters, currentPage,
      allSites,
      countries, categories, years, visitYears,
      stats,
      viewMode,
      showDatePicker, showUnvisitConfirm, selectedSite,
      showImportDialog,
      showSettingsDialog,
      displaySettings,
      // 方法
      handleFilterChange,
      handleReset,
      onSearch,
      handleExport,
      toggleVisit,
      confirmVisit,
      confirmUnvisit,
      switchView,
      onImportComplete,
      onSettingsChange
    }
  }
}
</script>

<style scoped>
.heritage-page {
  /* 页面容器样式 */
}

.page-main {
  padding-bottom: 40px;
}
</style>
