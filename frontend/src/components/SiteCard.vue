<template>
  <div class="site-card card">
    <div class="site-header">
      <h3 class="site-name">{{ site.name_zh || site.name_en }}</h3>
      <button
        class="visited-btn"
        :class="{ active: site.visit_date }"
        @click="$emit('toggle-visit', site.unique_number)"
        :title="site.visit_date ? '点击取消到访标记' : '标记为已到访'"
      >
        {{ site.visit_date ? '✓' : '☆' }}
      </button>
    </div>

    <div class="site-meta">
      <span class="badge badge-primary">{{ site.country_zh || site.country_en }}</span>
      <span class="badge badge-primary">{{ site.category }}</span>
      <span class="badge badge-primary">{{ site.date_inscribed }}</span>
    </div>

    <p class="site-title">{{ site.name_en }}</p>

    <div class="site-description" v-html="truncate(site.short_description_zh || site.short_description_en, 150)"></div>

    <div class="site-footer">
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
</template>

<script>
import { ref } from 'vue'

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
    const toggleVisit = () => {
      emit('toggle-visit', props.site.unique_number)
    }

    const truncate = (text, length) => {
      if (!text) return ''
      const decoded = new DOMParser().parseFromString(text, 'text/html').documentElement.textContent
      return decoded.length > length ? decoded.substring(0, length) + '...' : decoded
    }

    return {
      toggleVisit,
      truncate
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
}

.site-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 12px;
}

.site-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--dark-text);
  flex: 1;
  line-height: 1.3;
}

.visited-btn {
  width: 36px;
  height: 36px;
  border: 2px solid var(--border-color);
  background: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 18px;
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

.site-description {
  font-size: 13px;
  color: #4a5568;
  line-height: 1.5;
  flex: 1;
  margin-bottom: 12px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
}

.site-description :deep(p) {
  margin: 0;
  padding: 0;
}

.site-footer {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
  font-size: 12px;
  color: #718096;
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
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.2s;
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
