<template>
  <div class="fund-page">
    <!-- 主要内容 -->
    <main class="page-main">
      <div class="container">
        <!-- 页面标题 -->
        <div class="page-header">
          <h1>{{ isExchange ? '场内基金' : '场外基金' }}</h1>
          <p class="page-desc">{{ isExchange ? 'ETF 指数基金实时净值' : '场外指数基金实时净值' }}</p>
        </div>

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
          @filter-change="handleFilterChange"
          @reset="handleReset"
          @export="handleExport"
        />

        <!-- 结果统计和视图切换 -->
        <FundResultBar
          :pagination="pagination"
          :stats="stats"
          v-model:view-mode="viewMode"
          @export="handleExport"
        />

        <!-- 默认视图：基金表格 -->
        <template v-if="viewMode === 'default'">
          <FundTable
            :funds="funds"
            :loading="loading"
            :sort-by="filters.sortBy"
            :sort-order="filters.sortOrder"
            :hide-fund-type="isExchange"
            :hide-category="isExchange"
            :hide-currency="isExchange"
            @sort="handleSort"
          />

          <!-- 分页 -->
          <FundPaginationBar
            v-model="currentPage"
            :pagination="pagination"
          />
        </template>

        <!-- 自定义收益视图 -->
        <template v-else>
          <CustomReturnView
            ref="customViewRef"
            :funds="funds"
            :is-exchange="isExchange"
          />
        </template>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, computed, onMounted, reactive, watch } from 'vue'
import FundFilterBar from './components/FundFilterBar.vue'
import FundResultBar from './components/FundResultBar.vue'
import FundTable from './components/FundTable.vue'
import FundPaginationBar from './components/FundPaginationBar.vue'
import CustomReturnView from './components/CustomReturnView.vue'

import { useFunds } from './composables/useFunds'
import { useFilterOptions } from './composables/useFilterOptions'
import { useExport } from './composables/useExport'

export default {
  name: 'FundApp',
  components: {
    FundFilterBar,
    FundResultBar,
    FundTable,
    FundPaginationBar,
    CustomReturnView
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

    const customViewRef = ref(null)

    // 是否是场内基金页面
    const isExchange = computed(() => props.pageType === 'exchange')

    // 视图模式: 'default' | 'custom'
    const viewMode = ref('default')

    // 监听 pageType 变化，重新设置筛选条件
    watch(() => props.pageType, (newType) => {
      // 完全重置筛选条件为默认值
      filters.indexNames = ['纳斯达克100']  // 重置为默认指数
      filters.search = ''
      filters.sortBy = 'name'
      filters.sortOrder = 'asc'
      filters.isFeeder = ''
      viewMode.value = 'default'
      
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
      viewMode.value = 'default'
      resetAndFetch(props.pageType)
      
      // 重置后同步筛选选项
      const fundTypeParam = props.pageType === 'exchange' ? '场内' : 'LOF,场外'
      fetchFilterOptions(fundTypeParam).then(() => {
        updateFilters(filters)
      })
    }

    // 排序
    const handleSort = (sortBy, sortOrder) => {
      filters.sortBy = sortBy
      filters.sortOrder = sortOrder
      fetchFunds(props.pageType)
    }

    // 导出 - 根据视图模式导出不同数据
    const handleExport = (viewMode) => {
      if (viewMode === 'custom') {
        // 自定义收益视图：导出计算后的收益数据
        if (customViewRef.value && customViewRef.value.tableData) {
          customViewRef.value.exportData()
        }
      } else {
        // 默认视图：导出过滤后的基金列表
        const exportFilters = { ...filters }
        // 如果 fundType 为空，根据页面类型设置默认值
        if (!exportFilters.fundType) {
          if (props.pageType === 'exchange') {
            exportFilters.fundType = '场内'
          } else {
            exportFilters.fundType = 'LOF,场外'
          }
        }
        // 传入当前显示的基金数据
        doExport(exportFilters, funds.value)
      }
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
      viewMode,
      customViewRef,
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
  padding: 24px;
  background: #f8fafc;
  min-height: calc(100vh - 60px);
}

.page-main {
  padding-bottom: 40px;
}

.container {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.page-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #e2e8f0;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
  margin: 0 0 4px 0;
}

.page-desc {
  font-size: 14px;
  color: #64748b;
  margin: 0;
}
</style>
