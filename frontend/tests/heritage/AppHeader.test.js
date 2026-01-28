/**
 * @vitest-environment jsdom
 * AppHeader 组件单元测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import AppHeader from '../../src/heritage/components/AppHeader.vue'
import ElementPlus from 'element-plus'
import { Upload, Setting } from '@element-plus/icons-vue'

describe('AppHeader Component', () => {
  const defaultProps = {
    stats: {
      total_heritage_sites: 1248,
      visited_heritage_sites: 167,
      total_countries: 171,
      by_category: { C: 1000, N: 200, M: 48 }
    },
    title: '世界遗产',
    subtitle: '世界遗产管理',
    showActions: true
  }

  let wrapper

  beforeEach(() => {
    wrapper = mount(AppHeader, {
      props: defaultProps,
      global: {
        plugins: [ElementPlus],
        components: { Upload, Setting }
      }
    })
  })

  describe('渲染测试', () => {
    it('should render title', () => {
      expect(wrapper.text()).toContain('世界遗产')
    })

    it('should render subtitle when provided', () => {
      expect(wrapper.text()).toContain('世界遗产管理')
    })

    it('should render total heritage sites count', () => {
      const statValue = wrapper.find('.stat-item.main .stat-value')
      expect(statValue.text()).toBe('1248')
    })

    it('should render visited count', () => {
      const stats = wrapper.findAll('.stat-item')
      expect(stats[1].text()).toContain('167')
      expect(stats[1].text()).toContain('已到访')
    })

    it('should render countries count', () => {
      const stats = wrapper.findAll('.stat-item')
      expect(stats[2].text()).toContain('171')
      expect(stats[2].text()).toContain('个国家')
    })

    it('should not render subtitle when empty', () => {
      const wrapper = mount(AppHeader, {
        props: { ...defaultProps, subtitle: '' },
        global: {
          plugins: [ElementPlus],
          components: { Upload, Setting }
        }
      })
      const subtitle = wrapper.find('.header-subtitle')
      expect(subtitle.exists()).toBe(false)
    })
  })

  describe('Actions 按钮', () => {
    it('should render action buttons when showActions is true', () => {
      const importBtn = wrapper.findAll('button').find(btn =>
        btn.text().includes('导入数据')
      )
      const settingsBtn = wrapper.findAll('button').find(btn =>
        btn.text().includes('设置')
      )
      expect(importBtn.exists()).toBe(true)
      expect(settingsBtn.exists()).toBe(true)
    })

    it('should not render action buttons when showActions is false', () => {
      const wrapper = mount(AppHeader, {
        props: { ...defaultProps, showActions: false },
        global: {
          plugins: [ElementPlus],
          components: { Upload, Setting }
        }
      })
      const buttons = wrapper.findAll('button')
      expect(buttons.length).toBe(0)
    })

    it('should emit open-import event when import button clicked', async () => {
      const importBtn = wrapper.findAll('button').find(btn =>
        btn.text().includes('导入数据')
      )
      if (importBtn) {
        await importBtn.trigger('click')
        expect(wrapper.emitted('open-import')).toBeTruthy()
      }
    })

    it('should emit open-settings event when settings button clicked', async () => {
      const settingsBtn = wrapper.findAll('button').find(btn =>
        btn.text().includes('设置')
      )
      if (settingsBtn) {
        await settingsBtn.trigger('click')
        expect(wrapper.emitted('open-settings')).toBeTruthy()
      }
    })
  })

  describe('Stats 显示', () => {
    it('should handle zero values', () => {
      const wrapper = mount(AppHeader, {
        props: {
          stats: {
            total_heritage_sites: 0,
            visited_heritage_sites: 0,
            total_countries: 0,
            by_category: { C: 0, N: 0, M: 0 }
          }
        },
        global: {
          plugins: [ElementPlus],
          components: { Upload, Setting }
        }
      })
      const statValue = wrapper.find('.stat-item.main .stat-value')
      expect(statValue.text()).toBe('0')
    })

    it('should render correct number of stat items', () => {
      // 3 stat items: total, visited, countries
      const statItems = wrapper.findAll('.stat-item')
      expect(statItems.length).toBe(3)
    })
  })

  describe('样式测试', () => {
    it('should have main stat with larger size', () => {
      const mainStat = wrapper.find('.stat-item.main')
      expect(mainStat.exists()).toBe(true)
    })

    it('should have divider between stats', () => {
      const divider = wrapper.find('.stat-divider')
      expect(divider.exists()).toBe(true)
    })

    it('should have header-content wrapper', () => {
      const content = wrapper.find('.header-content')
      expect(content.exists()).toBe(true)
    })
  })
})
