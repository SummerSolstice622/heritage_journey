import { ref } from 'vue'

const API_BASE = import.meta.env.VITE_API_URL + '/llm'

export function useFundChat() {
  const content = ref('')
  const loading = ref(false)

  const fetchInfo = async (fundCode, fundName) => {
    if (!fundCode || !fundName) return

    loading.value = true
    content.value = ''

    try {
      const response = await fetch(`${API_BASE}/fund/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: fundCode, name: fundName })
      })

      const data = await response.json()
      if (data.success) {
        content.value = data.content || ''
      } else {
        content.value = '获取信息失败，请稍后重试。'
      }
    } catch (error) {
      console.error('LLM 请求失败:', error)
      content.value = '获取信息失败，请稍后重试。'
    } finally {
      loading.value = false
    }
  }

  return {
    content,
    loading,
    fetchInfo
  }
}
