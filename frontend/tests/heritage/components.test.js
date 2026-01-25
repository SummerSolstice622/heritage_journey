/**
 * @vitest-environment jsdom
 * FilterBar 组件单元测试 - 重点测试联动功能
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { nextTick } from 'vue'
import FilterBar from '../../src/heritage/components/FilterBar.vue'
import ElementPlus from 'element-plus'

describe('FilterBar Component', () => {
  const defaultProps = {
    countries: [
      { country_zh: '中国' },
      { country_zh: '美国' },
      { country_zh: '意大利' }
    ],
    categories: ['C', 'N', 'M'],
    years: [2023, 2022, 2021],
    visitYears: [2024, 2023],
    filters: {
      country: '',
      category: '',
      date_inscribed: '',
      visit_year: '',
      search: '',
      visited_only: false,
      transboundary: false,
      danger: false
    }
  }

  let wrapper

  beforeEach(() => {
    wrapper = mount(FilterBar, {
      props: defaultProps,
      global: {
        plugins: [ElementPlus]
      }
    })
  })

  describe('初始化', () => {
    it('should render all filter controls', () => {
      expect(wrapper.find('el-select').exists()).toBe(true)
      expect(wrapper.findAll('el-checkbox').length).toBe(3) // 已到访、跨国、濒危
    })

    it('should initialize with prop values', () => {
      const filters = wrapper.vm.localFilters
      expect(filters.country).toBe('')
      expect(filters.danger).toBe(false)
      expect(filters.transboundary).toBe(false)
    })
  })

  describe('联动功能 - 国家选择', () => {
    it('should emit filter-change with trigger when country changes', async () => {
      await wrapper.vm.onCountryChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted).toBeTruthy()
      expect(emitted[0][0]).toHaveProperty('trigger', 'country')
    })

    it('should include current filter values in emission', async () => {
      wrapper.vm.localFilters.country = '中国'
      wrapper.vm.localFilters.danger = true

      await wrapper.vm.onCountryChange()

      const emitted = wrapper.emitted('filter-change')
      const emittedData = emitted[0][0]
      
      expect(emittedData.country).toBe('中国')
      expect(emittedData.danger).toBe(true)
      expect(emittedData.trigger).toBe('country')
    })
  })

  describe('联动功能 - 类别选择', () => {
    it('should emit filter-change with trigger when category changes', async () => {
      await wrapper.vm.onCategoryChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0].trigger).toBe('category')
    })
  })

  describe('联动功能 - 年份选择', () => {
    it('should emit filter-change with trigger when date_inscribed changes', async () => {
      await wrapper.vm.onDateInscribedChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0].trigger).toBe('date_inscribed')
    })
  })

  describe('联动功能 - 到访年份', () => {
    it('should emit filter-change with trigger when visit_year changes', async () => {
      await wrapper.vm.onVisitYearChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0].trigger).toBe('visit_year')
    })

    it('should set visited_only to true when visit_year is selected', async () => {
      wrapper.vm.localFilters.visit_year = '2024'
      await wrapper.vm.onVisitYearChange()

      expect(wrapper.vm.localFilters.visited_only).toBe(true)
    })
  })

  describe('联动功能 - 复选框', () => {
    it('should emit filter-change with trigger when visited_only changes', async () => {
      await wrapper.vm.onVisitedChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0].trigger).toBe('visited')
    })

    it('should emit filter-change with trigger when transboundary changes', async () => {
      wrapper.vm.localFilters.transboundary = true
      await wrapper.vm.onTransboundaryChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0]).toEqual({
        ...wrapper.vm.localFilters,
        trigger: 'transboundary'
      })
    })

    it('should emit filter-change with trigger when danger changes', async () => {
      wrapper.vm.localFilters.danger = true
      await wrapper.vm.onDangerChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0]).toEqual({
        ...wrapper.vm.localFilters,
        trigger: 'danger'
      })
    })
  })

  describe('联动功能 - 搜索', () => {
    it('should emit filter-change with trigger on search', async () => {
      wrapper.vm.localFilters.search = '长城'
      await wrapper.vm.onSearchChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted[0][0].trigger).toBe('search')
      expect(emitted[0][0].search).toBe('长城')
    })
  })

  describe('组合筛选场景', () => {
    it('should handle multiple filters with danger checkbox', async () => {
      wrapper.vm.localFilters.country = '中国'
      wrapper.vm.localFilters.category = 'C'
      wrapper.vm.localFilters.danger = true

      await wrapper.vm.onDangerChange()

      const emitted = wrapper.emitted('filter-change')
      const emittedData = emitted[0][0]

      expect(emittedData.country).toBe('中国')
      expect(emittedData.category).toBe('C')
      expect(emittedData.danger).toBe(true)
      expect(emittedData.trigger).toBe('danger')
    })

    it('should handle danger + transboundary combination', async () => {
      wrapper.vm.localFilters.danger = true
      wrapper.vm.localFilters.transboundary = true

      await wrapper.vm.onDangerChange()

      const emitted = wrapper.emitted('filter-change')
      const emittedData = emitted[0][0]

      expect(emittedData.danger).toBe(true)
      expect(emittedData.transboundary).toBe(true)
    })

    it('should not emit duplicate events', async () => {
      // 之前的版本会调用两次 emit
      await wrapper.vm.onCountryChange()

      const emitted = wrapper.emitted('filter-change')
      expect(emitted.length).toBe(1) // 应该只有一次
    })
  })

  describe('重置功能', () => {
    it('should reset all filters to default values', async () => {
      wrapper.vm.localFilters.country = '中国'
      wrapper.vm.localFilters.danger = true
      wrapper.vm.localFilters.transboundary = true
      wrapper.vm.localFilters.search = '长城'

      await wrapper.vm.resetFilters()

      expect(wrapper.vm.localFilters.country).toBe('')
      expect(wrapper.vm.localFilters.danger).toBe(false)
      expect(wrapper.vm.localFilters.transboundary).toBe(false)
      expect(wrapper.vm.localFilters.search).toBe('')
    })

    it('should emit reset event', async () => {
      await wrapper.vm.resetFilters()

      expect(wrapper.emitted('reset')).toBeTruthy()
    })
  })

  describe('Props 同步', () => {
    it('should sync localFilters when props change', async () => {
      await wrapper.setProps({
        filters: {
          ...defaultProps.filters,
          country: '美国',
          danger: true
        }
      })

      await nextTick()

      expect(wrapper.vm.localFilters.country).toBe('美国')
      expect(wrapper.vm.localFilters.danger).toBe(true)
    })
  })

  describe('导出功能', () => {
    it('should emit export event on export button click', async () => {
      const exportBtn = wrapper.findAll('el-button').find(btn => 
        btn.text().includes('导出')
      )
      
      if (exportBtn) {
        await exportBtn.trigger('click')
        expect(wrapper.emitted('export')).toBeTruthy()
      }
    })
  })
})

describe('FilterBar 联动集成测试', () => {
  it('should trigger cascade updates when filters change in sequence', async () => {
    const wrapper = mount(FilterBar, {
      props: {
        countries: [{ country_zh: '中国' }],
        categories: ['C'],
        years: [2023],
        visitYears: [2024],
        filters: {
          country: '',
          category: '',
          date_inscribed: '',
          visit_year: '',
          search: '',
          visited_only: false,
          transboundary: false,
          danger: false
        }
      },
      global: {
        plugins: [ElementPlus]
      }
    })

    // 模拟用户操作序列
    // 1. 选择国家
    wrapper.vm.localFilters.country = '中国'
    await wrapper.vm.onCountryChange()
    
    let emitted = wrapper.emitted('filter-change')
    expect(emitted[0][0].trigger).toBe('country')

    // 2. 勾选濒危
    wrapper.vm.localFilters.danger = true
    await wrapper.vm.onDangerChange()
    
    emitted = wrapper.emitted('filter-change')
    expect(emitted[1][0].trigger).toBe('danger')
    expect(emitted[1][0].country).toBe('中国') // 保持之前的筛选

    // 3. 勾选跨国
    wrapper.vm.localFilters.transboundary = true
    await wrapper.vm.onTransboundaryChange()
    
    emitted = wrapper.emitted('filter-change')
    expect(emitted[2][0].trigger).toBe('transboundary')
    expect(emitted[2][0].country).toBe('中国')
    expect(emitted[2][0].danger).toBe(true)
    expect(emitted[2][0].transboundary).toBe(true)
  })
})
