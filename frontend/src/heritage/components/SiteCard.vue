<template>
  <div class="site-card-wrapper" :class="{ expanded: isExpanded }" :data-site-id="site.unique_number">
    <div class="site-card card">
      <!-- 固定头部 -->
      <div class="site-header">
        <h3 class="site-name">{{ site.name_zh || site.name_en }}</h3>
        <div class="header-actions">
          <button
            class="toggle-expand-btn"
            v-if="shouldShowExpandBtn"
            @click="toggleExpand"
          >
            {{ isExpanded ? '收起' : '展开' }}
          </button>
          <button
            class="visited-btn"
            :class="{ active: site.visit_date }"
            @click="$emit('toggle-visit', site)"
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
        <span v-if="site.is_transboundary" class="badge badge-info">跨国</span>
        <span v-if="site.danger" class="badge badge-danger">濒危</span>
      </div>

      <p class="site-title">{{ site.name_en }}</p>

      <!-- 收起时的简介 -->
      <div class="site-content" v-if="!isExpanded">
        <div 
          class="site-description" 
          ref="descriptionRef"
          :style="{ '-webkit-line-clamp': descriptionLines }"
        >{{ displayDescription }}</div>
      </div>

      <!-- 收起时显示的底部信息 -->
      <div class="site-footer collapsed-footer" v-if="!isExpanded">
        <div class="footer-left">
          <div class="footer-info-row">
            <span v-if="site.visit_date" class="visit-date clickable" @click="$emit('edit-visit-date', site)">
              <span class="check-icon">✓</span> {{ site.visit_date }}
            </span>
            <small v-else class="unvisited-text">尚未到访</small>
            <small v-if="site.area_hectares" class="area-text">{{ site.area_hectares.toFixed(2) }}公顷</small>
            <small v-if="site.criteria_txt" class="criteria-text">{{ site.criteria_txt }}</small>
          </div>
        </div>
        <button class="ai-btn-mini" @click="showLLMDialog = true" title="AI 了解更多">
          🤖
        </button>
      </div>
    </div>

    <!-- 展开时的悬浮框 -->
    <Teleport to="body">
      <div v-if="isExpanded" class="site-popup-overlay" @click="closePopup">
        <div class="site-popup" @click.stop>
          <div class="popup-header">
            <h3>{{ site.name_zh || site.name_en }}</h3>
            <div class="header-right-actions">
              <button class="ai-info-btn" @click="showLLMDialog = true">
                <span class="ai-icon">🤖</span>
              </button>
              <button
                class="popup-visit-btn"
                :class="{ active: site.visit_date }"
                @click="$emit('toggle-visit', site)"
                :title="site.visit_date ? '点击取消到访标记' : '标记为已到访'"
              >
                {{ site.visit_date ? '✓' : '☆' }}
              </button>
              <button class="close-btn" @click="closePopup">✕</button>
            </div>
          </div>
          <div class="popup-meta">
            <span class="badge badge-primary">{{ site.country_zh }}</span>
            <span class="badge badge-primary">{{ categoryName }}</span>
            <span class="badge badge-primary">{{ site.date_inscribed }}年列入</span>
            <span v-if="site.danger" class="badge badge-danger">濒危</span>
            <span v-if="site.is_transboundary" class="badge badge-info">跨国</span>
          </div>
          <p class="popup-title">{{ site.name_en }}</p>
          <div class="popup-content">
            <div class="popup-description">{{ fullDescription }}</div>
          </div>
          <div class="popup-footer">
            <div class="popup-actions-row">
              <span v-if="site.visit_date" class="visit-date clickable" @click="$emit('edit-visit-date', site)">
                <span class="check-icon">✓</span> {{ site.visit_date }}
              </span>
              <small v-else class="unvisited-text">尚未到访</small>
              <span v-if="site.area_hectares">📐 {{ site.area_hectares.toFixed(2) }} 公顷</span>
              <span v-if="site.criteria_txt">📋 {{ site.criteria_txt }}</span>
              <span v-if="site.longitude && site.latitude">
                📍 {{ site.latitude.toFixed(4) }}, {{ site.longitude.toFixed(4) }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
    
    <!-- LLM 对话框 -->
    <LLMDialog
      v-model="showLLMDialog"
      :site-name="site.name_zh || site.name_en"
      :country="site.country_zh"
    />
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick, inject } from 'vue'
import LLMDialog from './dialogs/LLMDialog.vue'

