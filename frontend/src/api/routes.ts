import client from './client'

export interface RateLimitRule {
  algorithm: string
  requests_per_window: number
  window_seconds: number
  burst_size?: number
  refill_rate?: number
}

export interface CircuitBreakerRule {
  failure_rate_threshold: number
  slow_call_rate_threshold: number
  slow_call_duration_seconds: number
  window_size: number
  wait_duration_open_seconds: number
  permitted_calls_half_open: number
}

export interface RouteConfig {
  id?: string
  path_pattern: string
  methods: string[]
  upstream_url: string
  rate_limit?: RateLimitRule | null
  circuit_breaker_enabled: boolean
  circuit_breaker?: CircuitBreakerRule | null
  timeout_seconds: number
  strip_prefix?: string
}

export const routesApi = {
  list: () => client.get<RouteConfig[]>('/management/routes'),
  create: (route: RouteConfig) => client.post<RouteConfig>('/management/routes', route),
  update: (id: string, route: RouteConfig) => client.put<RouteConfig>(`/management/routes/${id}`, route),
  delete: (id: string) => client.delete(`/management/routes/${id}`),
}
