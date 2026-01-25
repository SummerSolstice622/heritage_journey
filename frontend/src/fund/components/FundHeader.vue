<template>
  <header class="fund-header">
    <div class="header-content">
      <div class="header-title">
        <h1>{{ pageTitle }}</h1>
        <p class="header-subtitle">{{ pageSubtitle }}</p>
      </div>
      <div class="header-stats" v-if="stats">
        <div class="stat-item main">
          <span class="stat-value">{{ stats.total || 0 }}</span>
          <span class="stat-label">只基金</span>
        </div>
        <div class="stat-divider"></div>
        <div class="stat-item" v-if="stats.by_type && !pageType">
          <span class="stat-value">{{ stats.by_type['场内'] || 0 }}</span>
          <span class="stat-label">场内</span>
        </div>
        <div class="stat-item" v-if="stats.by_type && !pageType">
          <span class="stat-value">{{ stats.by_type['场外'] || 0 }}</span>
          <span class="stat-label">场外</span>
        </div>
        <div class="stat-item" v-if="stats.by_type && !pageType">
          <span class="stat-value">{{ stats.by_type['LOF'] || 0 }}</span>
          <span class="stat-label">LOF</span>
        </div>
      </div>
    </div>
  </header>
</template>

<script>
import { computed } from 'vue'

export default {
  name: 'FundHeader',
  props: {
    stats: { type: Object, default: null },
    pageType: { type: String, default: '' }
  },
  setup(props) {
    const pageTitle = computed(() => {
      if (props.pageType === 'exchange') return '场内基金'
      if (props.pageType === 'otc') return '场外基金'
      return '基金净值查询'
    })

    const pageSubtitle = computed(() => {
      if (props.pageType === 'exchange') return 'LOF / ETF 联接基金'
      if (props.pageType === 'otc') return '普通场外 QDII 指数基金'
      return 'QDII 指数基金行情'
    })

    return { pageTitle, pageSubtitle }
  }
}
</script>

<style scoped>
.fund-header {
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
