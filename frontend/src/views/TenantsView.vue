<template>
  <div>
    <div style="margin-bottom: 16px; display: flex; justify-content: flex-end">
      <el-button type="primary" @click="openForm(null)">Add Tenant</el-button>
    </div>

    <TenantList
      :tenants="store.tenants"
      :loading="store.loading"
      @edit="openForm"
      @delete="handleDelete"
      @usage="showUsage"
    />

    <TenantForm
      :visible="formVisible"
      :tenant="editingTenant"
      @close="formVisible = false"
      @submit="handleSubmit"
    />

    <QuotaDisplay
      :visible="usageVisible"
      :usage="currentUsage"
      :daily-limit="currentTenantDailyLimit"
      :monthly-limit="currentTenantMonthlyLimit"
      @close="usageVisible = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useTenantsStore } from '../stores/tenants'
import type { Tenant, TenantUsage } from '../api/tenants'
import TenantList from '../components/tenants/TenantList.vue'
import TenantForm from '../components/tenants/TenantForm.vue'
import QuotaDisplay from '../components/tenants/QuotaDisplay.vue'

const store = useTenantsStore()
const formVisible = ref(false)
const usageVisible = ref(false)
const editingTenant = ref<Tenant | null>(null)
const currentUsage = ref<TenantUsage | null>(null)
const currentTenantDailyLimit = ref(1000)
const currentTenantMonthlyLimit = ref(30000)

onMounted(() => {
  store.fetchTenants()
})

function openForm(tenant: Tenant | null) {
  editingTenant.value = tenant
  formVisible.value = true
}

async function handleSubmit(tenant: Tenant) {
  try {
    if (tenant.id) {
      await store.updateTenant(tenant.id, tenant)
      ElMessage.success('Tenant updated')
    } else {
      await store.createTenant(tenant)
      ElMessage.success('Tenant created')
    }
    formVisible.value = false
  } catch (e) {
    ElMessage.error('Operation failed')
  }
}

async function handleDelete(id: string) {
  await ElMessageBox.confirm('Delete this tenant?', 'Confirm')
  await store.deleteTenant(id)
  ElMessage.success('Tenant deleted')
}

async function showUsage(id: string) {
  const tenant = store.tenants.find(t => t.id === id)
  if (tenant) {
    currentTenantDailyLimit.value = tenant.quota.daily_limit
    currentTenantMonthlyLimit.value = tenant.quota.monthly_limit
  }
  const usage = await store.fetchUsage(id)
  currentUsage.value = usage
  usageVisible.value = true
}
</script>
