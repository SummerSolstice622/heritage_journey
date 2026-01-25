<template>
  <div class="fund-page">
    <!-- 顶部导航 -->
    <FundHeader :stats="stats" />

    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 过滤控件 -->
        <FundFilterBar
          :indices="indices"
          :fund-types="fundTypes"
          :categories="categories"
          :currencies="currencies"
          :filters="filters"
          @filter-change="handleFilterChange"
          @reset="handleReset"
          @export="handleExport"
        />

        <!-- 结果统计 -->
        <FundResultBar
          :pagination="pagination"
          :stats="stats"
        />

        <!-- 基金表格 -->
        <FundTable
          :funds="funds"
          :loading="loading"
          :sort-by="filters.sortBy"
          :sort-order="filters.sortOrder"
          @sort="handleSort"
        />

        <!-- 分页 -->
        <PaginationBar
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
import { ref, onMounted, reactive } from 'vue'
import FundHeader from './components/FundHeader.vue'
import FundFilterBar from './components/FundFilterBar.vue'
import FundResultBar from './components/FundResultBar.vue'
import FundTable from './components/FundTable.vue'
import FundFooter from './components/FundFooter.vue'
import PaginationBar from '../heritage/components/PaginationBar.vue'

import { useFunds } from './composables/useFunds'
import { useFilterOptions } from './composables/useFilterOptions'
import { useExport } from './composables/useExport'

export default {
  name: 'FundApp',
  components: {
    FundHeader,
    FundFilterBar,
    FundResultBar,
    FundTable,
    FundFooter,
    PaginationBar
  },
  setup() {
    const {
      funds, loading, pagination, stats,
      filters, currentPage,
      fetchFunds, resetAndFetch
    } = useFunds()

    const { indices, fundTypes, categories, currencies, fetchFilterOptions } = useFilterOptions()
    const { exportFunds: doExport } = useExport()

    // 指数到基金类型的映射 - 某些指数只有特定类型的基金
    const INDEX_TO_FUND_TYPES = {
      'MSUSA50': ['场内'],  // 美国50只有场内ETF
    }

    // 处理筛选变化
    const handleFilterChange = (newFilters) => {
      // 如果指数变化，检查是否需要调整基金类型
      if (newFilters.indexCodes && newFilters.indexCodes.length > 0) {
        const indexCode = newFilters.indexCodes[0]
        // 只处理单选的情况
        if (newFilters.indexCodes.length === 1 && INDEX_TO_FUND_TYPES[indexCode]) {
          newFilters.fundTypes = INDEX_TO_FUND_TYPES[indexCode]
        }
      }

      Object.assign(filters, newFilters)
      currentPage.value = 1
      fetchFunds()
    }

    // 重置筛选
    const handleReset = () => {
      currentPage.value = 1
      resetAndFetch()
    }

    // 排序
    const handleSort = (sortBy, sortOrder) => {
      filters.sortBy = sortBy
      filters.sortOrder = sortOrder
      fetchFunds()
    }

    // 导出
    const handleExport = () => {
      doExport(filters)
    }

    // 初始化
    onMounted(() => {
      fetchFunds()
      fetchFilterOptions()
    })

    return {
      funds, loading, pagination, stats,
      indices, fundTypes, categories, currencies, filters, currentPage,
      handleFilterChange,
      handleReset,
      handleSort,
      handleExport
    }
  }
}
</script>

<style scoped>
.fund-page {
  /* 页面容器样式 */
}

.page-main {
  padding-bottom: 40px;
}
</style>
