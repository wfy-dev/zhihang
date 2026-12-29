<template>
  <div class="sidebar-container">
    <div class="logo">
      <img :src="logoImage" alt="职航 Admin" class="logo-img" />
    </div>

    <el-menu
      :default-active="activeMenu"
      :unique-opened="true"
      background-color="transparent"
      text-color="var(--zh-text-regular)"
      active-text-color="var(--zh-color-primary)"
      router
      class="sidebar-menu"
    >
      <!-- 动态菜单 -->
      <sidebar-menu-item
        v-for="menu in permissionStore.sidebarMenus"
        :key="menu.path"
        :menu="menu"
      />
    </el-menu>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { usePermissionStore } from '../store/permission'
import { House } from '@element-plus/icons-vue'
import SidebarMenuItem from './SidebarMenuItem.vue'
import logoImage from '../assets/images/logo.png'

const route = useRoute()
const permissionStore = usePermissionStore()

// 自动高亮当前激活的菜单
const activeMenu = computed(() => route.path)
</script>

<style scoped>
.sidebar-container {
  height: 100vh;
  width: 220px;
  background: transparent;
  border-right: none;
  display: flex;
  flex-direction: column;
}
.logo {
  height: 92px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid rgba(37, 99, 255, 0.16);
  padding: 14px 12px;
  background: transparent;
}

.logo-img {
  width: 56px;
  height: 56px;
  object-fit: contain;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.72);
  transition:
    transform var(--zh-motion-base) var(--zh-easing-standard),
    filter var(--zh-motion-base) var(--zh-easing-standard);
  filter: drop-shadow(0 10px 22px rgba(37, 99, 255, 0.18));
}

.logo-img:hover {
  transform: translateY(-2px) scale(1.04);
}

.el-menu {
  border-right: none;
}

.sidebar-menu {
  flex: 1;
  padding: 12px 10px 18px;
  overflow-y: auto;
}

.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  height: 44px;
  margin: 5px 0;
  border-radius: 12px;
  color: var(--zh-text-regular);
  transition:
    background-color var(--zh-motion-fast) var(--zh-easing-standard),
    color var(--zh-motion-fast) var(--zh-easing-standard),
    transform var(--zh-motion-fast) var(--zh-easing-standard);
}

.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background: rgba(37, 99, 255, 0.07);
  color: var(--zh-text-primary);
  transform: translateX(2px);
}

.sidebar-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, rgba(37, 99, 255, 0.13), rgba(0, 184, 169, 0.11));
  color: var(--zh-color-primary-strong);
  font-weight: 800;
  box-shadow: inset 0 0 0 1px rgba(37, 99, 255, 0.1);
}

.sidebar-menu :deep(.el-icon) {
  font-size: 17px;
}
</style>
