<template>
  <el-table :data="tenants" style="width: 100%" v-loading="loading">
    <el-table-column prop="name" label="Name" />
    <el-table-column prop="api_key" label="API Key" width="200">
      <template #default="{ row }">
        <code style="font-size: 11px">{{ row.api_key?.slice(0, 16) }}...</code>
      </template>
    </el-table-column>
    <el-table-column label="Priority" width="100">
      <template #default="{ row }">
        <el-tag :type="priorityType(row.priority)" size="small">{{ priorityLabel(row.priority) }}</el-tag>
      </template>
    </el-table-column>
    <el-table-column label="Daily Quota">
      <template #default="{ row }">{{ row.quota.daily_limit }}</template>
    </el-table-column>
    <el-table-column label="Monthly Quota">
      <template #default="{ row }">{{ row.quota.monthly_limit }}</template>
    </el-table-column>
    <el-table-column label="Status" width="80">
      <template #default="{ row }">
        <el-tag :type="row.enabled ? 'success' : 'danger'" size="small">
          {{ row.enabled ? 'Active' : 'Disabled' }}
        </el-tag>
      </template>
    </el-table-column>
    <el-table-column label="Actions" width="200">
      <template #default="{ row }">
        <el-button size="small" @click="$emit('edit', row)">Edit</el-button>
        <el-button size="small" @click="$emit('usage', row.id)">Usage</el-button>
        <el-button size="small" type="danger" @click="$emit('delete', row.id)">Delete</el-button>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup lang="ts">
import type { Tenant } from '../../api/tenants'

defineProps<{ tenants: Tenant[]; loading: boolean }>()
defineEmits<{ edit: [tenant: Tenant]; delete: [id: string]; usage: [id: string] }>()

function priorityType(priority: number) {
  if (priority >= 20) return 'danger'
  if (priority >= 10) return 'warning'
  if (priority >= 5) return ''
  return 'info'
}

function priorityLabel(priority: number) {
  if (priority >= 20) return 'Critical'
  if (priority >= 10) return 'High'
  if (priority >= 5) return 'Normal'
  return 'Low'
}
</script>
