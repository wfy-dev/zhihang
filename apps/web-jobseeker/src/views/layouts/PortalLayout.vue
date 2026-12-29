<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ChatDotRound,
  DataLine,
  DataAnalysis,
  Document,
  Expand,
  Fold,
  House,
  MagicStick,
  Opportunity,
  User,
  FolderOpened,
} from '@element-plus/icons-vue'
import { clearSession, getSession } from '../../services/auth'
import logoImage from '../../assets/logo.png'
import AIMockInterviewButton from '../../components/AIMockInterviewButton.vue'
import JobseekerAgentChat from '../../components/JobseekerAgentChat.vue'

const router = useRouter()
const route = useRoute()
const collapsed = ref(false)

const menuItems = [
  { index: '/app/home', label: '首页仪表盘', icon: House },
  { index: '/app/jobs', label: '岗位投递', icon: Opportunity },
  { index: '/app/employment-agent', label: '就业智能体', icon: MagicStick },
  { index: '/app/interview', label: '智能面试联调', icon: ChatDotRound },
  { index: '/app/community', label: '通知中心', icon: Document },
  { index: '/app/career', label: '待办中心', icon: DataAnalysis },
  { index: '/app/learning', label: '学习推荐', icon: DataLine },
  { index: '/app/profile', label: '简历与画像', icon: User },
  { index: '/app/data-claim', label: '数据认领与激活', icon: FolderOpened },
]

const activePath = computed(() => route.path)
const pageTitle = computed(() => String(route.meta.title || '职航'))
const currentUsername = computed(() => getSession()?.user.username || '用户')
const productHomeHref = '/'

const agentChatVisible = ref(false)

const handleSelect = (path: string) => router.push(path)
const handleLogout = async () => {
  clearSession()
  ElMessage.success('已退出登录')
  await router.push('/login')
}
</script>

<template>
  <el-container class="portal-layout">
    <el-aside class="portal-aside" :class="{ 'is-collapsed': collapsed }" :width="collapsed ? '72px' : '246px'">
      <div class="brand">
        <img class="brand-mark" :src="logoImage" alt="职航" />
        <span v-if="!collapsed" class="brand-copy">
          <strong>职航</strong>
          <small>求职者端</small>
        </span>
      </div>
      <el-menu
        :default-active="activePath"
        class="menu"
        :collapse="collapsed"
        @select="handleSelect"
      >
        <el-menu-item v-for="item in menuItems" :key="item.index" :index="item.index">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </el-menu-item>
      </el-menu>
      <el-button text circle class="collapse-btn" :aria-label="collapsed ? '展开导航' : '收起导航'" @click="collapsed = !collapsed">
        <el-icon><component :is="collapsed ? Expand : Fold" /></el-icon>
      </el-button>
    </el-aside>

    <el-container>
      <el-header class="portal-header">
        <div class="title-wrap">
          <span>Career Navigator</span>
          <h2>{{ pageTitle }}</h2>
        </div>
        <div class="header-actions">
          <a class="product-home-link" :href="productHomeHref">产品首页</a>
          <el-tooltip content="打开求职者助手" placement="bottom">
            <el-button class="agent-entry-button" :class="{ 'is-active': agentChatVisible }" @click="agentChatVisible = true">
              <el-icon><MagicStick /></el-icon>
              <span class="agent-entry-text">对话智能体</span>
            </el-button>
          </el-tooltip>
          <span class="user-name">{{ currentUsername }}</span>
          <el-button text @click="handleLogout">退出登录</el-button>
        </div>
      </el-header>
      <el-main class="portal-main">
        <RouterView v-slot="{ Component }">
          <Transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </Transition>
        </RouterView>
      </el-main>

      <!-- 悬浮AI面试按钮 -->
      <AIMockInterviewButton />

      <!-- 对话智能体抽屉 -->
      <JobseekerAgentChat v-model="agentChatVisible" />
    </el-container>
  </el-container>
</template>

<style scoped>
.portal-layout {
  min-height: 100vh;
  background: transparent;
  position: relative;
  isolation: isolate;
  font-family:
    "Alibaba PuHuiTi 3.0", "MiSans", "HarmonyOS Sans SC", "PingFang SC", -apple-system,
    BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.portal-aside {
  position: sticky;
  top: 0;
  height: 100vh;
  border-right: 1px solid rgba(37, 99, 255, 0.14);
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.94) 0%, rgba(246, 250, 255, 0.86) 100%),
    linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 184, 169, 0.07));
  backdrop-filter: blur(18px);
  transition: width var(--zh-motion-base) var(--zh-easing-standard);
  display: flex;
  flex-direction: column;
  padding: 12px 12px 0;
  box-shadow: 14px 0 34px rgba(28, 42, 75, 0.07);
  overflow: hidden;
}