export default {
  name: 'SiteCard',
  components: { LLMDialog },
  props: {
    site: {
      type: Object,
      required: true
    },
    descriptionLines: {
      type: Number,
      default: 3
    }
  },
  emits: ['toggle-visit', 'edit-visit-date'],
  setup(props, { emit }) {
    const isExpanded = ref(false)
    const descriptionRef = ref(null)
    const isOverflowing = ref(false)
    const showLLMDialog = ref(false)
    
    // 中文字符按 2 个计算长度，英文按 1 个计算
    const getTextLength = (text) => {
      let length = 0
      for (const char of text) {
        // 中文字符范围
        if (char.charCodeAt(0) > 127) {
          length += 2
        } else {
          length += 1
        }
      }
      return length
    }
    
    // 根据行数计算最大字符数（中文约 25 字/行，英文约 50 字/行）
    const MAX_PREVIEW_LENGTH = computed(() => props.descriptionLines * 50)

    const shouldShowExpandBtn = computed(() => {
      const text = props.site.short_description_zh || props.site.short_description_en || ''
      const decoded = new DOMParser().parseFromString(text, 'text/html').documentElement.textContent
      // 使用加权长度判断
      return getTextLength(decoded) > MAX_PREVIEW_LENGTH.value || isOverflowing.value
    })

    const displayDescription = computed(() => {
      const text = props.site.short_description_zh || props.site.short_description_en || ''
      const decoded = new DOMParser().parseFromString(text, 'text/html').documentElement.textContent
      return decoded
    })

    const fullDescription = computed(() => {
      const text = props.site.short_description_zh || props.site.short_description_en || ''
      return new DOMParser().parseFromString(text, 'text/html').documentElement.textContent
    })

    const categoryName = computed(() => {
      const map = { 'C': '文化遗产', 'N': '自然遗产', 'M': '混合遗产' }
      return map[props.site.category] || props.site.category
    })

    // 在挂载后检查是否溢出
    onMounted(() => {
      nextTick(() => {
        checkOverflow()
      })
    })

    const checkOverflow = () => {
      const el = document.querySelector(`[data-site-id="${props.site.unique_number}"] .site-description`)
      if (el) {
        isOverflowing.value = el.scrollHeight > el.clientHeight
      }
    }

    const toggleExpand = () => {
      isExpanded.value = !isExpanded.value
      if (isExpanded.value) {
        // 禁止背景滚动
        document.body.style.overflow = 'hidden'
      } else {
        document.body.style.overflow = ''
      }
    }

    const closePopup = () => {
      isExpanded.value = false
      document.body.style.overflow = ''
    }

    const toggleVisit = () => {
      emit('toggle-visit', props.site.unique_number)
    }

    return {
      isExpanded,
      descriptionRef,
      shouldShowExpandBtn,
      displayDescription,
      fullDescription,
      categoryName,
      toggleExpand,
      closePopup,
      toggleVisit,
      showLLMDialog
    }
  }
}
</script>

<style scoped>
.site-card-wrapper {
  height: 100%;
}

.site-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  position: relative;
  overflow: hidden;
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

.site-content {
  flex: 1;
  overflow: hidden;
}

.site-description {
  font-size: 13px;
  color: #4a5568;
  line-height: 1.6;
  overflow: hidden;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  /* 默认 3 行，通过 style 动态覆盖 */
  -webkit-line-clamp: 3;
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
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.footer-left {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8px;
  flex: 1;
}

.footer-info-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  flex: 1;
}

