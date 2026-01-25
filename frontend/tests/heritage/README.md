# Heritage 前端单元测试

## 📋 测试覆盖范围

### 1. Composables 测试 (`composables.test.js`)

#### `useSites`
- ✅ 初始化状态
- ✅ 参数构建逻辑（只包含有值的参数）
- ✅ Boolean 参数处理（只在为 true 时传递）
- ✅ API 响应处理
- ✅ 错误处理
- ✅ 过滤器更新

#### `useFilters`
- ✅ 过滤选项获取
- ✅ Boolean 参数不为 false 时不传递
- ✅ 联动触发（带 trigger 参数）
- ✅ 重置功能

#### `useExport`
- ✅ 导出参数构建
- ✅ 文件下载逻辑
- ✅ 错误处理

### 2. 组件测试 (`components.test.js`)

#### `FilterBar` 组件
- ✅ 组件初始化
- ✅ **8个筛选条件的联动测试**：
  1. 国家选择 → 触发 `trigger: 'country'`
  2. 类别选择 → 触发 `trigger: 'category'`
  3. 列入年份 → 触发 `trigger: 'date_inscribed'`
  4. 到访年份 → 触发 `trigger: 'visit_year'`
  5. 已到访 → 触发 `trigger: 'visited'`
  6. 跨国 → 触发 `trigger: 'transboundary'`
  7. 濒危 → 触发 `trigger: 'danger'`
  8. 搜索 → 触发 `trigger: 'search'`
- ✅ 组合筛选场景
- ✅ 重置功能
- ✅ Props 同步
- ✅ 导出功能

### 3. 联动集成测试
- ✅ 多个筛选条件级联更新
- ✅ 状态保持测试
- ✅ 去重测试（避免重复 emit）

## 🚀 运行测试

### 安装依赖
```bash
cd frontend
npm install --save-dev vitest @vue/test-utils jsdom @vitejs/plugin-vue
```

### 运行所有测试
```bash
npm run test
```

### 运行 Heritage 测试
```bash
npm run test tests/heritage
```

### 运行单个测试文件
```bash
npm run test tests/heritage/composables.test.js
npm run test tests/heritage/components.test.js
```

### 生成覆盖率报告
```bash
npm run test:coverage
```

## 📊 测试统计

### 测试用例数量
- Composables: **25+ 测试用例**
- Components: **20+ 测试用例**
- 总计: **45+ 测试用例**

### 关键测试场景

#### 1. Boolean 参数传递逻辑
```javascript
// ✅ 正确：只在为 true 时传递
if (filters.danger) params.danger = true
if (filters.transboundary) params.transboundary = true

// ❌ 错误：会传递 undefined
transboundary: filters.transboundary ? 'true' : undefined
```

#### 2. 联动触发机制
```javascript
// 每个筛选条件变化都应该触发联动
const onDangerChange = () => {
  emit('filter-change', { ...localFilters, trigger: 'danger' })
}
```

#### 3. 状态同步
```javascript
// Props 变化应该同步到 localFilters
watch(() => props.filters, (newVal) => {
  Object.assign(localFilters, newVal)
}, { deep: true })
```

## 🐛 常见问题测试

### 1. 濒危/跨国筛选失效
**问题**: 勾选后没有过滤
**测试**: `should only include true boolean values`
**验证**: Boolean 参数只在为 true 时包含在请求中

### 2. 联动更新不触发
**问题**: 勾选濒危后国家列表没更新
**测试**: `should emit filter-change with trigger when danger changes`
**验证**: 每个筛选条件都应该带 trigger 参数

### 3. 重复请求
**问题**: 一次操作触发多次请求
**测试**: `should not emit duplicate events`
**验证**: 每次变化只应该 emit 一次

## 🔧 Mock 说明

### API Mock
```javascript
const mockHeritageAPI = {
  getSites: vi.fn(),
  getCountries: vi.fn(),
  // ...
}

vi.mock('../../src/api', () => ({
  heritageAPI: mockHeritageAPI
}))
```

### DOM API Mock
```javascript
global.URL.createObjectURL = vi.fn()
document.createElement = vi.fn()
```

## 📈 测试覆盖率目标

- [ ] Composables: 90%+
- [ ] Components: 85%+
- [ ] 联动逻辑: 100%

## 🎯 下一步

1. [ ] 添加 E2E 测试
2. [ ] 添加性能测试
3. [ ] 添加快照测试
4. [ ] 添加可访问性测试
