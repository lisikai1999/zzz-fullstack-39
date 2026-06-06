<template>
  <el-card>
    <template #header>Circuit Breakers</template>
    <div v-if="circuitBreakers.length === 0" style="color: #909399; text-align: center; padding: 20px">
      No circuit breakers registered
    </div>
    <div v-for="cb in circuitBreakers" :key="cb.service_id" style="margin-bottom: 12px">
      <div style="display: flex; align-items: center; justify-content: space-between">
        <span style="font-size: 13px; font-weight: 500">{{ cb.service_id }}</span>
        <el-tag :type="stateType(cb.state)" size="small">{{ cb.state }}</el-tag>
      </div>
      <el-progress
        :percentage="statePercentage(cb.state)"
        :color="stateColor(cb.state)"
        :show-text="false"
        style="margin-top: 4px"
      />
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useMonitoringStore } from '../../stores/monitoring'

const store = useMonitoringStore()
const circuitBreakers = computed(() => store.circuitBreakers)

function stateType(state: string) {
  switch (state) {
    case 'closed': return 'success'
    case 'open': return 'danger'
    case 'half_open': return 'warning'
    default: return 'info'
  }
}

function stateColor(state: string) {
  switch (state) {
    case 'closed': return '#67c23a'
    case 'open': return '#f56c6c'
    case 'half_open': return '#e6a23c'
    default: return '#909399'
  }
}

function statePercentage(state: string) {
  switch (state) {
    case 'closed': return 100
    case 'open': return 100
    case 'half_open': return 50
    default: return 0
  }
}
</script>
