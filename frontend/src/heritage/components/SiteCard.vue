<template>
  <div class="site-card card" :class="{ expanded: isExpanded }">
    <!-- 固定头部 -->
    <div class="site-header">
      <h3 class="site-name">{{ site.name_zh || site.name_en }}</h3>
      <div class="header-actions">
        <button
          class="toggle-expand-btn"
          v-if="shouldShowExpandBtn"
          @click="isExpanded = !isExpanded"
        >
          {{ isExpanded ? '收起' : '展开' }}
        </button>
        <button
          class="visited-btn"
          :class="{ active: site.visit_date }"
          @click="$emit('toggle-visit', site.unique_number)"
          :title="site.visit_date ? '点击取消到访标记' : '标记为已到访'"
        >
          {{ site.visit_date ? '✓' : '☆' }}
        </button>
      </div>
    </div>

    <div class="site-meta">
      <span class="badge badge-primary">{{ site.country_zh }}</span>
      <span class="badge badge-primary">{{ site.category }}</span>
      <span class="badge badge-primary">{{ site.date_inscribed }}</span>
    </div>

    <p class="site-title">{{ site.name_en }}</p>

    <!-- 可滚动内容区 -->
    <div class="site-content" :class="{ expanded: isExpanded }">
      <div class="site-description" v-html="isExpanded ? fullDescription : displayDescription"></div>

      <!-- 展开时显示的底部信息 -->
      <div class="site-footer" v-if="isExpanded">
        <div v-if="site.visit_date" class="visit-row">
          <span class="visit-date">
            <span class="check-icon">✓</span> 访问日期: {{ site.visit_date }}
          </span>
          <button class="unvisit-btn" @click="$emit('toggle-visit', site.unique_number)" title="取消到访标记">
            取消标记
          </button>
        </div>
        <div v-else class="unvisited-row">
          <small>尚未到访</small>
        </div>
        <small v-if="site.area_hectares">
          📐 面积: {{ site.area_hectares.toFixed(2) }} 公顷
        </small>
        <small v-if="site.criteria_txt">
          📋 标准: {{ site.criteria_txt }}
        </small>
      </div>
    </div>

    <!-- 收起时显示的底部信息 -->
    <div class="site-footer collapsed-footer" v-if="!isExpanded">
      <div v-if="site.visit_date" class="visit-row">
        <span class="visit-date">
          <span class="check-icon">✓</span> {{ site.visit_date }}
        </span>
        <button class="unvisit-btn" @click="$emit('toggle-visit', site.unique_number)" title="取消到访标记">
          取消
        </button>
      </div>
      <div v-else class="unvisited-row">
        <small>尚未到访</small>
      </div>
      <small v-if="site.area_hectares">{{ site.area_hectares.toFixed(2) }}公顷</small>
      <small v-if="site.criteria_txt">{{ site.criteria_txt }}</small>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

export default {
  name: 'SiteCard',
  props: {
    site: {
      type: Object,
      required: true
    }
  },
  emits: ['toggle-visit'],
  setup(props, { emit }) {
    const isExpanded = ref(false)
    const MAX_PREVIEW_LENGTH = 150

    const shouldShowExpandBtn = computed(() => {
      const text = props.site.short_description_zh || props.site.short_description_en || ''
      return text.length > MAX_PREVIEW_LENGTH
    })

    const displayDescription = computed(() => {
      const text = props.site.short_description_zh || props.site.short_description_en || ''
      const decoded = new DOMParser().parseFromString(text, 'text/html').documentElement.textContent
      if (decoded.length <= MAX_PREVIEW_LENGTH) {
        return decoded
      }
      return decoded.substring(0, MAX_PREVIEW_LENGTH) + '...'
    })

    const fullDescription = computed(() => {
      const text = props.site.short_description_zh || props.site.short_description_en || ''
      return new DOMParser().parseFromString(text, 'text/html').documentElement.textContent
    })

    const toggleVisit = () => {
      emit('toggle-visit', props.site.unique_number)
    }

    return {
      isExpanded,
      shouldShowExpandBtn,
      displayDescription,
      fullDescription,
      toggleVisit
    }
  }
}
</script>

<style scoped>
.site-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  position: relative;
  overflow: hidden;
}

/* 展开状态 */
.site-card.expanded {
  overflow: visible;
}

.site-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 12px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.site-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--dark-text);
  flex: 1;
  line-height: 1.3;
}

.visited-btn {
  width: 32px;
  height: 32px;
  border: 2px solid var(--border-color);
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 16px;
  transition: all 0.3s ease;
  flex-shrink: 0;
}

.visited-btn:hover {
  border-color: var(--primary-color);
  transform: scale(1.1);
}

.visited-btn.active {
  background: var(--success-color);
  border-color: var(--success-color);
  color: white;
}

.toggle-expand-btn {
  background: var(--primary-color);
  color: white;
  border: none;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.toggle-expand-btn:hover {
  opacity: 0.9;
}

.site-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.site-title {
  font-size: 13px;
  color: #718096;
  margin-bottom: 10px;
  font-weight: 500;
}

/* 可滚动内容区 */
.site-content {
  flex: 1;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
}

.site-content.expanded {
  display: block;
  overflow-y: auto;
  max-height: 200px;
}

/* 自定义滚动条样式 - 仅展开状态 */
.site-content.expanded::-webkit-scrollbar {
  width: 4px;
}

.site-content.expanded::-webkit-scrollbar-track {
  background: transparent;
}

.site-content.expanded::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 2px;
}

.site-content.expanded::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.site-description {
  font-size: 13px;
  color: #4a5568;
  line-height: 1.6;
}

.site-description :deep(p) {
  margin: 0;
  padding: 0;
}

.site-footer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
  font-size: 12px;
  color: #718096;
}

.collapsed-footer {
  margin-top: auto;
}

.visit-date {
  color: var(--success-color);
  font-weight: 500;
}

.visit-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.check-icon {
  margin-right: 4px;
}

.unvisit-btn {
  background: none;
  border: none;
  color: #dc3545;
  font-size: 12px;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 4px;
}

.unvisit-btn:hover {
  background: #dc3545;
  color: white;
}

.unvisited-row {
  color: #a0aec0;
  font-style: italic;
}
</style>
