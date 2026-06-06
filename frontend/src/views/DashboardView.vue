<template>
  <div>
    <MetricsSummary style="margin-bottom: 24px" />
    <el-row :gutter="16">
      <el-col :span="12">
        <el-card>
          <TrafficChart />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <RejectionRateChart />
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="24">
        <CircuitBreakerPanel />
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import { useMonitoringStore } from '../stores/monitoring'
import MetricsSummary from '../components/monitoring/MetricsSummary.vue'
import TrafficChart from '../components/monitoring/TrafficChart.vue'
import RejectionRateChart from '../components/monitoring/RejectionRateChart.vue'
import CircuitBreakerPanel from '../components/monitoring/CircuitBreakerPanel.vue'

const store = useMonitoringStore()

onMounted(() => {
  store.connect()
})

onUnmounted(() => {
  store.disconnect()
})
</script>
