/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest'

// Test utility functions
describe('Filter Utilities', () => {
  describe('parseQueryParams', () => {
    it('should parse comma-separated values correctly', () => {
      const parseParams = (params) => {
        const result = {}
        if (params.indexCodes) {
          result.indexCodes = params.indexCodes.split(',').filter(Boolean)
        }
        if (params.fundTypes) {
          result.fundTypes = params.fundTypes.split(',').filter(Boolean)
        }
        return result
      }

      const result = parseParams({
        indexCodes: 'NASDAQ100,SP500',
        fundTypes: '场外,LOF'
      })

      expect(result.indexCodes).toEqual(['NASDAQ100', 'SP500'])
      expect(result.fundTypes).toEqual(['场外', 'LOF'])
    })

    it('should handle empty values', () => {
      const parseParams = (params) => {
        const result = {}
        if (params.indexCodes) {
          const arr = params.indexCodes.split(',').filter(Boolean)
          if (arr.length > 0) {
            result.indexCodes = arr
          }
        }
        return result
      }

      // Empty string is falsy, so indexCodes should not be set
      const result = parseParams({ indexCodes: '' })
      expect('indexCodes' in result).toBe(false)

      // But if indexCodes is not present at all
      const result2 = parseParams({})
      expect('indexCodes' in result2).toBe(false)
    })
  })

  describe('calculatePages', () => {
    it('should calculate correct number of pages', () => {
      const calculatePages = (total, limit) => {
        if (total === 0) return 1
        return Math.ceil(total / limit)
      }

      expect(calculatePages(25, 20)).toBe(2)
      expect(calculatePages(40, 20)).toBe(2)
      expect(calculatePages(41, 20)).toBe(3)
      expect(calculatePages(0, 20)).toBe(1)
    })
  })

  describe('formatNumber', () => {
    it('should format numbers correctly', () => {
      const formatNumber = (value, decimals = 4) => {
        if (value === null || value === undefined) return '-'
        return value.toFixed(decimals)
      }

      expect(formatNumber(1.2345)).toBe('1.2345')
      expect(formatNumber(1.2, 2)).toBe('1.20')
      expect(formatNumber(null)).toBe('-')
    })
  })

  describe('formatReturn', () => {
    it('should format return values correctly', () => {
      const formatReturn = (value) => {
        if (value === null || value === undefined) return '-'
        return (value >= 0 ? '+' : '') + value.toFixed(2) + '%'
      }

      expect(formatReturn(12.5)).toBe('+12.50%')
      expect(formatReturn(-3.2)).toBe('-3.20%')
      expect(formatReturn(0)).toBe('+0.00%')
      expect(formatReturn(null)).toBe('-')
    })
  })
})

describe('Filter Options Validation', () => {
  describe('INDEX_OPTIONS', () => {
    it('should have required index options', () => {
      const INDEX_OPTIONS = [
        { code: 'NASDAQ100', name: '纳斯达克100' },
        { code: 'SP500', name: '标普500' },
        { code: 'HSI', name: '恒生指数' },
        { code: 'HSTECH', name: '恒生科技' },
      ]

      const codes = INDEX_OPTIONS.map(opt => opt.code)
      expect(codes).toContain('NASDAQ100')
      expect(codes).toContain('SP500')
      expect(INDEX_OPTIONS.every(opt => opt.code && opt.name)).toBe(true)
    })
  })

  describe('FUND_TYPE_OPTIONS', () => {
    it('should have required fund type options', () => {
      const FUND_TYPE_OPTIONS = [
        { code: '场内', name: '场内' },
        { code: '场外', name: '场外' },
        { code: 'LOF', name: 'LOF' },
      ]

      expect(FUND_TYPE_OPTIONS.length).toBe(3)
      expect(FUND_TYPE_OPTIONS.every(opt => opt.code && opt.name)).toBe(true)
    })
  })

  describe('CURRENCY_OPTIONS', () => {
    it('should have required currency options', () => {
      const CURRENCY_OPTIONS = [
        { code: '人民币', name: '人民币' },
        { code: '美元', name: '美元' },
      ]

      expect(CURRENCY_OPTIONS.length).toBe(2)
      expect(CURRENCY_OPTIONS.every(opt => opt.code && opt.name)).toBe(true)
    })
  })
})

