import axios from 'axios'

const ADMIN_TOKEN = localStorage.getItem('admin_token') || 'changeme-admin-token'

const client = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

client.interceptors.request.use((config) => {
  if (config.url?.startsWith('/management')) {
    config.headers.Authorization = `Bearer ${ADMIN_TOKEN}`
  }
  return config
})

export function setAdminToken(token: string) {
  localStorage.setItem('admin_token', token)
}

export default client
