<template>
  <el-dialog
    v-model="visible"
    :title="`基金介绍：${fundName}`"
    width="600px"
    :close-on-click-modal="false"
    @close="handleClose"
  >
    <div class="llm-content">
      <div v-if="loading && !content" class="loading-container">
        <el-icon class="loading-icon"><Loading /></el-icon>
        <span>正在获取信息...</span>
      </div>
      
      <div v-else class="content-container">
        <div class="markdown-content" v-html="renderedContent"></div>
        <span v-if="loading" class="typing-cursor">|</span>
      </div>
    </div>
    
    <template #footer>
      <el-button @click="visible = false">关闭</el-button>
      <el-button type="primary" @click="refresh" :loading="loading">
        <el-icon><Refresh /></el-icon>
        重新获取
      </el-button>
    </template>
  </el-dialog>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { Loading, Refresh } from '@element-plus/icons-vue'

export default {
  name: 'FundLLMDialog',
  components: { Loading, Refresh },
  props: {
    modelValue: { type: Boolean, default: false },
    fundCode: { type: String, required: true },
    fundName: { type: String, required: true }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const content = ref('')
    const loading = ref(false)
    
    const visible = computed({
      get: () => props.modelValue,
      set: (val) => emit('update:modelValue', val)
    })
    
    // 简单的 Markdown 渲染
    const renderedContent = computed(() => {
      let html = content.value
      // 标题
      html = html.replace(/^### (.+)$/gm, '<h4>$1</h4>')
      html = html.replace(/^## (.+)$/gm, '<h3>$1</h3>')
      html = html.replace(/^# (.+)$/gm, '<h2>$1</h2>')
      // 粗体
      html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      // 列表
      html = html.replace(/^- (.+)$/gm, '<li>$1</li>')
      html = html.replace(/^(\d+)\. (.+)$/gm, '<li>$2</li>')
      // 包裹列表
      html = html.replace(/(<li>.+<\/li>\n?)+/g, '<ul>$&</ul>')
      // 单个换行转为 <br>，双换行转为段落
      html = html.replace(/\n\n+/g, '</p><p>')
      html = html.replace(/\n/g, '<br>')
      html = `<p>${html}</p>`
      html = html.replace(/<p><\/p>/g, '')
      html = html.replace(/<p><br>/g, '<p>')
      html = html.replace(/<br><\/p>/g, '</p>')
      return html
    })
    
    const fetchInfo = async () => {
      if (!props.fundCode || !props.fundName) return
      
      loading.value = true
      content.value = ''
      
      try {
        const response = await fetch('/llm/fund/chat/stream', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            code: props.fundCode,
            name: props.fundName
          })
        })
        
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          
          const chunk = decoder.decode(value)
          const lines = chunk.split('\n')
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6)
              if (data === '[DONE]') {
                loading.value = false
                return
              }
              content.value += data
            }
          }
        }
      } catch (error) {
        console.error('LLM 请求失败:', error)
        content.value = '获取信息失败，请稍后重试。'
      } finally {
        loading.value = false
      }
    }
    
    const refresh = () => {
      fetchInfo()
    }
    
    const handleClose = () => {
      // 关闭时不清空内容，下次打开时刷新
    }
    
    // 打开时自动获取
    watch(() => props.modelValue, (val) => {
      if (val && !content.value) {
        fetchInfo()
      }
    })
    
    return {
      visible,
      content,
      loading,
      renderedContent,
      refresh,
      handleClose
    }
  }
}
</script>

<style scoped>
.llm-content {
  min-height: 200px;
  max-height: 500px;
  overflow-y: auto;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #909399;
}

.loading-icon {
  font-size: 32px;
  margin-bottom: 12px;
  animation: rotating 1.5s linear infinite;
}

@keyframes rotating {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.content-container {
  padding: 12px;
  line-height: 1.8;
  font-size: 14px;
}

.markdown-content {
  color: #303133;
}

.markdown-content :deep(h2) {
  font-size: 18px;
  margin: 16px 0 8px 0;
  color: #409eff;
}

.markdown-content :deep(h3) {
  font-size: 16px;
  margin: 14px 0 6px 0;
  color: #409eff;
}

.markdown-content :deep(h4) {
  font-size: 15px;
  margin: 12px 0 6px 0;
  color: #606266;
}

.markdown-content :deep(p) {
  margin: 8px 0;
}

.markdown-content :deep(ul) {
  padding-left: 20px;
  margin: 8px 0;
}

.markdown-content :deep(li) {
  margin: 4px 0;
}

.markdown-content :deep(strong) {
  color: #303133;
}

.typing-cursor {
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}
</style>
