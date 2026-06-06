<template>
  <el-row :gutter="16">
    <el-col :span="6">
      <el-statistic title="Requests/sec" :value="summary.requests_per_second" :precision="1" />
    </el-col>
    <el-col :span="6">
      <el-statistic title="Total Requests" :value="summary.total_requests" />
    </el-col>
    <el-col :span="6">
      <el-statistic title="Rejections" :value="summary.total_rejections" />
    </el-col>
    <el-col :span="6">
      <el-statistic title="Rejection Rate" :value="rejectionPercent" suffix="%" :precision="2" />
    </el-col>
  </el-row>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useMonitoringStore } from '../../stores/monitoring'

const store = useMonitoringStore()
const summary = computed(() => store.summary)
const rejectionPercent = computed(() => (store.summary.rejection_rate * 100).toFixed(2))
</script>
