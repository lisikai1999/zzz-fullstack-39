import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { MetricsSummary, TimeSeriesPoint, CircuitBreakerStatus } from '../api/monitoring'

export const useMonitoringStore = defineStore('monitoring', () => {
  const summary = ref<MetricsSummary>({
    total_requests: 0,
    total_rejections: 0,
    rejection_rate: 0,
    requests_per_second: 0,
    window_seconds: 60,
    timestamp: 0,
  })
  const timeSeries = ref<TimeSeriesPoint[]>([])
  const circuitBreakers = ref<CircuitBreakerStatus[]>([])
  const connected = ref(false)

  let eventSource: EventSource | null = null

  function connect() {
    if (eventSource) return
    eventSource = new EventSource('/api/monitoring/stream')

    eventSource.addEventListener('metrics', (event: MessageEvent) => {
      const data = JSON.parse(event.data)
      if (data.summary) summary.value = data.summary
      if (data.time_series) timeSeries.value = data.time_series
      if (data.circuit_breakers) circuitBreakers.value = data.circuit_breakers
    })

    eventSource.onopen = () => {
      connected.value = true
    }

    eventSource.onerror = () => {
      connected.value = false
      disconnect()
      setTimeout(connect, 3000)
    }
  }

  function disconnect() {
    if (eventSource) {
      eventSource.close()
      eventSource = null
    }
    connected.value = false
  }

  return { summary, timeSeries, circuitBreakers, connected, connect, disconnect }
})
