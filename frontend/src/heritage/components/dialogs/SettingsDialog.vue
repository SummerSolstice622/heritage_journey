<template>
  <el-dialog v-model="visible" title="显示设置" width="400px" destroy-on-close>
    <el-form :model="settings" label-width="140px">
      <el-form-item label="每页显示数量">
        <el-select v-model="settings.pageSize" style="width: 100%">
          <el-option :value="12" label="12 个" />
          <el-option :value="24" label="24 个" />
          <el-option :value="36" label="36 个" />
          <el-option :value="48" label="48 个" />
          <el-option :value="60" label="60 个" />
        </el-select>
      </el-form-item>
      
      <el-form-item label="简介显示行数">
        <el-slider 
          v-model="settings.descriptionLines" 
          :min="2" 
          :max="6" 
          :step="1"
          show-stops
          :marks="lineMarks"
        />
      </el-form-item>

      <el-form-item label="预览">
        <div class="preview-card">
          <div class="preview-title">示例遗产名称</div>
          <div 
            class="preview-description" 
            :style="{ '-webkit-line-clamp': settings.descriptionLines }"
          >
            这是一段示例简介文字，用于展示不同行数设置下的显示效果。世界遗产是联合国教科文组织认定的具有突出普遍价值的文化和自然遗产，包括文化遗产、自然遗产和混合遗产三种类型。
          </div>
        </div>
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="resetSettings">恢复默认</el-button>
      <el-button type="primary" @click="saveSettings">保存设置</el-button>
    </template>
  </el-dialog>
</template>

<script>
import { ref, reactive, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'

const STORAGE_KEY = 'heritage_display_settings'

const DEFAULT_SETTINGS = {
  pageSize: 12,
  descriptionLines: 3
}

export default {
  name: 'SettingsDialog',
  props: {
    modelValue: { type: Boolean, default: false }
  },
  emits: ['update:modelValue', 'settings-change'],
  setup(props, { emit }) {
    const visible = ref(false)
    
    // 从 localStorage 加载设置
    const loadSettings = () => {
      try {
        const saved = localStorage.getItem(STORAGE_KEY)
        if (saved) {
          return { ...DEFAULT_SETTINGS, ...JSON.parse(saved) }
        }
      } catch (e) {
        console.error('Failed to load settings:', e)
      }
      return { ...DEFAULT_SETTINGS }
    }

    const settings = reactive(loadSettings())

    const lineMarks = computed(() => ({
      2: '2行',
      3: '3行',
      4: '4行',
      5: '5行',
      6: '6行'
    }))

    // 同步 visible 与 modelValue
    watch(() => props.modelValue, (val) => {
      visible.value = val
    })

    watch(() => visible.value, (val) => {
      emit('update:modelValue', val)
    })

    const saveSettings = () => {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(settings))
        emit('settings-change', { ...settings })
        ElMessage.success('设置已保存')
        visible.value = false
      } catch (e) {
        ElMessage.error('保存设置失败')
      }
    }

    const resetSettings = () => {
      Object.assign(settings, DEFAULT_SETTINGS)
    }

    return {
      visible,
      settings,
      lineMarks,
      saveSettings,
      resetSettings
    }
  }
}

// 导出获取设置的工具函数
export function getDisplaySettings() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      return { ...DEFAULT_SETTINGS, ...JSON.parse(saved) }
    }
  } catch (e) {
    console.error('Failed to load settings:', e)
  }
  return { ...DEFAULT_SETTINGS }
}
</script>

<style scoped>
.preview-card {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 12px;
  width: 100%;
}

.preview-title {
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 8px;
  color: #303133;
}

.preview-description {
  font-size: 12px;
  color: #606266;
  line-height: 1.6;
  overflow: hidden;
  display: -webkit-box;
  -webkit-box-orient: vertical;
}
</style>
