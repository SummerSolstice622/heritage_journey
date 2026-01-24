<template>
  <div class="app-wrapper">
    <!-- 顶部导航 -->
    <AppHeader :stats="stats" @open-import="showImportDialog = true" />

    <!-- 主要内容 -->
    <main class="app-main">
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
          :sites="sites"
          :loading="loading"
          :view-mode="viewMode"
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

    <!-- 底部 -->
    <AppFooter />
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import AppHeader from './components/AppHeader.vue'
import AppFooter from './components/AppFooter.vue'
import FilterBar from './components/FilterBar.vue'
import ResultBar from './components/ResultBar.vue'
import SiteView from './components/SiteView.vue'
import PaginationBar from './components/PaginationBar.vue'
import DatePickerDialog from './components/DatePickerDialog.vue'
import UnvisitConfirmDialog from './components/UnvisitConfirmDialog.vue'
import ImportDialog from './components/ImportDialog.vue'

import { useSites } from './composables/useSites'
import { useFilters } from './composables/useFilters'
import { useVisit } from './composables/useVisit'
import { useStats } from './composables/useStats'
import { useExport } from './composables/useExport'

export default {
  name: 'App',
  components: {
    AppHeader,
    AppFooter,
    FilterBar,
    ResultBar,
    SiteView,
    PaginationBar,
    DatePickerDialog,
    UnvisitConfirmDialog,
    ImportDialog
  },
  setup() {
    const viewMode = ref('list')
    const showImportDialog = ref(false)

    // Composables
    const { sites, loading, pagination, byCategory, filters, currentPage, fetchSites, resetAndFetch } = useSites()
    const { countries, categories, years, visitYears, fetchFilterOptions, handleFilterChange, handleReset } = useFilters(resetAndFetch)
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
    }

    // 导入完成
    const onImportComplete = () => {
      fetchSites()
      fetchStats()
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
      countries, categories, years, visitYears,
      stats,
      viewMode,
      showDatePicker, showUnvisitConfirm, selectedSite,
      showImportDialog,
      // 方法
      handleFilterChange,
      handleReset,
      onSearch,
      handleExport,
      toggleVisit,
      confirmVisit,
      confirmUnvisit,
      switchView,
      onImportComplete
    }
  }
}
</script>

<!-- 全局样式：防止弹窗导致页面抖动 -->
<style>
html, body {
  overflow-y: scroll !important;
  margin-right: calc(100vw - 100%);
}
</style>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.app-main {
  flex: 1;
  padding-bottom: 40px;
}
</style>
