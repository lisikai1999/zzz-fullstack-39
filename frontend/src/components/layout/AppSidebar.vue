<template>
  <div style="padding: 20px 0">
    <h2 style="color: #fff; margin: 0 0 30px 20px; font-size: 18px">API Gateway</h2>
    <el-menu
      :default-active="route.path"
      router
      background-color="#1d1e1f"
      text-color="#bfcbd9"
      active-text-color="#409eff"
    >
      <el-menu-item index="/">
        <el-icon><Monitor /></el-icon>
        <span>Dashboard</span>
      </el-menu-item>
      <el-menu-item index="/routes">
        <el-icon><Connection /></el-icon>
        <span>Routes</span>
      </el-menu-item>
      <el-menu-item index="/tenants">
        <el-icon><User /></el-icon>
        <span>Tenants</span>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
import { Monitor, Connection, User } from '@element-plus/icons-vue'

const route = useRoute()
</script>
