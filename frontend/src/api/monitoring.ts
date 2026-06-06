import client from './client'

export interface MetricsSummary {
  total_requests: number
  total_rejections: number
  rejection_rate: number
  requests_per_second: number
  window_seconds: number
  timestamp: number
}

export interface TimeSeriesPoint {
  timestamp: number
  requests: number
  rejections: number
}

export interface CircuitBreakerStatus {
  service_id: string
  state: string
  opened_at?: string
  last_transition?: string
}

export const monitoringApi = {
  getMetrics: (window: number = 60) => client.get<MetricsSummary>('/monitoring/metrics', { params: { window } }),
  getTimeSeries: (window: number = 300) => client.get<TimeSeriesPoint[]>('/monitoring/time-series', { params: { window } }),
  getCircuitBreakers: () => client.get<CircuitBreakerStatus[]>('/monitoring/circuit-breakers'),
}
