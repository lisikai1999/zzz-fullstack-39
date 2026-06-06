import { defineStore } from 'pinia'
import { ref } from 'vue'
import { routesApi, type RouteConfig } from '../api/routes'

export const useRoutesStore = defineStore('routes', () => {
  const routes = ref<RouteConfig[]>([])
  const loading = ref(false)

  async function fetchRoutes() {
    loading.value = true
    try {
      const { data } = await routesApi.list()
      routes.value = data
    } finally {
      loading.value = false
    }
  }

  async function createRoute(route: RouteConfig) {
    const { data } = await routesApi.create(route)
    routes.value.push(data)
    return data
  }

  async function updateRoute(id: string, route: RouteConfig) {
    const { data } = await routesApi.update(id, route)
    const idx = routes.value.findIndex(r => r.id === id)
    if (idx >= 0) routes.value[idx] = data
    return data
  }

  async function deleteRoute(id: string) {
    await routesApi.delete(id)
    routes.value = routes.value.filter(r => r.id !== id)
  }

  return { routes, loading, fetchRoutes, createRoute, updateRoute, deleteRoute }
})
