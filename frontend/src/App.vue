<template>
  <div class="app-wrapper">
    <!-- 顶部横幅导航栏 -->
    <nav class="top-nav">
      <div class="nav-container">
        <div class="nav-brand">
          <span class="brand-icon">🌍</span>
          <h1>生活记录</h1>
        </div>
        <div class="nav-links">
          <!-- Tab按钮 - 遗产列表 -->
          <div
            class="nav-category"
            :class="{ active: currentPage === 'heritage' }"
            @click="switchPage('heritage')"
          >
            <el-icon><List /></el-icon>
            <span>遗产列表</span>
          </div>
          <!-- Tab按钮 - 地区统计 -->
          <div
            class="nav-category"
            :class="{ active: currentPage === 'heritage-countries' }"
            @click="switchPage('heritage-countries')"
          >
            <el-icon><Location /></el-icon>
            <span>地区统计</span>
          </div>
          <!-- Tab按钮 - 到访统计 -->
          <div
            class="nav-category"
            :class="{ active: currentPage === 'heritage-visit-stats' }"
            @click="switchPage('heritage-visit-stats')"
          >
            <el-icon><TrendCharts /></el-icon>
            <span>到访统计</span>
          </div>
          <!-- Tab按钮 - 遗产管理 -->
          <div
            class="nav-category"
            :class="{ active: currentPage === 'heritage-manage' }"
            @click="switchPage('heritage-manage')"
          >
            <el-icon><Setting /></el-icon>
            <span>遗产管理</span>
          </div>
        </div>
      </div>
    </nav>

    <!-- 页面内容 -->
    <main class="main-content">
      <component :is="currentPageComponent" :page-type="pageType" />
    </main>
  </div>
</template>

<script>
import { ref, computed, markRaw } from 'vue'
import { Star, ArrowDown, List, Location, TrendCharts, Setting } from '@element-plus/icons-vue'

// 导入子页面组件
import HeritageApp from './HeritageApp.vue'
import HeritageCountries from './components/CountryStats.vue'
import HeritageVisitStats from './components/VisitStats.vue'
import HeritageManage from './components/ManagePage.vue'

export default {
  name: 'App',
  components: {
    HeritageApp,
    HeritageCountries,
    HeritageVisitStats,
    HeritageManage,
    Star,
    ArrowDown,
    List,
    Location,
    TrendCharts,
    Setting
  },
  setup() {
    const currentPage = ref('heritage')
    const pageType = ref('')

    const pageComponents = {
      'heritage': markRaw(HeritageApp),
      'heritage-countries': markRaw(HeritageCountries),
      'heritage-visit-stats': markRaw(HeritageVisitStats),
      'heritage-manage': markRaw(HeritageManage),
    }

    const pageTitles = {
      'heritage': '世界遗产 - Heritage Journey',
      'heritage-countries': '地区统计 - Heritage Journey',
      'heritage-visit-stats': '到访统计 - Heritage Journey',
      'heritage-manage': '遗产管理 - Heritage Journey',
    }

    const pagePaths = {
      'heritage': '/',
      'heritage-countries': '/heritage/country-stats',
      'heritage-visit-stats': '/heritage/visit-stats',
      'heritage-manage': '/heritage/manage',
    }

    const currentPageComponent = computed(() => {
      return pageComponents[currentPage.value] || pageComponents['heritage']
    })

    const switchPage = (pageId) => {
      currentPage.value = pageId
      pageType.value = ''

      const path = pagePaths[pageId] || '/'
      const title = pageTitles[pageId] || '生活记录'
      window.history.pushState({ page: pageId }, '', path)
      document.title = title
    }

    window.addEventListener('popstate', (event) => {
      if (event.state && event.state.page) {
        currentPage.value = event.state.page
      } else {
        initFromURL()
      }
    })

    const initFromURL = () => {
      const path = window.location.pathname
      for (const [pageId, pagePath] of Object.entries(pagePaths)) {
        if (path === pagePath) {
          currentPage.value = pageId
          document.title = pageTitles[pageId] || '生活记录'
          return
        }
      }
      currentPage.value = 'heritage'
      document.title = pageTitles['heritage']
    }

    initFromURL()

    return {
      currentPage,
      pageType,
      currentPageComponent,
      switchPage
    }
  }
}
</script>

<style>
html, body {
  overflow-y: scroll !important;
  margin: 0;
  padding: 0;
}

* {
  box-sizing: border-box;
}

:root {
  --primary-color: #6366f1;
  --primary-dark: #4f46e5;
  --success-color: #10b981;
  --warning-color: #f59e0b;
  --danger-color: #ef4444;
  --info-color: #909399;
  --dark-text: #1e293b;
  --light-text: #64748b;
  --border-color: #e2e8f0;
  --bg-color: #f8fafc;
  --nav-height: 60px;
}

.container {
  max-width: 100%;
  margin: 0;
  padding: 0 24px;
}

/* 过滤栏、表格等控件透明底色 */
.filter-bar,
.result-bar,
.el-table,
.pagination-bar,
.settings-form,
.manage-cards {
  background: transparent !important;
}

.el-table {
  border-radius: 8px;
  overflow: hidden;
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
}

.el-table th {
  background: rgba(248, 249, 250, 0.8) !important;
}
</style>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
  margin: 0;
  padding: 0;
  width: 100%;
}

/* 顶部导航 */
.top-nav {
  background: #002b5c;
  height: var(--nav-height);
  position: sticky;
  top: 0;
  z-index: 1000;
  width: 100%;
  margin: 0;
  padding: 0;
}

.nav-container {
  max-width: 100%;
  margin: 0;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  width: 100%;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-icon {
  font-size: 24px;
}

.nav-brand h1 {
  font-size: 20px;
  font-weight: 600;
  color: white;
  margin: 0;
}

.nav-links {
  display: flex;
  gap: 4px;
  height: 100%;
}

.nav-category {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  height: 100%;
  padding: 0 16px;
  cursor: pointer;
  transition: background 0.2s, border-color 0.2s;
  border-bottom: 3px solid transparent;
  color: white;
  font-size: 14px;
  font-weight: 500;
  white-space: nowrap;
}

.nav-category:hover {
  background: rgba(255, 255, 255, 0.1);
}

.nav-category.active {
  background: rgba(255, 255, 255, 0.15);
  border-bottom-color: #4da6ff;
}

.nav-category .el-icon {
  font-size: 16px;
}

/* 下拉菜单 - 已移除，改用Tab按钮 */

/* 主内容 */
.main-content {
  flex: 1;
}
</style>
