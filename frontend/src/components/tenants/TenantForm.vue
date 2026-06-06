<template>
  <el-dialog :model-value="visible" :title="isEdit ? 'Edit Tenant' : 'New Tenant'" @close="$emit('close')" width="500px">
    <el-form :model="form" label-width="140px">
      <el-form-item label="Name">
        <el-input v-model="form.name" />
      </el-form-item>
      <el-form-item label="API Key">
        <el-input v-model="form.api_key" :disabled="isEdit" placeholder="Auto-generated if empty" />
      </el-form-item>
      <el-form-item label="Priority">
        <el-select v-model="form.priority">
          <el-option label="Low (1)" :value="1" />
          <el-option label="Normal (5)" :value="5" />
          <el-option label="High (10)" :value="10" />
          <el-option label="Critical (20)" :value="20" />
        </el-select>
      </el-form-item>
      <el-form-item label="Daily Limit">
        <el-input-number v-model="form.quota.daily_limit" :min="1" />
      </el-form-item>
      <el-form-item label="Monthly Limit">
        <el-input-number v-model="form.quota.monthly_limit" :min="1" />
      </el-form-item>
      <el-form-item label="Enabled">
        <el-switch v-model="form.enabled" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('close')">Cancel</el-button>
      <el-button type="primary" @click="$emit('submit', form)">{{ isEdit ? 'Update' : 'Create' }}</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import type { Tenant } from '../../api/tenants'

const props = defineProps<{ visible: boolean; tenant?: Tenant | null }>()
defineEmits<{ close: []; submit: [tenant: Tenant] }>()

const isEdit = computed(() => !!props.tenant?.id)

const form = ref<Tenant>({
  name: '',
  api_key: '',
  priority: 5,
  quota: { daily_limit: 1000, monthly_limit: 30000 },
  enabled: true,
  fallback_response: null,
})

watch(() => props.tenant, (t) => {
  if (t) {
    form.value = { ...t, quota: { ...t.quota } }
  } else {
    form.value = {
      name: '',
      api_key: '',
      priority: 5,
      quota: { daily_limit: 1000, monthly_limit: 30000 },
      enabled: true,
      fallback_response: null,
    }
  }
}, { immediate: true })
</script>
