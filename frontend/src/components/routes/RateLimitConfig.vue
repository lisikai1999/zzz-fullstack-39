<template>
  <div>
    <el-form-item label="Algorithm">
      <el-select v-model="model.algorithm" @change="onAlgorithmChange">
        <el-option label="Fixed Window" value="fixed_window" />
        <el-option label="Sliding Window Log" value="sliding_window_log" />
        <el-option label="Sliding Window Counter" value="sliding_window_counter" />
        <el-option label="Leaky Bucket" value="leaky_bucket" />
        <el-option label="Token Bucket" value="token_bucket" />
      </el-select>
    </el-form-item>
    <el-form-item label="Max Requests">
      <el-input-number v-model="model.requests_per_window" :min="1" />
    </el-form-item>
    <el-form-item label="Window (seconds)">
      <el-input-number v-model="model.window_seconds" :min="1" />
    </el-form-item>
    <el-form-item v-if="showBurst" label="Burst Size">
      <el-input-number v-model="model.burst_size" :min="1" />
    </el-form-item>
    <el-form-item v-if="showRefillRate" label="Refill/Leak Rate (req/s)">
      <el-input-number v-model="model.refill_rate" :min="0.1" :step="0.1" />
    </el-form-item>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import type { RateLimitRule } from '../../api/routes'

const props = defineProps<{ modelValue?: RateLimitRule | null }>()
const emit = defineEmits<{ 'update:modelValue': [rule: RateLimitRule] }>()

const model = reactive<RateLimitRule>({
  algorithm: props.modelValue?.algorithm || 'fixed_window',
  requests_per_window: props.modelValue?.requests_per_window || 100,
  window_seconds: props.modelValue?.window_seconds || 60,
  burst_size: props.modelValue?.burst_size || undefined,
  refill_rate: props.modelValue?.refill_rate || undefined,
})

const showBurst = computed(() => ['leaky_bucket', 'token_bucket'].includes(model.algorithm))
const showRefillRate = computed(() => ['leaky_bucket', 'token_bucket'].includes(model.algorithm))

function onAlgorithmChange() {
  if (!showBurst.value) {
    model.burst_size = undefined
    model.refill_rate = undefined
  }
}

watch(model, () => {
  emit('update:modelValue', { ...model })
}, { deep: true })
</script>
