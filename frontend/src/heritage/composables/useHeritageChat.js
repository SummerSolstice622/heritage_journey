import { ref } from 'vue'

const API_BASE = import.meta.env.VITE_API_URL + '/llm'

export function useHeritageChat() {
  const content = ref('')
  const loading = ref(false)

  const fetchInfo = async (siteName, country, onChunk) => {
    if (!siteName || !country) return

    loading.value = true
    content.value = ''

    try {
      const response = await fetch(`${API_BASE}/heritage/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: siteName, country })
      })

      const reader = response.body.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6)
            if (data === '[DONE]') {
              return
            }
            content.value += data
            onChunk?.(data)
          }
        }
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
