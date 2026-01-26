import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5001',
        changeOrigin: true
      },
      '/llm': {
        target: 'http://127.0.0.1:5001',
        changeOrigin: true
      },
      // 代理 heritage API 路径
      '^/heritage/(sites|categories|years|visit-years|stats|countries|country-stats|visit-stats-by-year|export|admin)': {
        target: 'http://127.0.0.1:5001',
        changeOrigin: true
      },
      // 只代理 fund API 路径，不代理 /fund/exchange, /fund/otc 等前端路由
      '^/fund/(funds|nav|returns|period-return|period-return-batch|year-return|month-return|filter-options|available-categories|available-currencies|export|health|holdings)': {
        target: 'http://127.0.0.1:5001',
        changeOrigin: true
      },
    }
  }
})
