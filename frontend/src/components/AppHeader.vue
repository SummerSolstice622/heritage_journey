<template>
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
        <el-button @click="$emit('open-import')" size="small">
          <el-icon><Upload /></el-icon> 导入新数据
        </el-button>
      </div>
    </div>
  </header>
</template>

<script>
import { Upload } from '@element-plus/icons-vue'

export default {
  name: 'AppHeader',
  components: { Upload },
  props: {
    stats: { type: Object, default: null }
  },
  emits: ['open-import']
}
</script>

<style scoped>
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
</style>
