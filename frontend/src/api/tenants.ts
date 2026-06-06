import client from './client'

export interface QuotaConfig {
  daily_limit: number
  monthly_limit: number
}

export interface Tenant {
  id?: string
  name: string
  api_key: string
  priority: number
  quota: QuotaConfig
  enabled: boolean
  fallback_response?: Record<string, any> | null
}

export interface TenantUsage {
  tenant_id: string
  daily_used: number
  monthly_used: number
  date: string
  month: string
}

export const tenantsApi = {
  list: () => client.get<Tenant[]>('/management/tenants'),
  create: (tenant: Tenant) => client.post<Tenant>('/management/tenants', tenant),
  update: (id: string, tenant: Tenant) => client.put<Tenant>(`/management/tenants/${id}`, tenant),
  delete: (id: string) => client.delete(`/management/tenants/${id}`),
  getUsage: (id: string) => client.get<TenantUsage>(`/management/tenants/${id}/usage`),
}
