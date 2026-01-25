<template>
  <div class="fund-page">
    <!-- 顶部导航 -->
    <FundHeader :stats="stats" :page-type="pageType" />

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 过滤控件 -->
        <FundFilterBar
          :indices="indices"
          :fund-types="isExchange ? [] : fundTypes"
          :categories="isExchange ? [] : categories"
          :currencies="isExchange ? [] : currencies"
          :filters="filters"
          :hide-fund-type="isExchange"
          :hide-category="isExchange"
          :hide-currency="isExchange"
          :period-return-loading="periodReturnLoading"
          :has-period-return="!!periodReturnLabel"
          @filter-change="handleFilterChange"
          @reset="handleReset"
          @export="handleExport"
          @calculate-period-return="handleCalculatePeriodReturn"
          @clear-period-return="handleClearPeriodReturn"
        />

        <!-- 结果统计 -->
        <FundResultBar
          :pagination="pagination"
          :stats="stats"
        />

        <!-- 基金表格 -->
        <FundTable
          :funds="fundsWithPeriodReturn"
          :loading="loading"
          :sort-by="filters.sortBy"
          :sort-order="filters.sortOrder"
          :hide-fund-type="isExchange"
          :hide-category="isExchange"
          :hide-currency="isExchange"
          :period-return-label="periodReturnLabel"
          @sort="handleSort"
        />

        <!-- 分页 -->
        <FundPaginationBar
          v-model="currentPage"
          :pagination="pagination"
        />
      </div>
    </main>

    <!-- 底部 -->
    <FundFooter />
  </div>
</template>

<script>
import { ref, computed, onMounted, reactive, watch } from 'vue'
import FundHeader from './components/FundHeader.vue'
import FundFilterBar from './components/FundFilterBar.vue'
import FundResultBar from './components/FundResultBar.vue'
import FundTable from './components/FundTable.vue'
import FundFooter from './components/FundFooter.vue'
import FundPaginationBar from './components/FundPaginationBar.vue'

import { useFunds } from './composables/useFunds'
import { useFilterOptions } from './composables/useFilterOptions'
import { useExport } from './composables/useExport'
import { fundAPI } from '../api'

export default {
  name: 'FundApp',
  components: {
    FundHeader,
    FundFilterBar,
    FundResultBar,
    FundTable,
    FundFooter,
    FundPaginationBar
  },
  props: {
    pageType: {
      type: String,
      default: 'exchange'  // 'exchange' = 场内, 'otc' = 场外(包括LOF)
    }
  },
  setup(props) {
    const {
      funds, loading, pagination, stats,
      filters, currentPage,
      fetchFunds, resetAndFetch
    } = useFunds()

    const { indices, fundTypes, categories, currencies, fetchFilterOptions, updateFilters } = useFilterOptions()
    const { exportFunds: doExport } = useExport()

    // 是否是场内基金页面
    const isExchange = computed(() => props.pageType === 'exchange')

    // 自定义时间段收益率
    const periodReturnLoading = ref(false)
    const periodReturnLabel = ref('')
    const periodReturnData = ref({})  // { fundCode: returnRate }

    // 带有时间段收益率的基金列表
    const fundsWithPeriodReturn = computed(() => {
      if (!periodReturnLabel.value) {
        return funds.value
      }
      return funds.value.map(fund => ({
        ...fund,
        period_return: periodReturnData.value[fund.code]
      }))
    })

    // 监听 pageType 变化，重新设置筛选条件
    watch(() => props.pageType, (newType) => {
      if (newType === 'exchange') {
        filters.fundType = '场内'
        filters.category = ''
        filters.currency = ''
      } else {
        filters.fundType = ''
        filters.category = 'A'
        filters.currency = '人民币'
      }
      currentPage.value = 1
      periodReturnLabel.value = ''
      periodReturnData.value = {}
      
      // 重新加载筛选选项
      const fundTypeParam = newType === 'exchange' ? '场内' : 'LOF,场外'
      fetchFilterOptions(fundTypeParam).then(() => {
        updateFilters(filters)
      })
      
      fetchFunds(props.pageType)
    }, { immediate: false })

    // 处理筛选变化
    const handleFilterChange = (newFilters) => {
      Object.assign(filters, newFilters)
      updateFilters(newFilters)
      currentPage.value = 1
      fetchFunds(props.pageType)
    }

    // 重置筛选
    const handleReset = () => {
      currentPage.value = 1
      periodReturnLabel.value = ''
      periodReturnData.value = {}
      resetAndFetch(props.pageType)
    }

    // 排序
    const handleSort = (sortBy, sortOrder) => {
      // period_return 是前端计算的字段，需要在前端排序
      if (sortBy === 'period_return') {
        // 在前端对 fundsWithPeriodReturn 排序
        const sorted = [...funds.value].sort((a, b) => {
          const aValue = periodReturnData.value[a.code]
          const bValue = periodReturnData.value[b.code]
          // 把 undefined/null 放到最后
          if (aValue === undefined || aValue === null) return 1
          if (bValue === undefined || bValue === null) return -1
          return sortOrder === 'asc' ? aValue - bValue : bValue - aValue
        })
        funds.value = sorted
      } else {
        filters.sortBy = sortBy
        filters.sortOrder = sortOrder
        fetchFunds(props.pageType)
      }
    }

    // 导出
    const handleExport = () => {
      doExport(filters)
    }

    // 计算时间段收益率
    const handleCalculatePeriodReturn = async (params) => {
      const { startDate, endDate, label } = params
      periodReturnLoading.value = true
      periodReturnLabel.value = label

      try {
        const fundCodes = funds.value.map(f => f.code)
        if (fundCodes.length === 0) {
          periodReturnData.value = {}
          return
        }

        const response = await fundAPI.getBatchPeriodReturn(fundCodes, startDate, endDate)
        if (response.data.success) {
          const data = {}
          for (const [code, result] of Object.entries(response.data.data)) {
            if (result.success) {
              data[code] = result.return_rate
            }
          }
          periodReturnData.value = data
        }
      } catch (error) {
        console.error('计算收益率失败:', error)
        periodReturnData.value = {}
      } finally {
        periodReturnLoading.value = false
      }
    }

    // 清除时间段收益率
    const handleClearPeriodReturn = () => {
      periodReturnLabel.value = ''
      periodReturnData.value = {}
    }

    // 初始化
    onMounted(() => {
      // 根据页面类型设置筛选条件
      if (props.pageType === 'exchange') {
        filters.fundType = '场内'
        filters.category = ''
        filters.currency = ''
      } else {
        filters.fundType = ''
        filters.category = 'A'
        filters.currency = '人民币'
      }
      
      // 根据页面类型加载对应的筛选选项
      const fundTypeParam = props.pageType === 'exchange' ? '场内' : 'LOF,场外'
      fetchFilterOptions(fundTypeParam).then(() => {
        updateFilters(filters)
      })
      
      fetchFunds(props.pageType)
    })

    return {
      funds, loading, pagination, stats,
      indices, fundTypes, categories, currencies, filters, currentPage,
      isExchange,
      periodReturnLoading,
      periodReturnLabel,
      fundsWithPeriodReturn,
      handleFilterChange,
      handleReset,
      handleSort,
      handleExport,
      handleCalculatePeriodReturn,
      handleClearPeriodReturn
    }
  }
}
</script>

<style scoped>
.page-main {
  padding-bottom: 40px;
}
</style>
