<template>
  <div class="app-wrapper">
    <!-- 顶部导航栏 -->
    <nav class="main-nav">
      <div class="nav-container">
        <div class="nav-brand">
          <span class="brand-icon">🌍</span>
          <h1>生活记录</h1>
        </div>
        <div class="nav-menu">
          <!-- 世界遗产下拉菜单 -->
          <el-dropdown trigger="hover" @command="handleMenuCommand">
            <div class="nav-item" :class="{ active: currentPage.startsWith('heritage') }">
              <el-icon><Star /></el-icon>
              <span>世界遗产</span>
              <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="heritage">遗产列表</el-dropdown-item>
                <el-dropdown-item command="heritage-countries">国家统计</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <!-- 基金下拉菜单 -->
          <el-dropdown trigger="hover" @command="handleMenuCommand">
            <div class="nav-item" :class="{ active: currentPage.startsWith('fund') }">
              <el-icon><Money /></el-icon>
              <span>基金净值</span>
              <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="fund-exchange">场内基金</el-dropdown-item>
                <el-dropdown-item command="fund-otc">场外基金</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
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
import { Star, Money, ArrowDown } from '@element-plus/icons-vue'

// 导入子页面组件
import HeritageApp from './heritage/App.vue'
import HeritageCountries from './heritage/components/CountryStats.vue'
import FundApp from './fund/App.vue'

export default {
  name: 'App',
  components: {
    HeritageApp,
    HeritageCountries,
    FundApp,
    Star,
    Money,
    ArrowDown
  },
  setup() {
    const currentPage = ref('heritage')
    const pageType = ref('')  // 用于传递子页面类型 (exchange/otc)

    const pageComponents = {
      'heritage': markRaw(HeritageApp),
      'heritage-countries': markRaw(HeritageCountries),
      'fund-exchange': markRaw(FundApp),
      'fund-otc': markRaw(FundApp),
    }

    const pageTitles = {
      'heritage': '世界遗产 - Life Tracker',
      'heritage-countries': '国家统计 - Life Tracker',
      'fund-exchange': '场内基金 - Life Tracker',
      'fund-otc': '场外基金 - Life Tracker',
    }

    const pagePaths = {
      'heritage': '/',
      'heritage-countries': '/heritage/countries',
      'fund-exchange': '/fund/exchange',
      'fund-otc': '/fund/otc',
    }

    const currentPageComponent = computed(() => {
      return pageComponents[currentPage.value] || pageComponents['heritage']
    })

    const handleMenuCommand = (command) => {
      switchPage(command)
    }

    const switchPage = (pageId) => {
      currentPage.value = pageId
      
      // 设置 pageType 用于基金页面区分场内/场外
      if (pageId === 'fund-exchange') {
        pageType.value = 'exchange'
      } else if (pageId === 'fund-otc') {
        pageType.value = 'otc'
      } else {
        pageType.value = ''
      }
      
      // 更新 URL 和页面标题
      const path = pagePaths[pageId] || '/'
      const title = pageTitles[pageId] || '生活记录'
      window.history.pushState({ page: pageId }, '', path)
      document.title = title
    }

    // 处理浏览器前进后退
    window.addEventListener('popstate', (event) => {
      if (event.state && event.state.page) {
        currentPage.value = event.state.page
      } else {
        // 根据 URL 判断
        initFromURL()
      }
    })

    // 初始化时检查 URL
    const initFromURL = () => {
      const path = window.location.pathname
      for (const [pageId, pagePath] of Object.entries(pagePaths)) {
        if (path === pagePath) {
          currentPage.value = pageId
          if (pageId === 'fund-exchange') {
            pageType.value = 'exchange'
          } else if (pageId === 'fund-otc') {
            pageType.value = 'otc'
          }
          document.title = pageTitles[pageId] || '生活记录'
          return
        }
      }
      // 默认首页
      currentPage.value = 'heritage'
      document.title = pageTitles['heritage']
    }

    initFromURL()

    return {
      currentPage,
      pageType,
      currentPageComponent,
      handleMenuCommand,
      switchPage
    }
  }
}
</script>

<!-- 全局样式 -->
<style>
html, body {
  overflow-y: scroll !important;
  margin-right: calc(100vw - 100%);
}

* {
  box-sizing: border-box;
}

:root {
  --primary-color: #6366f1;
  --success-color: #10b981;
  --warning-color: #f59e0b;
  --danger-color: #ef4444;
  --info-color: #909399;
  --dark-text: #303133;
  --border-color: #e4e7ed;
  --bg-color: #f5f7fa;
}

.card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
}

.grid {
  display: grid;
  gap: 20px;
}

.grid-3 {
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
}

.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
}

.badge-primary {
  background: var(--bg-color);
  color: var(--dark-text);
}

.el-table {
  border-radius: 12px;
  overflow: hidden;
}

.el-table th {
  background: #f8f9fa !important;
}
</style>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f0f4ff 0%, #e8f0fe 50%, #f5f3ff 100%);
}

.main-nav {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 64px;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-icon {
  font-size: 28px;
}

.nav-brand h1 {
  font-size: 22px;
  font-weight: 700;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0;
}

.nav-menu {
  display: flex;
  gap: 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: 8px;
  text-decoration: none;
  color: var(--dark-text);
  font-weight: 500;
  transition: all 0.3s ease;
  cursor: pointer;
  border: none;
  background: none;
}

.nav-item:hover {
  background: #f1f5f9;
  color: var(--primary-color);
}

.nav-item.active {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: white;
}

.dropdown-arrow {
  margin-left: 4px;
  font-size: 12px;
}

.main-content {
  flex: 1;
  padding: 24px 0;
}
</style>