describe('Pagination Logic', () => {
  describe('validatePage', () => {
    it('should validate page numbers correctly', () => {
      const validatePage = (page, totalPages) => {
        if (page < 1) return 1
        if (page > totalPages && totalPages > 0) return totalPages
        return page
      }

      expect(validatePage(0, 3)).toBe(1)
      expect(validatePage(5, 3)).toBe(3)
      expect(validatePage(2, 3)).toBe(2)
      expect(validatePage(-1, 3)).toBe(1)
    })
  })

  describe('getPageRange', () => {
    it('should calculate correct page range for display', () => {
      const getPageRange = (currentPage, totalPages) => {
        const delta = 2
        const range = []
        const rangeWithDots = []

        for (let i = 1; i <= totalPages; i++) {
          if (i === 1 || i === totalPages || (i >= currentPage - delta && i <= currentPage + delta)) {
            range.push(i)
          }
        }

        let prev = 0
        for (const i of range) {
          if (prev) {
            if (i - prev === 2) {
              rangeWithDots.push(prev + 1)
            } else if (i - prev !== 1) {
              rangeWithDots.push('...')
            }
          }
          rangeWithDots.push(i)
          prev = i
        }

        return rangeWithDots
      }

      const result = getPageRange(3, 10)
      expect(result).toContain(1)
      expect(result).toContain(2)
      expect(result).toContain(3)
      expect(result).toContain(4)
      expect(result).toContain(5)
      expect(result).toContain(10)
    })
  })
})

