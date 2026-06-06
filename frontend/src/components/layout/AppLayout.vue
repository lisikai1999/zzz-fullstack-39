<template>
  <el-container style="height: 100vh">
    <el-aside width="220px" style="background: #1d1e1f">
      <AppSidebar />
    </el-aside>
    <el-container>
      <el-header style="background: #fff; border-bottom: 1px solid #ebeef5; display: flex; align-items: center">
        <AppHeader />
      </el-header>
      <el-main style="background: #f5f7fa; padding: 20px">
        <slot />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import AppSidebar from './AppSidebar.vue'
import AppHeader from './AppHeader.vue'
</script>
