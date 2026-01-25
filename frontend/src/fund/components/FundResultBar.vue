<template>
  <div class="result-bar">
    <div class="result-info">
      <span v-if="pagination">共找到 {{ pagination.total }} 只基金</span>
      <span v-if="stats && stats.by_type" class="type-stats">
        <template v-for="(count, type) in stats.by_type" :key="type">
          | {{ type }}: {{ count }}
        </template>
      </span>
    </div>
    <div class="time-label">收益率统计</div>
  </div>
</template>

<script>
export default {
  name: 'FundResultBar',
  props: {
    pagination: { type: Object, default: null },
    stats: { type: Object, default: null }
  }
}
</script>

<style scoped>
.result-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-info {
  font-size: 15px;
  color: #4a5568;
  font-weight: 500;
}

.type-stats {
  font-weight: normal;
  color: #4a5568;
  margin-left: 4px;
}

.time-label {
  font-size: 14px;
  color: #718096;
}
</style>
