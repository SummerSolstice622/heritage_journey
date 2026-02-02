<template>
  <header class="header-card">
    <div class="header-content">
      <!-- 左侧标题区 -->
      <div class="header-title">
        <h1><slot name="title">{{ title }}</slot></h1>
        <slot name="subtitle">
          <p class="header-subtitle" v-if="subtitle">{{ subtitle }}</p>
        </slot>
      </div>
      <!-- 右侧统计区 -->
      <div class="header-stats" v-if="$slots.stats">
        <slot name="stats"></slot>
      </div>
    </div>
  </header>
</template>

<script>
export default {
  name: 'HeaderCard',
  props: {
    title: { type: String, default: '' },
    subtitle: { type: String, default: '' }
  }
}
</script>

<style scoped>
.header-card {
  background: transparent;
  padding: 0 0 16px 0;
  margin-bottom: 16px;
  width: 100%;
  max-width: none;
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
</style>
