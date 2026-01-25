<template>
  <div class="filter-bar">
    <div class="filter-row">
      <el-select v-model="localFilters.country" @change="onCountryChange" placeholder="国家" clearable filterable style="width: 130px">
        <el-option
          v-for="country in countries"
          :key="country.country_zh"
          :label="country.country_zh"
          :value="country.country_zh"
        />
      </el-select>
      <el-select v-model="localFilters.category" @change="onCategoryChange" placeholder="类别" clearable style="width: 130px">
        <el-option label="全部" value="" />
        <el-option
          v-for="cat in categories"
          :key="cat"
          :label="cat === 'C' ? '文化遗产' : cat === 'N' ? '自然遗产' : '混合'"
          :value="cat"
        />
      </el-select>
      <el-select v-model="localFilters.date_inscribed" @change="onDateInscribedChange" placeholder="列入年份" clearable style="width: 110px">
        <el-option v-for="year in years" :key="year" :label="String(year)" :value="year" />
      </el-select>
      <el-select v-model="localFilters.visit_year" @change="onVisitYearChange" placeholder="到访年份" clearable style="width: 110px">
        <el-option v-for="year in visitYears" :key="year" :label="String(year)" :value="year" />
      </el-select>
      <el-input
        v-model="localFilters.search"
        @keyup.enter="onSearchChange"
        @clear="onSearchChange"
        placeholder="搜索名称..."
        prefix-icon="Search"
        clearable
        style="width: 160px"
        :maxlength="100"
      />

      <div class="filter-options">
        <el-checkbox v-model="localFilters.visited_only" @change="onVisitedChange">已到访</el-checkbox>
        <el-checkbox v-model="localFilters.transboundary" @change="onTransboundaryChange">跨国</el-checkbox>
        <el-checkbox v-model="localFilters.danger" @change="onDangerChange">濒危</el-checkbox>
      </div>

      <div class="filter-actions">
        <el-button type="primary" plain @click="resetFilters" size="default">
          <el-icon><Refresh /></el-icon>
        </el-button>
        <el-button type="success" @click="$emit('export')" size="default">
          <el-icon><Download /></el-icon>
          导出
        </el-button>
      </div>
    </div>
  </div>
</template>

<script>
import { reactive, watch } from 'vue'
import { Download, Refresh } from '@element-plus/icons-vue'

export default {
  name: 'FilterBar',
  components: { Download, Refresh },
  props: {
    countries: { type: Array, default: () => [] },
    categories: { type: Array, default: () => [] },
    years: { type: Array, default: () => [] },
    visitYears: { type: Array, default: () => [] },
    filters: { type: Object, required: true }
  },
  emits: ['filter-change', 'reset', 'export', 'search'],
  setup(props, { emit }) {
    const localFilters = reactive({ ...props.filters })

    // 同步外部 filters 变化
    watch(() => props.filters, (newVal) => {
      Object.assign(localFilters, newVal)
    }, { deep: true })

    const onCountryChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'country' })
    }

    const onCategoryChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'category' })
    }

    const onDateInscribedChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'date_inscribed' })
    }

    const onVisitYearChange = () => {
      if (localFilters.visit_year) {
        localFilters.visited_only = true
      }
      emit('filter-change', { ...localFilters, trigger: 'visit_year' })
    }

    const onVisitedChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'visited' })
    }
    
    const onTransboundaryChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'transboundary' })
    }
    
    const onDangerChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'danger' })
    }

    const onSearchChange = () => {
      emit('filter-change', { ...localFilters, trigger: 'search' })
    }

    const resetFilters = () => {
      localFilters.country = ''
      localFilters.category = ''
      localFilters.date_inscribed = ''
      localFilters.visit_year = ''
      localFilters.search = ''
      localFilters.visited_only = false
      localFilters.transboundary = false
      localFilters.danger = false
      emit('reset')
    }

    return {
      localFilters,
      onCountryChange,
      onCategoryChange,
      onDateInscribedChange,
      onVisitYearChange,
      onVisitedChange,
      onTransboundaryChange,
      onDangerChange,
      onSearchChange,
      resetFilters
    }
  }
}
</script>

<style scoped>
.filter-bar {
  background: white;
  border-radius: 12px;
  padding: 16px 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
}

.filter-options {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 6px 12px;
  background: #f8f9fa;
  border-radius: 6px;
  border: 1px solid var(--border-color);
}

.filter-options .el-checkbox {
  margin-right: 0;
}

.filter-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}
</style>
