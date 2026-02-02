<template>
  <div class="manage-page">
    <!-- 顶部导航 -->
    <HeaderCard title="遗产管理" subtitle="设置与数据管理">
      <template #stats>
        <el-button @click="showImportDialog = true" type="primary" size="default">
          <el-icon><Upload /></el-icon>
          导入数据
        </el-button>
        <el-button @click="showSettingsDialog = true" size="default">
          <el-icon><Setting /></el-icon>
          显示设置
        </el-button>
      </template>
    </HeaderCard>

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 数据管理区域 -->
        <div class="manage-section">
          <h2>数据管理</h2>
          <div class="manage-cards">
            <div class="manage-card" @click="showImportDialog = true">
              <el-icon class="card-icon"><Upload /></el-icon>
              <div class="card-content">
                <h3>导入数据</h3>
                <p>从 UNESCO 官方 Excel 文件导入世界遗产数据</p>
              </div>
            </div>
            <div class="manage-card" @click="handleRefreshData">
              <el-icon class="card-icon"><Refresh /></el-icon>
              <div class="card-content">
                <h3>刷新缓存</h3>
                <p>清除本地缓存，重新加载数据</p>
              </div>
            </div>
            <div class="manage-card" @click="handleClearCache">
              <el-icon class="card-icon"><Delete /></el-icon>
              <div class="card-content">
                <h3>清除缓存</h3>
                <p>清除所有本地缓存数据</p>
              </div>
            </div>
          </div>
        </div>

        <!-- 显示设置区域 -->
        <div class="manage-section">
          <h2>显示设置</h2>
          <div class="settings-form">
            <el-form :model="displaySettings" label-width="140px">
              <el-form-item label="每页显示数量">
                <el-select v-model="displaySettings.pageSize" @change="saveSettings" style="width: 200px">
                  <el-option :value="12" label="12 个" />
                  <el-option :value="24" label="24 个" />
                  <el-option :value="36" label="36 个" />
                  <el-option :value="48" label="48 个" />
                  <el-option :value="60" label="60 个" />
                </el-select>
              </el-form-item>

              <el-form-item label="简介显示行数">
                <el-slider
                  v-model="displaySettings.descriptionLines"
                  :min="2"
                  :max="6"
                  :step="1"
                  show-stops
                  :marks="lineMarks"
                  @change="saveSettings"
                  style="width: 300px"
                />
              </el-form-item>

              <el-form-item>
                <el-button @click="resetSettings">恢复默认设置</el-button>
              </el-form-item>
            </el-form>
          </div>
        </div>
      </div>
    </main>

    <!-- 导入数据弹窗 -->
    <ImportDialog
      v-model="showImportDialog"
      @imported="onImportComplete"
    />

    <!-- 设置弹窗 -->
    <SettingsDialog
      v-model="showSettingsDialog"
      @settings-change="onSettingsChange"
    />
  </div>
</template>

<script>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload, Setting, Refresh, Delete } from '@element-plus/icons-vue'
import HeaderCard from '../../components/HeaderCard.vue'
import ImportDialog from './dialogs/ImportDialog.vue'
import SettingsDialog, { getDisplaySettings } from './dialogs/SettingsDialog.vue'
import { heritageAPI } from '../../api'

const STORAGE_KEY = 'heritage_display_settings'
const DEFAULT_SETTINGS = {
  pageSize: 12,
  descriptionLines: 3
}

export default {
  name: 'ManagePage',
  components: { HeaderCard, ImportDialog, SettingsDialog, Upload, Setting, Refresh, Delete },
  setup() {
    const showImportDialog = ref(false)
    const showSettingsDialog = ref(false)
    const stats = ref(null)

    // 显示设置
    const displaySettings = reactive(getDisplaySettings())

    const lineMarks = computed(() => ({
      2: '2行',
      3: '3行',
      4: '4行',
      5: '5行',
      6: '6行'
    }))

    const fetchStats = async () => {
      try {
        const res = await heritageAPI.getStats()
        if (res.data.success) {
          stats.value = res.data.data
        }
      } catch (error) {
        console.error('获取统计失败:', error)
      }
    }

    const handleRefreshData = async () => {
      try {
        await ElMessageBox.confirm('确定要刷新缓存并重新加载数据吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        await heritageAPI.refreshData()
        ElMessage.success('缓存已刷新')
        fetchStats()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('刷新失败')
        }
      }
    }

    const handleClearCache = async () => {
      try {
        await ElMessageBox.confirm('确定要清除所有缓存吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        await heritageAPI.clearCache()
        ElMessage.success('缓存已清除')
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('清除失败')
        }
      }
    }

    const saveSettings = () => {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(displaySettings))
        ElMessage.success('设置已保存')
      } catch (e) {
        console.error('保存设置失败:', e)
      }
    }

    const resetSettings = () => {
      Object.assign(displaySettings, DEFAULT_SETTINGS)
      localStorage.setItem(STORAGE_KEY, JSON.stringify(DEFAULT_SETTINGS))
      ElMessage.success('已恢复默认设置')
    }

    const onImportComplete = () => {
      fetchStats()
    }

    const onSettingsChange = (newSettings) => {
      Object.assign(displaySettings, newSettings)
    }

    onMounted(() => {
      fetchStats()
    })

    return {
      showImportDialog,
      showSettingsDialog,
      stats,
      displaySettings,
      lineMarks,
      fetchStats,
      handleRefreshData,
      handleClearCache,
      saveSettings,
      resetSettings,
      onImportComplete,
      onSettingsChange
    }
  }
}
</script>

<style scoped>
.manage-page {
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 60px);
}

.page-main {
  padding-bottom: 40px;
}

.container {
  background: transparent;
  padding: 0;
  max-width: 100%;
}

.manage-section {
  margin-bottom: 32px;
}

.manage-section h2 {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 1px solid #e2e8f0;
}

.manage-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.manage-card {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  cursor: pointer;
  transition: all 0.3s ease;
}

.manage-card:hover {
  background: #f1f5f9;
  border-color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-icon {
  font-size: 32px;
  color: var(--primary-color);
}

.card-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 4px 0;
}

.card-content p {
  font-size: 14px;
  color: #64748b;
  margin: 0;
}

.settings-form {
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 16px;
}

.stat-card {
  padding: 20px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 12px;
  text-align: center;
  color: white;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  line-height: 1.2;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
  margin-top: 4px;
}
</style>
