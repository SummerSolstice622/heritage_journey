<template>
  <div class="app-wrapper">
    <!-- 顶部导航栏 -->
    <nav class="main-nav">
      <div class="nav-container">
        <div class="nav-brand">
          <h1>Life Tracker</h1>
        </div>
        <div class="nav-menu">
          <div
            v-for="item in menuItems"
            :key="item.path"
            class="nav-item"
            :class="{ active: currentPage === item.id }"
            @click="switchPage(item.id)"
          >
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </div>
        </div>
      </div>
    </nav>

    <!-- 页面内容 -->
    <main class="main-content">
      <component :is="currentPageComponent" />
    </main>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { Star, Money } from '@element-plus/icons-vue'

// 导入两个子页面组件
import HeritageApp from './heritage/App.vue'
import FundApp from './fund/App.vue'

export default {
  name: 'App',
  components: {
    HeritageApp,
    FundApp
  },
  setup() {
    const currentPage = ref('heritage')

    const menuItems = [
      { id: 'heritage', path: '/', label: '世界遗产', icon: Star },
      { id: 'fund', path: '/fund', label: '基金净值', icon: Money }
    ]

    const currentPageComponent = computed(() => {
      return currentPage.value === 'fund' ? FundApp : HeritageApp
    })

    const switchPage = (pageId) => {
      currentPage.value = pageId
      // 更新 URL 和页面标题
      const item = menuItems.find(m => m.id === pageId)
      if (item) {
        window.history.pushState({}, '', item.path)
        document.title = pageId === 'fund' ? '基金净值查询 - Life Tracker' : '世界遗产 - Life Tracker'
      }
    }

    // 处理浏览器前进后退
    window.addEventListener('popstate', () => {
      const path = window.location.pathname
      const item = menuItems.find(m => m.path === path)
      if (item) {
        currentPage.value = item.id
      }
    })

    // 初始化时检查 URL
    const initFromURL = () => {
      const path = window.location.pathname
      const item = menuItems.find(m => m.path === path)
      if (item) {
        currentPage.value = item.id
        document.title = item.id === 'fund' ? '基金净值查询 - Life Tracker' : '世界遗产 - Life Tracker'
      }
    }

    initFromURL()

    return {
      currentPage,
      menuItems,
      currentPageComponent,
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
  --primary-color: #667eea;
  --success-color: #67c23a;
  --warning-color: #e6a23c;
  --danger-color: #f56c6c;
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
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.main-nav {
  background: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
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
  height: 70px;
}

.nav-brand h1 {
  font-size: 24px;
  color: var(--primary-color);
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
  background: var(--bg-color);
  color: var(--primary-color);
}

.nav-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.main-content {
  flex: 1;
  padding: 24px 0;
}
</style>
