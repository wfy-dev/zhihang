<template>
  <el-container class="layout-container">
    <el-aside width="220px" class="layout-sidebar">
      <sidebar />
    </el-aside>
    <el-container>
      <el-header class="layout-header">
        <div class="header-left">
          <img :src="logoImage" alt="职航" class="header-logo" />
          <div class="header-title">
            <span>Admin Console</span>
            <strong>职航管理系统</strong>
          </div>
        </div>
        <div class="header-right">
          <a class="product-home-link" :href="productHomeHref">产品首页</a>
          <el-dropdown @command="handleCommand">
            <span class="el-dropdown-link">
              {{ userStore.userInfo?.username || 'Admin' }}
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <Transition name="admin-page" mode="out-in">
            <component :is="Component" />
          </Transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { onMounted, ref } from 'vue'
import Sidebar from './Sidebar.vue'
import logoImage from '../assets/images/logo.png'

const router = useRouter()
const userStore = useUserStore()
const productHomeHref = (() => {
  const { protocol, hostname } = window.location
  return `${protocol}//${hostname}:5174/`
})()

onMounted(async () => {
  if (!userStore.userInfo) {
    try {
      await userStore.fetchUserInfo()
    } catch (e) {
      // 错误由拦截器处理
    }
  }
})

const handleCommand = async (command) => {
  if (command === 'logout') {
    await userStore.logout()
    router.push('/login')
  } else if (command === 'profile') {
    // router.push('/profile')
  }
}
</script>

<style scoped lang="scss">
.layout-container {
  height: 100vh;
  width: 100vw;
  background: transparent;
  overflow: hidden;

  .layout-sidebar {
    background:
      linear-gradient(180deg, rgba(255, 255, 255, 0.94), rgba(246, 250, 255, 0.88)),
      linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 184, 169, 0.07));
    border-right: 1px solid rgba(37, 99, 255, 0.14);
    box-shadow: 14px 0 34px rgba(28, 42, 75, 0.07);
    backdrop-filter: blur(18px);
    z-index: 10;

    .logo {
      height: 80px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 18px;
      font-weight: 600;
      color: var(--zh-text-primary);
      border-bottom: 1px solid var(--zh-border-color-light);
      background-color: var(--zh-bg-container);
      padding: 10px;

      .logo-img {
        max-width: 90%;
        max-height: 60px;
        object-fit: contain;
        transition: transform 0.3s ease;
      }

      .logo-img:hover {
        transform: scale(1.05);
      }
    }

    .el-menu-vertical {
      border-right: none;

      .el-menu-item {
        margin: 4px 8px;
        border-radius: 6px;
        height: 48px;
        line-height: 48px;

        &.is-active {
          background-color: var(--el-color-primary-light-9);
          font-weight: 500;
        }

        &:hover {
          background-color: var(--el-color-primary-light-9);
          color: var(--zh-color-primary);
        }
      }
    }
  }

  .layout-header {
    margin: 10px 10px 0;
    border: 1px solid rgba(37, 99, 255, 0.13);
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.82);
    box-shadow: 0 12px 28px rgba(28, 42, 75, 0.06);
    backdrop-filter: blur(18px);
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 18px;
    height: 64px;
    z-index: 9;

    .header-left {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .header-logo {
        height: 38px;
        width: 38px;
        border-radius: 12px;
        object-fit: contain;
        background: rgba(255, 255, 255, 0.72);
        filter: drop-shadow(0 8px 18px rgba(37, 99, 255, 0.14));
      }

      .header-title {
        display: grid;
        gap: 2px;

        span {
          color: var(--zh-text-secondary);
          font-size: 11px;
          font-weight: 700;
          text-transform: uppercase;
        }

        strong {
          color: var(--zh-text-primary);
          font-size: 18px;
          line-height: 1.2;
          font-weight: 900;
        }
      }
    }

    .header-right {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .product-home-link {
      display: inline-flex;
      align-items: center;
      min-height: 36px;
      padding: 0 12px;
      border: 1px solid rgba(37, 99, 255, 0.16);
      border-radius: 999px;
      color: var(--zh-color-primary-strong);
      background: rgba(255, 255, 255, 0.72);
      font-size: 13px;
      font-weight: 800;
    }

    .el-dropdown-link {
      cursor: pointer;
      color: var(--zh-color-primary-strong);
      font-weight: 700;
      display: flex;
      align-items: center;
      outline: none;
      border: 1px solid rgba(37, 99, 255, 0.18);
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.7);
      padding: 8px 12px;
    }
  }

  .layout-main {
    background: transparent;
    padding: 18px 10px 18px;
    overflow: auto;
  }

  .admin-page-enter-active,
  .admin-page-leave-active {
    transition:
      opacity var(--zh-motion-slow) var(--zh-easing-standard),
      transform var(--zh-motion-slow) var(--zh-easing-standard);
  }

  .admin-page-enter-from,
  .admin-page-leave-to {
    opacity: 0;
    transform: translateY(8px);
  }
}
</style>
