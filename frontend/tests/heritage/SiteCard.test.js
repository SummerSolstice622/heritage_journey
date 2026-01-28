/**
 * @vitest-environment jsdom
 * SiteCard 组件单元测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import SiteCard from '../../src/heritage/components/SiteCard.vue'
import ElementPlus from 'element-plus'

describe('SiteCard Component', () => {
  const mockSite = {
    unique_number: 1,
    name_en: 'Great Wall',
    name_zh: '长城',
    country_en: 'China',
    country_zh: '中国',
    category: 'C',
    short_description_en: 'A defensive structure',
    short_description_zh: '防御工事',
    visit_date: null,
    danger: 0,
    transboundary: 0,
    is_transboundary: false,
    date_inscribed: 1987
  }

  let wrapper

  beforeEach(() => {
    wrapper = mount(SiteCard, {
      props: {
        site: mockSite
      },
      global: {
        plugins: [ElementPlus]
      }
    })
  })

  describe('渲染测试', () => {
    it('should render site name in Chinese when available', () => {
      expect(wrapper.text()).toContain('长城')
    })

    it('should render site name in English when Chinese not available', () => {
      const siteWithoutZh = { ...mockSite, name_zh: '' }
      const wrapper = mount(SiteCard, {
        props: { site: siteWithoutZh },
        global: { plugins: [ElementPlus] }
      })
      expect(wrapper.text()).toContain('Great Wall')
    })

    it('should render country name', () => {
      expect(wrapper.text()).toContain('中国')
    })

    it('should render category badge', () => {
      const badges = wrapper.findAll('.badge')
      // 第二个 badge 是类别 (country, category, date_inscribed)
      expect(badges.length).toBeGreaterThanOrEqual(2)
      expect(badges[1].text()).toContain('C')
    })

    it('should not show danger badge when not in danger', () => {
      const dangerBadge = wrapper.find('.badge-danger')
      expect(dangerBadge.exists()).toBe(false)
    })

    it('should show danger badge when in danger', () => {
      const siteInDanger = { ...mockSite, danger: 1 }
      const wrapper = mount(SiteCard, {
        props: { site: siteInDanger },
        global: { plugins: [ElementPlus] }
      })
      expect(wrapper.find('.badge-danger').exists()).toBe(true)
    })

    it('should show transboundary badge when transboundary', () => {
      const transboundarySite = { ...mockSite, transboundary: 1, is_transboundary: true }
      const wrapper = mount(SiteCard, {
        props: { site: transboundarySite },
        global: { plugins: [ElementPlus] }
      })
      expect(wrapper.find('.badge-info').exists()).toBe(true)
    })
  })

  describe('到访状态', () => {
    it('should show unvisited state by default (☆)', () => {
      const visitedBtn = wrapper.find('.visited-btn')
      expect(visitedBtn.exists()).toBe(true)
      expect(visitedBtn.text()).toBe('☆')
    })

    it('should show visited badge when visit_date exists', () => {
      const visitedSite = { ...mockSite, visit_date: '2024-01-15' }
      const wrapper = mount(SiteCard, {
        props: { site: visitedSite },
        global: { plugins: [ElementPlus] }
      })
      const visitedBtn = wrapper.find('.visited-btn')
      expect(visitedBtn.exists()).toBe(true)
      expect(visitedBtn.text()).toBe('✓')
    })
  })

  describe('事件测试', () => {
    it('should emit toggle-visit event when clicking visit button', async () => {
      const visitBtn = wrapper.find('.visited-btn')
      await visitBtn.trigger('click')
      expect(wrapper.emitted('toggle-visit')).toBeTruthy()
    })

    it('should emit click event when clicking the card', async () => {
      await wrapper.trigger('click')
      expect(wrapper.emitted('click')).toBeTruthy()
    })
  })

  describe('描述显示', () => {
    it('should show description', () => {
      const description = wrapper.find('.site-description')
      expect(description.exists()).toBe(true)
    })
  })
})

describe('SiteCard - Category Display', () => {
  const getCategoryText = (category) => {
    const names = { 'C': '文化遗产', 'N': '自然遗产', 'M': '混合遗产' }
    return names[category] || ''
  }

  it('should display correct category name for cultural', () => {
    expect(getCategoryText('C')).toBe('文化遗产')
  })

  it('should display correct category name for natural', () => {
    expect(getCategoryText('N')).toBe('自然遗产')
  })

  it('should display correct category name for mixed', () => {
    expect(getCategoryText('M')).toBe('混合遗产')
  })

  it('should return empty string for unknown category', () => {
    expect(getCategoryText('X')).toBe('')
  })
})
