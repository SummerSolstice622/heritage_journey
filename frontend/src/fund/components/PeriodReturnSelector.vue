<template>
  <div class="period-return-selector">
    <!-- 统计模式选择 -->
    <el-radio-group v-model="mode" size="small" @change="handleModeChange">
      <el-radio-button value="custom">自定义</el-radio-button>
      <el-radio-button value="year">按年</el-radio-button>
      <el-radio-button value="month">按月</el-radio-button>
    </el-radio-group>

    <!-- 自定义日期区间 -->
    <template v-if="mode === 'custom'">
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        format="YYYY-MM-DD"
        value-format="YYYY-MM-DD"
        size="small"
        style="width: 240px"
        :clearable="false"
      />
    </template>

    <!-- 按年选择 -->
    <template v-else-if="mode === 'year'">
      <el-select v-model="selectedYear" placeholder="选择年份" size="small" style="width: 120px">
        <el-option
          v-for="year in yearOptions"
          :key="year"
          :label="`${year}年`"
          :value="year"
        />
      </el-select>
    </template>

    <!-- 按月选择 -->
    <template v-else-if="mode === 'month'">
      <el-date-picker
        v-model="selectedMonth"
        type="month"
        placeholder="选择月份"
        format="YYYY年MM月"
        value-format="YYYY-MM"
        size="small"
        style="width: 140px"
        :clearable="false"
      />
    </template>

    <!-- 计算按钮 -->
    <el-button 
      type="primary" 
      size="small" 
      @click="handleCalculate"
      :loading="loading"
      :disabled="!canCalculate"
    >
      <el-icon><TrendCharts /></el-icon>
      计算收益
    </el-button>

    <!-- 清除按钮 -->
    <el-button 
      v-if="hasResult"
      size="small" 
      @click="handleClear"
    >
      清除
    </el-button>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { TrendCharts } from '@element-plus/icons-vue'

export default {
  name: 'PeriodReturnSelector',
  components: { TrendCharts },
  props: {
    loading: { type: Boolean, default: false },
    hasResult: { type: Boolean, default: false }
  },
  emits: ['calculate', 'clear'],
  setup(props, { emit }) {
    const mode = ref('year')
    const dateRange = ref([])
    const selectedYear = ref(new Date().getFullYear() - 1)  // 默认去年
    const selectedMonth = ref('')

    // 年份选项（最近10年）
    const currentYear = new Date().getFullYear()
    const yearOptions = computed(() => {
      const years = []
      for (let i = currentYear; i >= currentYear - 10; i--) {
        years.push(i)
      }
      return years
    })

    // 是否可以计算
    const canCalculate = computed(() => {
      if (mode.value === 'custom') {
        return dateRange.value && dateRange.value.length === 2
      } else if (mode.value === 'year') {
        return !!selectedYear.value
      } else if (mode.value === 'month') {
        return !!selectedMonth.value
      }
      return false
    })

    // 切换模式时重置
    const handleModeChange = () => {
      emit('clear')
    }

    // 计算收益
    const handleCalculate = () => {
      let startDate, endDate, label

      if (mode.value === 'custom') {
        startDate = dateRange.value[0]
        endDate = dateRange.value[1]
        label = `${startDate} 至 ${endDate}`
      } else if (mode.value === 'year') {
        startDate = `${selectedYear.value}-01-01`
        endDate = `${selectedYear.value}-12-31`
        label = `${selectedYear.value}年`
      } else if (mode.value === 'month') {
        const [year, month] = selectedMonth.value.split('-')
        const lastDay = new Date(year, month, 0).getDate()
        startDate = `${year}-${month}-01`
        endDate = `${year}-${month}-${lastDay.toString().padStart(2, '0')}`
        label = `${year}年${parseInt(month)}月`
      }

      emit('calculate', {
        mode: mode.value,
        startDate,
        endDate,
        label
      })
    }

    // 清除
    const handleClear = () => {
      emit('clear')
    }

    return {
      mode,
      dateRange,
      selectedYear,
      selectedMonth,
      yearOptions,
      canCalculate,
      handleModeChange,
      handleCalculate,
      handleClear
    }
  }
}
</script>

<style scoped>
.period-return-selector {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 0;
}
</style>
