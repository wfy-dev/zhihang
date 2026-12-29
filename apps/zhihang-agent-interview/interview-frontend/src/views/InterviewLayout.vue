<template>
  <el-container class="layout-container">
    <el-aside width="240px" class="sidebar-container">
      <div class="sidebar-title">
        <span class="brand-logo">⚓</span>
        <span class="brand-text">职航求职工作台</span>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        background-color="transparent"
        text-color="#63718c"
        active-text-color="#ffffff"
        class="zh-sidebar-menu"
      >
        <el-menu-item index="/interview/resume">
          <el-icon><Document /></el-icon>
          <span>我的简历</span>
        </el-menu-item>
        <el-menu-item index="/interview/room">
          <el-icon><VideoCamera /></el-icon>
          <span>模拟面试厅</span>
        </el-menu-item>
        <el-menu-item index="/interview/history">
          <el-icon><Clock /></el-icon>
          <span>历史面试记录</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="layout-header">
        <div class="user-info">
          <span>欢迎您，用户 {{ userEmail }}</span>
        </div>
      </el-header>
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref } from 'vue';
import { Document, VideoCamera, Clock } from '@element-plus/icons-vue';

const userEmail = ref('2214348074@qq.com'); // 实际开发中从localStorage或Pinia获取
</script>

<style scoped>
/* ============================================================
   职航专属深色侧边栏美化组件样式 (VIS 规范)
   ============================================================ */
.layout-container {
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

.sidebar-container {
  /* 🌟 修改为淡蓝色微渐变背景 */
  background: linear-gradient(180deg, #edf2f9 0%, #e4ecf7 100%) !important;
  border-right: 1px solid rgba(37, 99, 255, 0.1) !important; /* 淡淡的蓝色右边框 */
  box-shadow: 4px 0 16px rgba(13, 27, 54, 0.04);
  display: flex;
  flex-direction: column;
}

/* 侧边栏品牌区 */
.sidebar-title {
  padding: 24px 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid rgba(37, 99, 255, 0.08);
}
.brand-logo {
  font-size: 20px;
}
.brand-text {
  font-size: 16px;
  font-weight: 800;
  letter-spacing: 0.05em;
  color: #1e3a8a; /* 品牌海军蓝 */
}

/* 菜单容器透明化，让子项独立显示 */
.zh-sidebar-menu {
  border-right: none !important;
  margin-top: 12px;
}

/* 每一个菜单子项美化 (使用 :deep() 穿透 scoped CSS) */
:deep(.el-menu-item) {
  height: 52px !important;
  line-height: 52px !important;
  margin: 6px 12px !important; /* 留出两边，做悬浮胶囊感 */
  border-radius: 10px !important; /* 圆角 10px */
  color: #475569 !important; /* 未激活时的优雅灰蓝 */
  font-weight: 600 !important;
  transition: all 0.2s ease !important;
}

/* 鼠标悬停态：变白并轻微右移 */
:deep(.el-menu-item:hover) {
  color: #2563ff !important;
  background-color: rgba(255, 255, 255, 0.6) !important;
  transform: translateX(4px);
}

/* 🌟 菜单激活态：纯白底色衬托品牌蓝，自带精致悬浮阴影 */
:deep(.el-menu-item.is-active) {
  color: #2563ff !important;
  background-color: #ffffff !important;
  font-weight: 700 !important;
  box-shadow: 0 4px 12px rgba(37, 99, 255, 0.12) !important;
}

/* 图标与文字样式微调 */
:deep(.el-menu-item .el-icon) {
  margin-right: 12px !important;
  font-size: 18px;
  color: #475569 !important;
  transition: transform 0.2s ease, color 0.2s ease;
}

:deep(.el-menu-item:hover .el-icon) {
  color: #2563ff !important;
  transform: scale(1.1); /* 图标悬停轻微放大 */
}

:deep(.el-menu-item.is-active .el-icon) {
  color: #2563ff !important;
}

/* 顶部导航栏美化 */
.layout-header {
  background: var(--gradient-card-soft);
  border-bottom: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 24px;
  backdrop-filter: blur(10px);
  box-shadow: var(--shadow-soft);
}

.user-info {
  color: var(--ink);
  font-weight: 600;
  font-size: 14px;
}

/* 主内容区域 */
.layout-main {
  background: var(--gradient-bg-light);
  padding: 0;
  overflow-y: auto;
}
</style>
