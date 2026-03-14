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
          <!-- 世界遗产 -->
          <div
            class="nav-category"
            :class="{ active: activeCategory === 'heritage' }"
            @mouseenter="activeCategory = 'heritage'"
            @mouseleave="activeCategory = ''"
          >
            <span class="nav-category-label">
              <el-icon><Star /></el-icon>
              世界遗产
              <el-icon class="arrow"><ArrowDown /></el-icon>
            </span>
            <!-- 下拉菜单 -->
            <div v-if="activeCategory === 'heritage'" class="dropdown-menu dropdown-menu-center">
              <div class="menu-section">
                <h3>遗产浏览</h3>
                <div class="menu-items">
                  <div class="menu-item" @click="switchPage('heritage')">
                    <div class="menu-item-content">
                      <el-icon><List /></el-icon>
                      <div>
                        <span class="item-title">遗产列表</span>
                        <span class="item-desc">浏览全球世界遗产</span>
                      </div>
                    </div>
                  </div>
                  <div class="menu-item" @click="switchPage('heritage-countries')">
                    <div class="menu-item-content">
                      <el-icon><Location /></el-icon>
                      <div>
                        <span class="item-title">地区统计</span>
                        <span class="item-desc">按国家查看遗产分布</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div class="menu-section">
                <h3>我的到访</h3>
                <div class="menu-items">
                  <div class="menu-item" @click="switchPage('heritage-visit-stats')">
                    <div class="menu-item-content">
                      <el-icon><TrendCharts /></el-icon>
                      <div>
                        <span class="item-title">到访统计</span>
                        <span class="item-desc">历年到访趋势分析</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div class="menu-section">
                <h3>系统管理</h3>
                <div class="menu-items">
                  <div class="menu-item" @click="switchPage('heritage-manage')">
                    <div class="menu-item-content">
                      <el-icon><Setting /></el-icon>
                      <div>
                        <span class="item-title">遗产管理</span>
                        <span class="item-desc">设置与数据导入</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </nav>

    <!-- 页面内容 -->
    <main class="main-content" @click="activeCategory = ''">
      <component :is="currentPageComponent" :page-type="pageType" />
    </main>
  </div>
</template>

<script>
import { ref, computed, markRaw } from 'vue'
import { Star, ArrowDown, List, Location, TrendCharts } from '@element-plus/icons-vue'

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
    TrendCharts
  },
  setup() {
    const currentPage = ref('heritage')
    const pageType = ref('')
    const activeCategory = ref('')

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
      activeCategory.value = ''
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
      activeCategory,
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
  height: 100%;
  padding: 0 20px;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 3px solid transparent;
}

.nav-category:hover,
.nav-category.active {
  background: rgba(255, 255, 255, 0.1);
  border-bottom-color: #4da6ff;
}

.nav-category-label {
  display: flex;
  align-items: center;
  gap: 8px;
  color: white;
  font-size: 14px;
  font-weight: 500;
}

.nav-category-label .arrow {
  font-size: 12px;
  transition: transform 0.2s;
}

.nav-category.active .arrow {
  transform: rotate(180deg);
}

/* 下拉菜单 */
.dropdown-menu {
  position: absolute;
  top: 100%;
  background: white;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.18);
  border-radius: 0 0 12px 12px;
  padding: 24px;
  display: flex;
  gap: 40px;
  min-width: 480px;
  z-index: 1001;
}

.dropdown-menu-left {
  left: 0;
}

.dropdown-menu-center {
  left: 50%;
  transform: translateX(-50%);
}

.dropdown-menu-right {
  right: 0;
  left: auto;
}

.menu-section {
  min-width: 200px;
}

.menu-section h3 {
  font-size: 12px;
  font-weight: 600;
  color: var(--light-text);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--primary-color);
}

.menu-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.menu-item {
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid #e2e8f0;
  background: #fafbfc;
}

.menu-item:hover {
  background: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
  border-color: var(--primary-color);
}

.menu-item-content {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
}

.menu-item-content .el-icon {
  font-size: 22px;
  color: var(--primary-color);
}

.menu-item-content > div {
  display: flex;
  flex-direction: column;
}

.item-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--dark-text);
}

.item-desc {
  font-size: 12px;
  color: var(--light-text);
  margin-top: 3px;
}

/* 主内容 */
.main-content {
  flex: 1;
}
</style>
