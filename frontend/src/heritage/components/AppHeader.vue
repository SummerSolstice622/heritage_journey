<template>
  <HeaderCard :title="title" :subtitle="subtitle">
    <template #stats v-if="stats">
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
    </template>
  </HeaderCard>
</template>

<script>
import { Upload, Setting } from '@element-plus/icons-vue'
import HeaderCard from '../../components/HeaderCard.vue'

export default {
  name: 'AppHeader',
  components: { HeaderCard, Upload, Setting },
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
