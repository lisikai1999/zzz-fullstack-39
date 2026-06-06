<template>
  <div>
    <div style="margin-bottom: 16px; display: flex; justify-content: flex-end">
      <el-button type="primary" @click="openForm(null)">Add Route</el-button>
    </div>

    <RouteList
      :routes="store.routes"
      :loading="store.loading"
      @edit="openForm"
      @delete="handleDelete"
    />

    <RouteForm
      :visible="formVisible"
      :route="editingRoute"
      @close="formVisible = false"
      @submit="handleSubmit"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRoutesStore } from '../stores/routes'
import type { RouteConfig } from '../api/routes'
import RouteList from '../components/routes/RouteList.vue'
import RouteForm from '../components/routes/RouteForm.vue'

const store = useRoutesStore()
const formVisible = ref(false)
const editingRoute = ref<RouteConfig | null>(null)

onMounted(() => {
  store.fetchRoutes()
})

function openForm(route: RouteConfig | null) {
  editingRoute.value = route
  formVisible.value = true
}

async function handleSubmit(route: RouteConfig) {
  try {
    if (route.id) {
      await store.updateRoute(route.id, route)
      ElMessage.success('Route updated')
    } else {
      await store.createRoute(route)
      ElMessage.success('Route created')
    }
    formVisible.value = false
  } catch (e) {
    ElMessage.error('Operation failed')
  }
}

async function handleDelete(id: string) {
  await ElMessageBox.confirm('Delete this route?', 'Confirm')
  await store.deleteRoute(id)
  ElMessage.success('Route deleted')
}
</script>
