<template>
  <el-menu-item 
    v-if="!menu.children || menu.children.length === 0" 
    :index="menu.path"
  >
    <el-icon v-if="menu.meta.icon"><component :is="getIconComponent(menu.meta.icon)" /></el-icon>
    <span>{{ menu.meta.title }}</span>
  </el-menu-item>
  
  <el-sub-menu 
    v-else 
    :index="menu.path"
  >
    <template #title>
      <el-icon v-if="menu.meta.icon"><component :is="getIconComponent(menu.meta.icon)" /></el-icon>
      <span>{{ menu.meta.title }}</span>
    </template>
    
    <sidebar-menu-item
      v-for="child in menu.children"
      :key="child.path"
      :menu="child"
    />
  </el-sub-menu>
</template>

<script setup>
import { defineProps, computed } from 'vue'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

defineProps({
  menu: {
    type: Object,
    required: true
  }
})

// 获取图标组件
const getIconComponent = (iconName) => {
  return ElementPlusIconsVue[iconName] || ElementPlusIconsVue['Menu']
}
</script>

<style scoped>
</style>
