<template>
  <header class="app-header">
    <div class="header-content">
      <div class="header-title">
        <h1>{{ title }}</h1>
        <p class="header-subtitle" v-if="subtitle">{{ subtitle }}</p>
      </div>
      <div class="header-stats" v-if="stats">
        <div class="stat-item main">
          <span class="stat-value">{{ stats.total_heritage_sites || 0 }}</span>
          <span class="stat-label">处遗产</span>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.visited_heritage_sites || 0 }}</span>
          <span class="stat-label">已到访</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.total_countries || 0 }}</span>
          <span class="stat-label">个国家</span>
        </div>
        <template v-if="showActions">
          <el-button @click="$emit('open-import')" type="primary" size="default">
            <el-icon><Upload /></el-icon>
            导入数据
          </el-button>
          <el-button @click="$emit('open-settings')" size="default">
            <el-icon><Setting /></el-icon>
            设置
          </el-button>
        </template>
      </div>
    </div>
  </header>
</template>

<script>
import { Upload, Setting } from '@element-plus/icons-vue'

export default {
  name: 'AppHeader',
  components: { Upload, Setting },
  props: {
    stats: { type: Object, default: null },
    title: { type: String, default: '世界遗产' },
    subtitle: { type: String, default: '' },
    showActions: { type: Boolean, default: true }
  },
  emits: ['open-import', 'open-settings']
}
</script>

<style scoped>
.app-header {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  padding: 24px 32px;
  margin-bottom: 24px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
}

.header-title h1 {
  font-size: 24px;
  color: var(--dark-text);
  margin: 0 0 4px 0;
  font-weight: 600;
}

.header-subtitle {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.header-stats {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-item {
  text-align: center;
}

.stat-item.main {
  min-width: 80px;
}

.stat-item .stat-value {
  display: block;
  font-size: 28px;
  font-weight: 600;
  color: var(--primary-color);
  line-height: 1.2;
}

.stat-item .stat-label {
  font-size: 12px;
  color: #909399;
}

.stat-divider {
  width: 1px;
  height: 40px;
  background: var(--border-color);
}
</style>
