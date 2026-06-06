<template>
  <el-table :data="routes" style="width: 100%" v-loading="loading">
    <el-table-column prop="path_pattern" label="Path" />
    <el-table-column prop="methods" label="Methods">
      <template #default="{ row }">
        <el-tag v-for="m in row.methods" :key="m" size="small" style="margin-right: 4px">{{ m }}</el-tag>
      </template>
    </el-table-column>
    <el-table-column prop="upstream_url" label="Upstream" />
    <el-table-column label="Rate Limit">
      <template #default="{ row }">
        <span v-if="row.rate_limit">{{ row.rate_limit.algorithm }} ({{ row.rate_limit.requests_per_window }}/{{ row.rate_limit.window_seconds }}s)</span>
        <span v-else style="color: #909399">None</span>
      </template>
    </el-table-column>
    <el-table-column label="Circuit Breaker" width="120">
      <template #default="{ row }">
        <el-tag :type="row.circuit_breaker_enabled ? 'success' : 'info'" size="small">
          {{ row.circuit_breaker_enabled ? 'On' : 'Off' }}
        </el-tag>
      </template>
    </el-table-column>
    <el-table-column label="Actions" width="160">
      <template #default="{ row }">
        <el-button size="small" @click="$emit('edit', row)">Edit</el-button>
        <el-button size="small" type="danger" @click="$emit('delete', row.id)">Delete</el-button>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup lang="ts">
import type { RouteConfig } from '../../api/routes'

defineProps<{ routes: RouteConfig[]; loading: boolean }>()
defineEmits<{ edit: [route: RouteConfig]; delete: [id: string] }>()
</script>