.footer-info-row small {
  white-space: nowrap;
}

.visit-date,
.unvisited-text,
.area-text,
.criteria-text {
  font-size: 12px;
}

.unvisited-text {
  color: #a0aec0;
  font-style: italic;
}

.area-text,
.criteria-text {
  color: #718096;
}

.ai-btn-mini {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border: none;
  border-radius: 6px;
  padding: 4px 8px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  flex-shrink: 0;
}

.ai-btn-mini:hover {
  transform: scale(1.1);
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.visit-date {
  color: var(--success-color);
  font-weight: 500;
}

.visit-date.clickable {
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 4px;
  transition: all 0.2s;
}

.visit-date.clickable:hover {
  background: rgba(16, 185, 129, 0.1);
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
  white-space: nowrap;
}

.unvisit-btn:hover {
  background: #dc3545;
  color: white;
}

/* ========== 悬浮弹窗样式 ========== */
.site-popup-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.site-popup {
  background: white;
  border-radius: 16px;
  max-width: 600px;
  width: 100%;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: popup-in 0.2s ease-out;
}

@keyframes popup-in {
  from {
    opacity: 0;
    transform: scale(0.95);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.popup-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
}

.popup-header h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--dark-text);
  margin: 0;
  flex: 1;
  line-height: 1.3;
}

.header-right-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.popup-visit-btn {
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
}

.popup-visit-btn:hover {
  border-color: var(--primary-color);
  transform: scale(1.1);
}

.popup-visit-btn.active {
  background: var(--success-color);
  border-color: var(--success-color);
  color: white;
}

.header-right-actions .ai-info-btn {
  width: 36px;
  height: 36px;
  padding: 0;
  border-radius: 50%;
  border: 2px solid var(--border-color);
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
}

.header-right-actions .ai-info-btn:hover {
  border-color: #6366f1;
  background: rgba(99, 102, 241, 0.05);
}

.header-right-actions .ai-icon {
  font-size: 18px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 20px;
  color: #718096;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.2s;
}

.close-btn:hover {
  background: #f0f0f0;
  color: #333;
}

.popup-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 16px 24px;
  border-bottom: 1px solid var(--border-color);
}

.popup-meta .badge-danger {
  background: #dc3545;
  color: white;
}

.popup-meta .badge-info {
  background: #17a2b8;
  color: white;
}

.popup-title {
  font-size: 14px;
  color: #718096;
  margin: 0;
  padding: 12px 24px;
  font-style: italic;
}

.popup-content {
  flex: 1;
  overflow-y: auto;
  padding: 0 24px 16px;
}

.popup-description {
  font-size: 15px;
  color: #4a5568;
  line-height: 1.8;
}

.popup-footer {
  padding: 16px 24px;
  border-top: 1px solid var(--border-color);
  background: #f8f9fa;
  border-radius: 0 0 16px 16px;
}

.popup-actions-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  font-size: 13px;
}

.popup-actions-row .visit-date,
.popup-actions-row .unvisited-text,
.popup-actions-row .visit-info {
  font-size: 13px;
}

.popup-actions-row .visit-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.popup-footer .visit-row {
  margin-bottom: 12px;
}

.popup-actions {
  margin: 12px 0;
}

.ai-info-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: transparent;
  color: #6366f1;
  border: 1px solid #d1d5db;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 400;
  transition: all 0.2s;
}

.ai-info-btn:hover {
  border-color: #6366f1;
  background: rgba(99, 102, 241, 0.05);
}

.ai-icon {
  font-size: 16px;
}

.popup-details {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 13px;
  color: #718096;
}

.mark-visit-btn {
  background: transparent;
  color: var(--success-color);
  border: 1px solid #d1d5db;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 400;
  transition: all 0.2s;
}

.mark-visit-btn:hover {
  border-color: var(--success-color);
  background: rgba(16, 185, 129, 0.05);
}
</style>
