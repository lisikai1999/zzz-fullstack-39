<template>
  <div style="display: flex; align-items: center; justify-content: space-between; width: 100%">
    <h3 style="margin: 0">{{ pageTitle }}</h3>
    <div style="display: flex; align-items: center; gap: 8px">
      <el-tag :type="connected ? 'success' : 'danger'" size="small">
        {{ connected ? 'Live' : 'Disconnected' }}
      </el-tag>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useMonitoringStore } from '../../stores/monitoring'

const route = useRoute()
const monitoringStore = useMonitoringStore()
const connected = computed(() => monitoringStore.connected)

const pageTitle = computed(() => {
  switch (route.name) {
    case 'dashboard': return 'Monitoring Dashboard'
    case 'routes': return 'Route Configuration'
    case 'tenants': return 'Tenant Management'
    default: return 'API Gateway'
  }
})
</script>