.brand {
  min-height: 58px;
  padding: 8px 6px 16px;
  font-weight: 700;
  color: var(--zh-color-text-primary);
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand::after {
  content: '';
  position: absolute;
  left: 4px;
  right: 4px;
  bottom: 0;
  height: 1px;
  background: linear-gradient(90deg, rgba(37, 99, 255, 0.35), rgba(0, 184, 169, 0));
}

.brand-mark {
  width: 38px;
  height: 38px;
  display: block;
  object-fit: contain;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 12px 24px rgba(37, 99, 255, 0.16);
  flex: 0 0 auto;
}

.brand-copy {
  display: grid;
  gap: 2px;
  min-width: 0;
}

.brand-copy strong {
  font-size: 17px;
  line-height: 1.2;
  font-weight: 900;
}

.brand-copy small {
  color: var(--zh-color-text-secondary);
  font-size: 12px;
  font-weight: 600;
}

.menu {
  flex: 1;
  border-right: none;
  background: transparent;
  padding-top: 10px;
}

.menu :deep(.el-menu) {
  border-right: none;
  background: transparent;
}

.menu :deep(.el-menu-item) {
  height: 46px;
  margin: 5px 0;
  border-radius: 12px;
  color: var(--zh-color-text-secondary);
  position: relative;
  transition:
    background-color var(--zh-motion-fast) var(--zh-easing-standard),
    color var(--zh-motion-fast) var(--zh-easing-standard),
    transform var(--zh-motion-fast) var(--zh-easing-standard);
}

.menu :deep(.el-menu-item .el-icon) {
  color: inherit;
  font-size: 17px;
}

.menu :deep(.el-menu-item:hover) {
  background: rgba(37, 99, 255, 0.07);
  color: var(--zh-color-text-primary);
  transform: translateX(2px);
}

.menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, rgba(37, 99, 255, 0.13), rgba(0, 184, 169, 0.11));
  color: var(--zh-color-primary-strong);
  font-weight: 800;
  box-shadow: inset 0 0 0 1px rgba(37, 99, 255, 0.1);
}

.menu :deep(.el-menu-item.is-active::before) {
  content: '';
  position: absolute;
  left: 8px;
  width: 3px;
  height: 18px;
  border-radius: 999px;
  background: var(--zh-gradient-brand-main);
}

.collapse-btn {
  width: 36px;
  height: 36px;
  margin: 12px auto 18px;
  border-radius: 999px;
  color: var(--zh-color-primary-strong);
  background: rgba(255, 255, 255, 0.8);
  box-shadow: 0 8px 18px rgba(28, 42, 75, 0.08);
}

.collapse-btn:hover {
  background: var(--zh-color-primary-soft);
}

.portal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 10px 10px 0;
  min-height: 64px;
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.82);
  backdrop-filter: blur(18px);
  padding: 0 18px;
  box-shadow: 0 12px 28px rgba(28, 42, 75, 0.06);
}

.title-wrap {
  display: grid;
  gap: 2px;
}

.title-wrap span {
  color: var(--zh-color-text-tertiary);
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
}

.portal-header h2 {
  margin: 0;
  color: var(--zh-color-text-primary);
  font-size: 20px;
  font-weight: 900;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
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

.agent-entry-button {
  position: relative;
  height: 38px;
  padding: 0 14px;
  border: 0;
  overflow: hidden;
  color: #fff;
  font-weight: 800;
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.96), rgba(0, 184, 169, 0.94));
  box-shadow: 0 12px 26px rgba(37, 99, 255, 0.2);
  transition:
    transform var(--zh-motion-fast) var(--zh-easing-standard),
    box-shadow var(--zh-motion-fast) var(--zh-easing-standard),
    filter var(--zh-motion-fast) var(--zh-easing-standard);
}

.agent-entry-button::before {
  content: '';
  position: absolute;
  inset: -40% 70% -40% -20%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.42), transparent);
  transform: translateX(-100%);
  animation: agent-sheen 3.8s var(--zh-easing-standard) infinite;
}

.agent-entry-button :deep(span),
.agent-entry-button :deep(.el-icon) {
  position: relative;
  z-index: 1;
}

.agent-entry-button:hover,
.agent-entry-button.is-active {
  transform: translateY(-1px);
  filter: saturate(1.08);
  box-shadow: 0 16px 32px rgba(37, 99, 255, 0.25);
}

.agent-entry-text {
  margin-left: 6px;
}

.user-name {
  color: var(--zh-color-text-secondary);
  font-size: 13px;
  border-radius: 999px;
  border: 1px solid rgba(37, 99, 255, 0.18);
  background: rgba(255, 255, 255, 0.7);
  padding: 6px 10px;
}

.portal-main {
  background: transparent;
  padding: 14px 10px 18px;
}

.page-fade-enter-active,
.page-fade-leave-active {
  transition:
    opacity var(--zh-motion-slow) var(--zh-easing-standard),
    transform var(--zh-motion-slow) var(--zh-easing-standard);
}

.page-fade-enter-from,
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

@keyframes agent-sheen {
  0% {
    transform: translateX(-120%);
  }
  45%,
  100% {
    transform: translateX(240%);
  }
}

@media (max-width: 900px) {
  .portal-aside {
    width: 76px !important;
  }

  .brand-copy,
  .menu :deep(.el-menu-item span) {
    display: none;
  }

  .portal-header {
    margin: 8px 8px 0;
    padding: 0 12px;
  }

  .portal-main {
    padding: 10px 8px 12px;
  }
}

@media (max-width: 680px) {
  .agent-entry-button {
    width: 38px;
    padding: 0;
  }

  .agent-entry-text,
  .user-name {
    display: none;
  }
}
</style>
