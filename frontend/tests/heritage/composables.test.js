/**
 * @vitest-environment jsdom
 * Heritage 模块 Composables 单元测试
 */
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { ref, reactive } from 'vue'

// Mock API
const mockHeritageAPI = {
  getSites: vi.fn(),
  getAllSites: vi.fn(),
  getCountries: vi.fn(),
  getCategories: vi.fn(),
  getYears: vi.fn(),
  getVisitYears: vi.fn(),
  exportSites: vi.fn(),
  getStats: vi.fn()
}

vi.mock('../../src/api', () => ({
  heritageAPI: mockHeritageAPI
}))

// Import composables after mocking
import { useSites } from '../../src/heritage/composables/useSites'
import { useFilters } from '../../src/heritage/composables/useFilters'
import { useExport } from '../../src/heritage/composables/useExport'

describe('Heritage Composables', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('useSites', () => {
    it('should initialize with default values', () => {
      const { sites, loading, filters, currentPage } = useSites()

      expect(sites.value).toEqual([])
      expect(loading.value).toBe(false)
      expect(filters.country).toBe('')
      expect(filters.category).toBe('')
      expect(filters.visited_only).toBe(false)
      expect(filters.transboundary).toBe(false)
      expect(filters.danger).toBe(false)
      expect(currentPage.value).toBe(1)
    })

    it('should build params correctly with only page and limit when no filters', async () => {
      mockHeritageAPI.getSites.mockResolvedValue({
        data: {
          data: [],
          pagination: { page: 1, limit: 12, total: 0 }
        }
      })

      const { fetchSites } = useSites()
      await fetchSites()

      expect(mockHeritageAPI.getSites).toHaveBeenCalledWith({
        page: 1,
        limit: 12
      })
    })

    it('should include string filters when set', async () => {
      mockHeritageAPI.getSites.mockResolvedValue({
        data: {
          data: [],
          pagination: { page: 1, limit: 12, total: 0 }
        }
      })

      const { fetchSites, filters } = useSites()
      filters.country = '中国'
      filters.category = 'C'
      filters.search = '长城'

      await fetchSites()

      expect(mockHeritageAPI.getSites).toHaveBeenCalledWith({
        page: 1,
        limit: 12,
        country: '中国',
        category: 'C',
        search: '长城'
      })
    })

    it('should only include boolean filters when true', async () => {
      mockHeritageAPI.getSites.mockResolvedValue({
        data: {
          data: [],
          pagination: { page: 1, limit: 12, total: 0 }
        }
      })

      const { fetchSites, filters } = useSites()
      filters.danger = true
      filters.transboundary = true
      filters.visited_only = false // Should NOT be included

      await fetchSites()

      const calledParams = mockHeritageAPI.getSites.mock.calls[0][0]
      expect(calledParams.danger).toBe(true)
      expect(calledParams.transboundary).toBe(true)
      expect(calledParams.visited).toBeUndefined()
    })

    it('should handle API response correctly', async () => {
      const mockData = [
        { unique_number: 1, name_en: 'Test Site', country_zh: '中国' }
      ]
      mockHeritageAPI.getSites.mockResolvedValue({
        data: {
          data: mockData,
          pagination: { page: 1, limit: 12, total: 1, pages: 1 },
          by_category: { C: 1 }
        }
      })

      const { fetchSites, sites, pagination, byCategory } = useSites()
      await fetchSites()

      expect(sites.value).toEqual(mockData)
      expect(pagination.value.total).toBe(1)
      expect(byCategory.value.C).toBe(1)
    })

    it('should handle API errors gracefully', async () => {
      const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {})
      mockHeritageAPI.getSites.mockRejectedValue(new Error('Network error'))

      const { fetchSites, loading } = useSites()
      await fetchSites()

      expect(consoleError).toHaveBeenCalled()
      expect(loading.value).toBe(false)
      
      consoleError.mockRestore()
    })

    it('should update filters via setFilters', async () => {
      mockHeritageAPI.getSites.mockResolvedValue({
        data: {
          data: [],
          pagination: { page: 1, limit: 12, total: 0 }
        }
      })

      const { setFilters, filters, currentPage } = useSites()
      
      setFilters({ country: '美国', danger: true })

      expect(filters.country).toBe('美国')
      expect(filters.danger).toBe(true)
      expect(currentPage.value).toBe(1) // Should reset to page 1
    })
  })

  describe('useFilters', () => {
    it('should fetch filter options with correct params', async () => {
      mockHeritageAPI.getCountries.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getCategories.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getYears.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getVisitYears.mockResolvedValue({ data: { data: [] } })

      const mockCallback = vi.fn()
      const { fetchFilterOptions } = useFilters(mockCallback)

      const filters = {
        country: '中国',
        category: 'C',
        danger: true,
        transboundary: false
      }

      fetchFilterOptions(filters)

      // Wait for all promises
      await new Promise(resolve => setTimeout(resolve, 0))

      expect(mockHeritageAPI.getCountries).toHaveBeenCalledWith({
        country: '中国',
        category: 'C',
        danger: true
      })
    })

    it('should not include false boolean values in params', async () => {
      mockHeritageAPI.getCountries.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getCategories.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getYears.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getVisitYears.mockResolvedValue({ data: { data: [] } })

      const mockCallback = vi.fn()
      const { fetchFilterOptions } = useFilters(mockCallback)

      const filters = {
        visited_only: false,
        danger: false,
        transboundary: false
      }

      fetchFilterOptions(filters)

      await new Promise(resolve => setTimeout(resolve, 0))

      const calledParams = mockHeritageAPI.getCountries.mock.calls[0][0]
      expect(calledParams.visited).toBeUndefined()
      expect(calledParams.danger).toBeUndefined()
      expect(calledParams.transboundary).toBeUndefined()
    })

    it('should trigger callback on filter change with trigger', () => {
      const mockCallback = vi.fn()
      const { handleFilterChange } = useFilters(mockCallback)

      const filters = { country: '中国', trigger: 'country' }
      handleFilterChange(filters)

      expect(mockCallback).toHaveBeenCalledWith({
        country: '中国'
      })
    })

    it('should fetch filter options when trigger is present', async () => {
      mockHeritageAPI.getCountries.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getCategories.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getYears.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getVisitYears.mockResolvedValue({ data: { data: [] } })

      const mockCallback = vi.fn()
      const { handleFilterChange } = useFilters(mockCallback)

      handleFilterChange({ country: '中国', trigger: 'country' })

      await new Promise(resolve => setTimeout(resolve, 0))

      expect(mockHeritageAPI.getCountries).toHaveBeenCalled()
      expect(mockHeritageAPI.getCategories).toHaveBeenCalled()
    })

    it('should handle reset correctly', async () => {
      mockHeritageAPI.getCountries.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getCategories.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getYears.mockResolvedValue({ data: { data: [] } })
      mockHeritageAPI.getVisitYears.mockResolvedValue({ data: { data: [] } })

      const mockCallback = vi.fn()
      const { handleReset } = useFilters(mockCallback)

      handleReset()

      await new Promise(resolve => setTimeout(resolve, 0))

      expect(mockCallback).toHaveBeenCalledWith({})
      expect(mockHeritageAPI.getCountries).toHaveBeenCalledWith({})
    })
  })

  describe('useExport', () => {
    it('should export with correct params', async () => {
      const mockBlob = new Blob(['test'], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
      mockHeritageAPI.exportSites.mockResolvedValue({
        data: mockBlob
      })

      // Mock DOM APIs
      const mockUrl = 'blob:mock-url'
      global.URL.createObjectURL = vi.fn(() => mockUrl)
      global.URL.revokeObjectURL = vi.fn()
      
      const mockLink = {
        href: '',
        download: '',
        click: vi.fn()
      }
      document.createElement = vi.fn(() => mockLink)

      const { exportSites } = useExport()
      
      const filters = {
        country: '中国',
        danger: true,
        visited_only: false
      }

      await exportSites(filters)

      expect(mockHeritageAPI.exportSites).toHaveBeenCalledWith({
        country: '中国',
        danger: true
      })

      expect(mockLink.click).toHaveBeenCalled()
      expect(mockLink.download).toBe('world_heritage_sites.xlsx')
      expect(global.URL.revokeObjectURL).toHaveBeenCalledWith(mockUrl)
    })

    it('should handle export errors', async () => {
      const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {})
      mockHeritageAPI.exportSites.mockRejectedValue(new Error('Export failed'))

      const { exportSites } = useExport()

      await expect(exportSites({})).rejects.toThrow('Export failed')
      expect(consoleError).toHaveBeenCalled()
      
      consoleError.mockRestore()
    })
  })
})

describe('Parameter Building Logic', () => {
  describe('Boolean Filters', () => {
    it('should only include true boolean values', () => {
      const buildParams = (filters) => {
        const params = { page: 1, limit: 12 }
        
        if (filters.visited_only) params.visited = true
        if (filters.transboundary) params.transboundary = true
        if (filters.danger) params.danger = true
        
        return params
      }

      const result1 = buildParams({
        visited_only: true,
        transboundary: false,
        danger: true
      })

      expect(result1.visited).toBe(true)
      expect(result1.danger).toBe(true)
      expect(result1.transboundary).toBeUndefined()
    })
  })

  describe('String Filters', () => {
    it('should only include non-empty strings', () => {
      const buildParams = (filters) => {
        const params = {}
        
        if (filters.country) params.country = filters.country
        if (filters.category) params.category = filters.category
        if (filters.search) params.search = filters.search
        
        return params
      }

      const result = buildParams({
        country: '中国',
        category: '',
        search: '长城'
      })

      expect(result.country).toBe('中国')
      expect(result.search).toBe('长城')
      expect(result.category).toBeUndefined()
    })
  })
})