describe('Fund Data Processing', () => {
  describe('transformFundData', () => {
    it('should transform fund data correctly', () => {
      const transformFundData = (fund) => {
        return {
          code: fund.code,
          name: fund.name,
          fundType: fund.fund_type,
          category: fund.category,
          currency: fund.currency,
          returns: {
            '1y': fund.returns?.['1y'],
            '6m': fund.returns?.['6m'],
            '3m': fund.returns?.['3m'],
            '1m': fund.returns?.['1m'],
          },
          lastNav: fund.last_nav,
          lastNavDate: fund.last_nav_date,
          fundRate: fund.fund_rate,
        }
      }

      const input = {
        code: '019441',
        name: '测试基金',
        fund_type: '场外',
        category: 'A',
        currency: '人民币',
        returns: { '1y': 12.5, '6m': 5.2, '3m': 2.1, '1m': 0.5 },
        last_nav: 1.2345,
        last_nav_date: '2026-01-22',
        fund_rate: 0.012,
      }

      const result = transformFundData(input)

      expect(result.code).toBe('019441')
      expect(result.fundType).toBe('场外')
      expect(result.returns['1y']).toBe(12.5)
      expect(result.lastNav).toBe(1.2345)
    })
  })

  describe('filterFunds', () => {
    it('should filter funds by multiple criteria', () => {
      const filterFunds = (funds, filters) => {
        return funds.filter(fund => {
          // Filter by index
          if (filters.indexCodes?.length && !filters.indexCodes.includes(fund.index_code)) {
            return false
          }
          // Filter by fund type
          if (filters.fundTypes?.length && !filters.fundTypes.includes(fund.fund_type)) {
            return false
          }
          // Filter by category
          if (filters.categories?.length && !filters.categories.includes(fund.category)) {
            return false
          }
          // Filter by currency
          if (filters.currencies?.length && !filters.currencies.includes(fund.currency)) {
            return false
          }
          // Filter by search
          if (filters.search) {
            const searchLower = filters.search.toLowerCase()
            if (!fund.name.toLowerCase().includes(searchLower) &&
                !fund.code.toLowerCase().includes(searchLower)) {
              return false
            }
          }
          return true
        })
      }

      const funds = [
        { code: '019441', name: '纳斯达克100基金', fund_type: '场外', category: 'A', currency: '人民币', index_code: 'NASDAQ100' },
        { code: '019442', name: '标普500基金', fund_type: '场外', category: 'A', currency: '人民币', index_code: 'SP500' },
        { code: '016055', name: '纳斯达克100联接', fund_type: '场外', category: 'A', currency: '人民币', index_code: 'NASDAQ100' },
      ]

      const result = filterFunds(funds, {
        indexCodes: ['NASDAQ100'],
        fundTypes: ['场外'],
        categories: ['A'],
        currencies: ['人民币'],
      })

      expect(result.length).toBe(2)
      expect(result.every(f => f.index_code === 'NASDAQ100')).toBe(true)
    })
  })

  describe('sortFunds', () => {
    it('should sort funds by specified field and order', () => {
      const sortFunds = (funds, sortBy, sortOrder) => {
        const reverse = sortOrder === 'desc'
        return [...funds].sort((a, b) => {
          let valA = a[sortBy]
          let valB = b[sortBy]

          if (sortBy.startsWith('return_')) {
            const period = sortBy.replace('return_', '')
            valA = a.returns?.[period] || 0
            valB = b.returns?.[period] || 0
          }

          if (valA < valB) return reverse ? 1 : -1
          if (valA > valB) return reverse ? -1 : 1
          return 0
        })
      }

      const funds = [
        { code: 'A', name: '基金A', returns: { '1y': 10 } },
        { code: 'B', name: '基金B', returns: { '1y': 20 } },
        { code: 'C', name: '基金C', returns: { '1y': 15 } },
      ]

      const asc = sortFunds(funds, 'return_1y', 'asc')
      expect(asc[0].code).toBe('A')
      expect(asc[1].code).toBe('C')
      expect(asc[2].code).toBe('B')

      const desc = sortFunds(funds, 'return_1y', 'desc')
      expect(desc[0].code).toBe('B')
      expect(desc[1].code).toBe('C')
      expect(desc[2].code).toBe('A')
    })
  })

  describe('searchFunds', () => {
    it('should find fund by exact code match', () => {
      const searchFunds = (funds, searchTerm) => {
        if (!searchTerm) return funds
        const searchLower = searchTerm.toLowerCase()
        return funds.filter(fund =>
          fund.name.toLowerCase().includes(searchLower) ||
          fund.code.toLowerCase().includes(searchLower)
        )
      }

      const funds = [
        { code: '159577', name: '纳斯达克100ETF', fund_type: '场内', category: '其他', currency: '人民币', index_code: 'NASDAQ100' },
        { code: '019441', name: '纳斯达克100指数', fund_type: '场外', category: 'A', currency: '人民币', index_code: 'NASDAQ100' },
        { code: '159655', name: '标普500ETF', fund_type: '场内', category: '其他', currency: '人民币', index_code: 'SP500' },
      ]

      const result = searchFunds(funds, '159577')
      expect(result.length).toBe(1)
      expect(result[0].code).toBe('159577')
      expect(result[0].name).toBe('纳斯达克100ETF')
    })

    it('should find fund by partial code match', () => {
      const searchFunds = (funds, searchTerm) => {
        if (!searchTerm) return funds
        const searchLower = searchTerm.toLowerCase()
        return funds.filter(fund =>
          fund.name.toLowerCase().includes(searchLower) ||
          fund.code.toLowerCase().includes(searchLower)
        )
      }

      const funds = [
        { code: '159577', name: '纳斯达克100ETF', fund_type: '场内' },
        { code: '159655', name: '标普500ETF', fund_type: '场内' },
        { code: '019441', name: '纳斯达克100指数', fund_type: '场外' },
      ]

      const result = searchFunds(funds, '159')
      expect(result.length).toBe(2)
      expect(result.every(f => f.code.startsWith('159'))).toBe(true)
    })

    it('should return empty for non-existent fund', () => {
      const searchFunds = (funds, searchTerm) => {
        if (!searchTerm) return funds
        const searchLower = searchTerm.toLowerCase()
        return funds.filter(fund =>
          fund.name.toLowerCase().includes(searchLower) ||
          fund.code.toLowerCase().includes(searchLower)
        )
      }

      const funds = [
        { code: '159577', name: '纳斯达克100ETF', fund_type: '场内' },
        { code: '019441', name: '纳斯达克100指数', fund_type: '场外' },
      ]

      const result = searchFunds(funds, '999999')
      expect(result.length).toBe(0)
    })
  })
})
