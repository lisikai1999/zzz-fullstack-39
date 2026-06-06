<template>
  <el-dialog :model-value="visible" :title="isEdit ? 'Edit Route' : 'New Route'" @close="$emit('close')" width="650px">
    <el-form :model="form" label-width="160px">
      <el-form-item label="Path Pattern">
        <el-input v-model="form.path_pattern" placeholder="/api/users/{id}" />
      </el-form-item>
      <el-form-item label="Methods">
        <el-select v-model="form.methods" multiple placeholder="Select methods">
          <el-option v-for="m in allMethods" :key="m" :label="m" :value="m" />
        </el-select>
      </el-form-item>
      <el-form-item label="Upstream URL">
        <el-input v-model="form.upstream_url" placeholder="http://service:8080" />
      </el-form-item>
      <el-form-item label="Timeout (s)">
        <el-input-number v-model="form.timeout_seconds" :min="1" :max="300" />
      </el-form-item>
      <el-form-item label="Strip Prefix">
        <el-input v-model="form.strip_prefix" placeholder="/api" />
      </el-form-item>

      <el-divider>Rate Limiting</el-divider>
      <el-form-item label="Enable">
        <el-switch v-model="rateLimitEnabled" />
      </el-form-item>
      <template v-if="rateLimitEnabled">
        <RateLimitConfig v-model="form.rate_limit" />
      </template>

      <el-divider>Circuit Breaker</el-divider>
      <el-form-item label="Enable">
        <el-switch v-model="form.circuit_breaker_enabled" />
      </el-form-item>
      <template v-if="form.circuit_breaker_enabled">
        <el-form-item label="Failure Rate Threshold">
          <el-slider v-model="cbConfig.failure_rate_threshold" :min="0" :max="1" :step="0.05" :show-tooltip="true" />
        </el-form-item>
        <el-form-item label="Slow Call Threshold">
          <el-slider v-model="cbConfig.slow_call_rate_threshold" :min="0" :max="1" :step="0.05" />
        </el-form-item>
        <el-form-item label="Slow Call Duration (s)">
          <el-input-number v-model="cbConfig.slow_call_duration_seconds" :min="0.5" :step="0.5" />
        </el-form-item>
        <el-form-item label="Window Size">
          <el-input-number v-model="cbConfig.window_size" :min="10" :max="1000" />
        </el-form-item>
        <el-form-item label="Open Wait (s)">
          <el-input-number v-model="cbConfig.wait_duration_open_seconds" :min="1" :max="600" />
        </el-form-item>
        <el-form-item label="Half-Open Probes">
          <el-input-number v-model="cbConfig.permitted_calls_half_open" :min="1" :max="20" />
        </el-form-item>
      </template>
    </el-form>
    <template #footer>
      <el-button @click="$emit('close')">Cancel</el-button>
      <el-button type="primary" @click="handleSubmit">{{ isEdit ? 'Update' : 'Create' }}</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch, computed } from 'vue'
import type { RouteConfig, CircuitBreakerRule } from '../../api/routes'
import RateLimitConfig from './RateLimitConfig.vue'

const props = defineProps<{ visible: boolean; route?: RouteConfig | null }>()
const emit = defineEmits<{ close: []; submit: [route: RouteConfig] }>()

const allMethods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']
const isEdit = computed(() => !!props.route?.id)
const rateLimitEnabled = ref(false)

const defaultCbConfig: CircuitBreakerRule = {
  failure_rate_threshold: 0.5,
  slow_call_rate_threshold: 0.8,
  slow_call_duration_seconds: 5.0,
  window_size: 100,
  wait_duration_open_seconds: 60,
  permitted_calls_half_open: 3,
}

const form = ref<RouteConfig>({
  path_pattern: '',
  methods: ['GET'],
  upstream_url: '',
  timeout_seconds: 30,
  strip_prefix: '',
  circuit_breaker_enabled: true,
  circuit_breaker: null,
  rate_limit: null,
})

const cbConfig = reactive<CircuitBreakerRule>({ ...defaultCbConfig })

watch(() => props.route, (r) => {
  if (r) {
    form.value = { ...r }
    rateLimitEnabled.value = !!r.rate_limit
    if (r.circuit_breaker) {
      Object.assign(cbConfig, r.circuit_breaker)
    } else {
      Object.assign(cbConfig, defaultCbConfig)
    }
  } else {
    form.value = {
      path_pattern: '',
      methods: ['GET'],
      upstream_url: '',
      timeout_seconds: 30,
      strip_prefix: '',
      circuit_breaker_enabled: true,
      circuit_breaker: null,
      rate_limit: null,
    }
    Object.assign(cbConfig, defaultCbConfig)
    rateLimitEnabled.value = false
  }
}, { immediate: true })

function handleSubmit() {
  if (!rateLimitEnabled.value) {
    form.value.rate_limit = null
  }
  if (form.value.circuit_breaker_enabled) {
    form.value.circuit_breaker = { ...cbConfig }
  } else {
    form.value.circuit_breaker = null
  }
  emit('submit', { ...form.value })
}
</script>
