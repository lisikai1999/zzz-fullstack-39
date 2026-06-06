<template>
  <el-dialog :model-value="visible" title="Quota Usage" @close="$emit('close')" width="400px">
    <div v-if="usage" style="padding: 20px 0">
      <h4 style="margin-bottom: 16px">Daily Usage ({{ usage.date }})</h4>
      <el-progress
        :percentage="dailyPercent"
        :color="dailyPercent > 80 ? '#f56c6c' : '#409eff'"
      />
      <p style="margin-top: 4px; font-size: 12px; color: #909399">{{ usage.daily_used }} / {{ dailyLimit }}</p>

      <h4 style="margin: 24px 0 16px">Monthly Usage ({{ usage.month }})</h4>
      <el-progress
        :percentage="monthlyPercent"
        :color="monthlyPercent > 80 ? '#f56c6c' : '#409eff'"
      />
      <p style="margin-top: 4px; font-size: 12px; color: #909399">{{ usage.monthly_used }} / {{ monthlyLimit }}</p>
    </div>
    <div v-else style="text-align: center; padding: 40px">
      <el-text type="info">No usage data</el-text>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { TenantUsage } from '../../api/tenants'

const props = defineProps<{
  visible: boolean
  usage?: TenantUsage | null
  dailyLimit: number
  monthlyLimit: number
}>()
defineEmits<{ close: [] }>()

const dailyPercent = computed(() =>
  props.usage ? Math.min(100, (props.usage.daily_used / props.dailyLimit) * 100) : 0
)
const monthlyPercent = computed(() =>
  props.usage ? Math.min(100, (props.usage.monthly_used / props.monthlyLimit) * 100) : 0
)
</script>
