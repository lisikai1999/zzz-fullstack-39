import { defineStore } from 'pinia'
import { ref } from 'vue'
import { tenantsApi, type Tenant, type TenantUsage } from '../api/tenants'

export const useTenantsStore = defineStore('tenants', () => {
  const tenants = ref<Tenant[]>([])
  const loading = ref(false)
  const usageMap = ref<Record<string, TenantUsage>>({})

  async function fetchTenants() {
    loading.value = true
    try {
      const { data } = await tenantsApi.list()
      tenants.value = data
    } finally {
      loading.value = false
    }
  }

  async function createTenant(tenant: Tenant) {
    const { data } = await tenantsApi.create(tenant)
    tenants.value.push(data)
    return data
  }

  async function updateTenant(id: string, tenant: Tenant) {
    const { data } = await tenantsApi.update(id, tenant)
    const idx = tenants.value.findIndex(t => t.id === id)
    if (idx >= 0) tenants.value[idx] = data
    return data
  }

  async function deleteTenant(id: string) {
    await tenantsApi.delete(id)
    tenants.value = tenants.value.filter(t => t.id !== id)
  }

  async function fetchUsage(id: string) {
    const { data } = await tenantsApi.getUsage(id)
    usageMap.value[id] = data
    return data
  }

  return { tenants, loading, usageMap, fetchTenants, createTenant, updateTenant, deleteTenant, fetchUsage }
})
