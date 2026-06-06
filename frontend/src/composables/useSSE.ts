import { ref, onMounted, onUnmounted } from 'vue'

export function useSSE(url: string, onMessage: (event: string, data: any) => void) {
  const connected = ref(false)
  let eventSource: EventSource | null = null
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null

  function connect() {
    eventSource = new EventSource(url)

    eventSource.onopen = () => {
      connected.value = true
    }

    eventSource.addEventListener('metrics', (event: MessageEvent) => {
      onMessage('metrics', JSON.parse(event.data))
    })

    eventSource.onerror = () => {
      connected.value = false
      eventSource?.close()
      eventSource = null
      reconnectTimer = setTimeout(connect, 3000)
    }
  }

  onMounted(connect)

  onUnmounted(() => {
    eventSource?.close()
    if (reconnectTimer) clearTimeout(reconnectTimer)
  })

  return { connected }
}
