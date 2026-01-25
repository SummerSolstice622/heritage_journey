<template>
  <el-dialog v-model="visible" title="导入世界遗产数据" width="700px" destroy-on-close>
    <div v-loading="analyzing || importing" :element-loading-text="analyzing ? '正在分析文件...' : '正在导入...'" style="min-height: 300px;">
      <!-- 步骤1：上传文件 -->
      <div v-if="importStep === 1">
        <el-alert type="info" :closable="false" show-icon style="margin-bottom: 16px;">
          <template #title>
            Excel 下载：
            <el-link href="https://whc.unesco.org/en/list/xlsx/" target="_blank" type="primary">
              https://whc.unesco.org/en/list/xlsx/
            </el-link>
          </template>
        </el-alert>

        <!-- 导入模式选择 -->
        <div class="import-mode-section">
          <span class="mode-label">导入模式：</span>
          <el-radio-group v-model="importMode">
            <el-radio-button value="full">
              <el-tooltip content="以 Excel 为准，会删除 Excel 中不存在的记录" placement="top">
                <span>完全同步</span>
              </el-tooltip>
            </el-radio-button>
            <el-radio-button value="incremental">
              <el-tooltip content="只新增和更新，不删除现有记录" placement="top">
                <span>仅新增更新</span>
              </el-tooltip>
            </el-radio-button>
          </el-radio-group>
        </div>

        <el-upload
          drag
          accept=".xlsx"
          :auto-upload="false"
          :on-change="handleFileChange"
          :limit="1"
          :disabled="analyzing"
        >
          <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
          <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
          <template #tip>
            <div class="el-upload__tip">支持 .xlsx 格式，建议上传最新的 UNESCO 世界遗产列表</div>
          </template>
        </el-upload>
      </div>

      <!-- 步骤2：显示差异摘要 -->
      <div v-else-if="importStep === 2">
        <el-alert :type="importMode === 'full' ? 'warning' : 'info'" :closable="false" show-icon style="margin-bottom: 16px;">
          <template #title>
            <span v-if="importMode === 'full'">完全同步模式：将新增、更新、删除以下遗产</span>
            <span v-else>仅新增更新模式：将新增和更新以下遗产（不删除）</span>
          </template>
        </el-alert>

        <!-- 统计摘要 -->
        <el-row :gutter="16" style="margin-bottom: 20px;">
          <el-col :span="8">
            <el-statistic title="将新增" :value="importSummary.to_add" />
          </el-col>
          <el-col :span="8">
            <el-statistic title="将更新" :value="importSummary.to_update" />
          </el-col>
          <el-col :span="8">
            <el-statistic 
              title="将删除" 
              :value="importMode === 'full' ? importSummary.to_delete : 0"
              :class="{ 'disabled-stat': importMode === 'incremental' }"
            />
          </el-col>
        </el-row>

        <!-- 详细变更列表 -->
        <el-collapse v-model="activeCollapse">
          <el-collapse-item title="新增遗产（点击展开）" name="add" v-if="importAdditions.length">
            <el-table :data="importAdditions" max-height="200" size="small">
              <el-table-column prop="unique_number" label="编号" width="80" />
              <el-table-column prop="name_zh" label="中文名" />
              <el-table-column prop="name_en" label="英文名" />
            </el-table>
          </el-collapse-item>

          <el-collapse-item title="将更新的遗产（点击展开）" name="update" v-if="importUpdates.length">
            <el-table :data="importUpdates" max-height="200" size="small">
              <el-table-column prop="unique_number" label="编号" width="80" />
              <el-table-column prop="name_zh" label="名称" />
              <el-table-column prop="changed_fields" label="变更字段">
                <template #default="{ row }">
                  <el-tag v-for="field in row.changed_fields" :key="field" size="small" type="info">
                    {{ field }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-collapse-item>

          <el-collapse-item 
            title="将删除的遗产（点击展开）" 
            name="delete" 
            v-if="importDeletions.length && importMode === 'full'"
          >
            <el-table :data="importDeletions" max-height="200" size="small">
              <el-table-column prop="unique_number" label="编号" width="80" />
              <el-table-column prop="name_zh" label="中文名" />
              <el-table-column prop="name_en" label="英文名" />
            </el-table>
          </el-collapse-item>
        </el-collapse>
      </div>

      <!-- 步骤3：导入结果 -->
      <div v-else-if="importStep === 3">
        <el-result :icon="importResult.success ? 'success' : 'error'" :title="importResult.success ? '导入成功' : '导入失败'" :sub-title="importResult.message">
          <template #extra>
            <el-button type="primary" @click="close">完成</el-button>
          </template>
        </el-result>
      </div>
    </div>

    <template #footer>
      <el-button @click="cancelImport" v-if="importStep === 2" :disabled="importing">取消</el-button>
      <el-button type="primary" @click="confirmImport" v-if="importStep === 2 && totalChanges > 0">
        确认导入 ({{ totalChanges }} 项变更)
      </el-button>
    </template>
  </el-dialog>
</template>

<script>
import { ref, reactive, watch, computed } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { useImport } from '../../composables/useImport'

export default {
  name: 'ImportDialog',
  components: { UploadFilled },
  props: {
    modelValue: { type: Boolean, default: false }
  },
  emits: ['update:modelValue', 'imported'],
  setup(props, { emit }) {
    const visible = ref(false)
    const importStep = ref(1)
    const importFile = ref(null)
    const importMode = ref('full')  // 'full' | 'incremental'
    const importSummary = ref({ to_add: 0, to_update: 0, to_delete: 0 })
    const importAdditions = ref([])
    const importUpdates = ref([])
    const importDeletions = ref([])
    const importResult = ref({ success: false, message: '' })
    const activeCollapse = ref(['add', 'update', 'delete'])

    const { analyzing, importing, analyze, confirm } = useImport()

    // 计算总变更数
    const totalChanges = computed(() => {
      const add = importSummary.value.to_add
      const update = importSummary.value.to_update
      const del = importMode.value === 'full' ? importSummary.value.to_delete : 0
      return add + update + del
    })

    // 同步 visible 与 modelValue
    watch(() => props.modelValue, (val) => {
      visible.value = val
      if (!val) {
        resetState()
      }
    })

    watch(() => visible.value, (val) => {
      emit('update:modelValue', val)
    })

    const resetState = () => {
      importStep.value = 1
      importFile.value = null
      importMode.value = 'full'
      importSummary.value = { to_add: 0, to_update: 0, to_delete: 0 }
      importAdditions.value = []
      importUpdates.value = []
      importDeletions.value = []
      importing.value = false
      importResult.value = { success: false, message: '' }
    }

    const handleFileChange = (file) => {
      importFile.value = file.raw
      analyzeFile()
    }

    const analyzeFile = async () => {
      if (!importFile.value) return

      try {
        const response = await analyze(importFile.value, importMode.value)
        if (response.data.success) {
          importSummary.value = response.data.data.summary
          importAdditions.value = response.data.data.additions
          importUpdates.value = response.data.data.updates
          importDeletions.value = response.data.data.deletions

          // 如果没有变更，直接显示结果页面
          if (totalChanges.value === 0) {
            importResult.value = {
              success: true,
              message: '数据已是最新，无需任何变更'
            }
            importStep.value = 3
          } else {
            importStep.value = 2
          }
        }
      } catch (error) {
        console.error('分析文件失败:', error)
        importResult.value = {
          success: false,
          message: error.response?.data?.error || '分析文件失败，请重试'
        }
        importStep.value = 3
      }
    }

    const confirmImport = async () => {
      if (!importFile.value) return

      try {
        const changes = {
          add_unique_numbers: importAdditions.value.map(a => a.unique_number),
          update_unique_numbers: importUpdates.value.map(u => u.unique_number),
          // 增量模式不删除
          delete_unique_numbers: importMode.value === 'full' 
            ? importDeletions.value.map(d => d.unique_number) 
            : []
        }

        const response = await confirm(importFile.value, changes)
        if (response.data.success) {
          importResult.value = {
            success: true,
            message: response.data.data.message
          }
          importStep.value = 3
          emit('imported')
        }
      } catch (error) {
        importResult.value = {
          success: false,
          message: error.response?.data?.error || '导入失败，请重试'
        }
        importStep.value = 3
      }
    }

    const cancelImport = () => {
      resetState()
      visible.value = false
    }

    const close = () => {
      resetState()
      visible.value = false
    }

    return {
      visible,
      importStep,
      importMode,
      importSummary,
      importAdditions,
      importUpdates,
      importDeletions,
      importing,
      analyzing,
      importResult,
      activeCollapse,
      totalChanges,
      handleFileChange,
      analyzeFile,
      confirmImport,
      cancelImport,
      close
    }
  }
}
</script>

<style scoped>
.import-mode-section {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.mode-label {
  font-weight: 500;
  color: #606266;
}

.disabled-stat {
  opacity: 0.4;
}
</style>
