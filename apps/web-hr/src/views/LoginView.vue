<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowRight,
  Briefcase,
  Check,
  Lock,
  Message,
  OfficeBuilding,
  Phone,
  Search,
  TrendCharts,
  User,
} from '@element-plus/icons-vue'

import { loginWithPassword, registerHrWithPassword, saveSession } from '../services/auth'
import logoImage from '../assets/logo.png'

const router = useRouter()
const loading = ref(false)
const activeTab = ref<'login' | 'register'>('login')
const loginForm = ref({
  account: '',
  password: '',
})
const registerForm = ref({
  username: '',
  email: '',
  phone: '',
  password: '',
  confirmPassword: '',
})
const productHomeHref = (() => {
  const { protocol, hostname, port } = window.location
  const productPort = port === '5174' || port === '5175' ? '5173' : '5174'
  return `${protocol}//${hostname}:${productPort}/`
})()

const handleLogin = async () => {
  if (!loginForm.value.account.trim() || !loginForm.value.password) {
    ElMessage.warning('请填写账号和密码')
    return
  }
  loading.value = true
  try {
    const response = await loginWithPassword(loginForm.value.account.trim(), loginForm.value.password)
    saveSession(response)
    ElMessage.success('登录成功')
    await router.push('/recruit')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '登录失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  const username = registerForm.value.username.trim()
  const email = registerForm.value.email.trim()
  const phone = registerForm.value.phone.trim()
  const password = registerForm.value.password
  const confirmPassword = registerForm.value.confirmPassword

  if (!username) {
    ElMessage.warning('请填写用户名')
    return
  }
  if (password.length < 6) {
    ElMessage.warning('密码至少 6 位')
    return
  }
  if (password !== confirmPassword) {
    ElMessage.warning('两次输入的密码不一致')
    return
  }
  if (!email && !phone) {
    ElMessage.warning('请至少填写邮箱或手机号')
    return
  }

  loading.value = true
  try {
    const response = await registerHrWithPassword({
      username,
      password,
      email: email || undefined,
      phone: phone || undefined,
    })
    saveSession(response)
    ElMessage.success('注册成功，已自动登录')
    await router.push('/recruit')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '注册失败，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="portal-login hr-login">
    <header class="login-topbar">
      <a class="brand-lockup" :href="productHomeHref" aria-label="职航产品首页">
        <img :src="logoImage" alt="职航" />
        <span>
          <strong>职航</strong>
          <small>企业 HR 端</small>
        </span>
      </a>
      <div class="topbar-tags" aria-hidden="true">
        <span>招聘中台</span>
        <span>岗位发布</span>
        <span>人才筛选</span>
        <span>招聘洞察</span>
      </div>
      <a class="product-link" :href="productHomeHref">产品首页</a>
    </header>

    <section class="login-layout">
      <section class="login-story" aria-label="HR 端能力概览">
        <p class="eyebrow">Recruiting Center</p>
        <h1>把岗位、人才和决策节奏放到同一张屏</h1>
        <p class="stage-lede">企业 HR 登录后可以发布岗位、解析招聘需求、筛选候选人并查看招聘效果，团队的每一步都更可追踪</p>

        <div class="story-board" aria-hidden="true">
          <div class="board-head">
            <span><img :src="logoImage" alt="" />Hiring Pipeline</span>
            <b>Live</b>
          </div>
          <div class="pipeline-track">
            <div class="pipeline-node active">
              <el-icon><Briefcase /></el-icon>
              <span>岗位草稿</span>
              <strong>12</strong>
            </div>
            <div class="pipeline-node">
              <el-icon><Search /></el-icon>
              <span>AI 初筛</span>
              <strong>48</strong>
            </div>
            <div class="pipeline-node">
              <el-icon><TrendCharts /></el-icon>
              <span>面试推进</span>
              <strong>16</strong>
            </div>
          </div>
          <div class="insight-line">
            <span>Quality Score</span>
            <strong>88%</strong>
            <i></i>
          </div>
        </div>
      </section>

      <section class="auth-panel" aria-label="HR账号中心">
        <div class="auth-head">
          <img :src="logoImage" alt="职航" />
          <div>
            <p class="eyebrow">Account Center</p>
            <h2>企业 HR 账号中心</h2>
          </div>
        </div>

        <el-tabs v-model="activeTab" stretch class="auth-tabs">
          <el-tab-pane label="登录" name="login">
            <el-form label-position="top" class="auth-form">
              <el-form-item label="账号">
                <el-input v-model="loginForm.account" :prefix-icon="User" placeholder="用户名 / 邮箱 / 手机号" />
              </el-form-item>
              <el-form-item label="密码">
                <el-input
                  v-model="loginForm.password"
                  :prefix-icon="Lock"
                  type="password"
                  show-password
                  placeholder="请输入密码"
                  @keyup.enter="handleLogin"
                />
              </el-form-item>
              <el-button type="primary" :loading="loading" class="submit-btn" @click="handleLogin">
                <span>进入 HR 工作台</span>
                <el-icon><ArrowRight /></el-icon>
              </el-button>
            </el-form>
          </el-tab-pane>

          <el-tab-pane label="注册" name="register">
            <el-form label-position="top" class="auth-form">
              <el-form-item label="用户名">
                <el-input v-model="registerForm.username" :prefix-icon="OfficeBuilding" placeholder="请输入企业 HR 用户名" />
              </el-form-item>
              <div class="form-grid">
                <el-form-item label="邮箱">
                  <el-input v-model="registerForm.email" :prefix-icon="Message" placeholder="可选" />
                </el-form-item>
                <el-form-item label="手机号">
                  <el-input v-model="registerForm.phone" :prefix-icon="Phone" placeholder="可选" />
                </el-form-item>
              </div>
              <el-form-item label="密码">
                <el-input
                  v-model="registerForm.password"
                  :prefix-icon="Lock"
                  type="password"
                  show-password
                  placeholder="至少 6 位"
                />
              </el-form-item>
              <el-form-item label="确认密码">
                <el-input
                  v-model="registerForm.confirmPassword"
                  :prefix-icon="Check"
                  type="password"
                  show-password
                  placeholder="再次输入密码"
                  @keyup.enter="handleRegister"
                />
              </el-form-item>
              <el-button type="primary" :loading="loading" class="submit-btn" @click="handleRegister">
                <span>注册 HR 账号</span>
                <el-icon><ArrowRight /></el-icon>
              </el-button>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </section>
    </section>
  </main>
</template>

<style scoped>
.portal-login {
  --brand: #2563ff;
  --brand-deep: #1746c7;
  --cyan: #00b8a9;
  --ink: #13213a;
  --muted: #63718c;
  --display-font: var(
    --zh-font-display,
    "Alimama DongFangDaKai",
    "TsangerYuYangT W05",
    "Source Han Serif SC",
    "Noto Serif CJK SC",
    "Songti SC",
    "STSong",
    "PingFang SC",
    serif
  );
  --display-gradient: var(--zh-gradient-display-text, linear-gradient(128deg, #0d1b36 0%, #1746c7 48%, #009a8f 100%));
  min-height: 100vh;
  display: grid;
  grid-template-rows: auto 1fr;
  color: var(--ink);
  background:
    radial-gradient(circle at 78% 8%, rgba(0, 184, 169, 0.16), transparent 30%),
    radial-gradient(circle at 12% 18%, rgba(37, 99, 255, 0.14), transparent 34%),
    linear-gradient(180deg, #f8fbff 0%, #eef5ff 52%, #ffffff 100%);
  position: relative;
  overflow: hidden;
  font-family:
    "Alibaba PuHuiTi 3.0", "MiSans", "HarmonyOS Sans SC", "PingFang SC", -apple-system,
    BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.portal-login::before {
  content: "";
  position: absolute;
  inset: 0;
  background:
    linear-gradient(90deg, rgba(37, 99, 255, 0.055) 1px, transparent 1px),
    linear-gradient(0deg, rgba(37, 99, 255, 0.045) 1px, transparent 1px);
  background-size: 86px 86px;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.78), transparent 82%);
  pointer-events: none;
}

.login-topbar {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  min-height: 76px;
  padding: 14px clamp(18px, 5vw, 60px);
  border-bottom: 1px solid rgba(37, 99, 255, 0.12);
  background: rgba(255, 255, 255, 0.82);
  backdrop-filter: blur(22px);
}

.brand-lockup,
.auth-head,
.board-head span {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-lockup img,
.auth-head img,
.board-head img {
  width: 44px;
  height: 44px;
  object-fit: contain;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 10px 24px rgba(37, 99, 255, 0.14);
}

.brand-lockup span {
  display: grid;
  gap: 3px;
}

.brand-lockup strong {
  color: var(--ink);
  font-size: 22px;
  line-height: 1;
  font-weight: 900;
}

.brand-lockup small,
.product-link {
  color: var(--muted);
  font-size: 13px;
  font-weight: 800;
}

.topbar-tags {
  flex: 1;
  display: flex;
  justify-content: center;
  gap: 10px;
  min-width: 0;
}

.topbar-tags span {
  display: inline-flex;
  align-items: center;
  min-height: 34px;
  padding: 0 12px;
  border: 1px solid rgba(37, 99, 255, 0.12);
  border-radius: 999px;
  color: #52627d;
  background: rgba(255, 255, 255, 0.58);
  font-size: 13px;
  font-weight: 850;
  white-space: nowrap;
}

.product-link {
  display: inline-flex;
  align-items: center;
  min-height: 40px;
  padding: 0 15px;
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.7);
}

.login-layout {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(390px, 460px);
  gap: clamp(30px, 5vw, 76px);
  align-items: center;
  width: min(1280px, 100%);
  margin: 0 auto;
  padding: clamp(34px, 6vw, 78px) clamp(18px, 5vw, 60px);
}

.login-story {
  display: grid;
  gap: 22px;
}

.eyebrow {
  margin: 0;
  color: var(--brand-deep);
  font-size: 12px;
  font-weight: 950;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.login-story h1 {
  max-width: 780px;
  margin: 0;
  font-family: var(--display-font);
  font-size: clamp(38px, 4.8vw, 58px);
  font-weight: 800;
  line-height: 1.14;
  letter-spacing: 0;
  text-wrap: balance;
  background: var(--display-gradient);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
  text-shadow: var(--zh-shadow-display-text, 0 18px 38px rgba(23, 70, 199, 0.14));
}

.login-story h1::after {
  content: "";
  display: block;
  width: clamp(86px, 15vw, 154px);
  height: 5px;
  margin-top: 18px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--brand) 0%, var(--cyan) 70%, rgba(0, 184, 169, 0) 100%);
  box-shadow: 0 10px 24px rgba(37, 99, 255, 0.18);
}

.stage-lede {
  max-width: 660px;
  margin: 0;
  color: var(--muted);
  font-size: 18px;
  line-height: 1.78;
}

.story-board {
  width: min(680px, 100%);
  display: grid;
  gap: 14px;
  padding: 18px;
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 26px;
  background:
    linear-gradient(145deg, rgba(255, 255, 255, 0.92), rgba(239, 247, 255, 0.78)),
    radial-gradient(circle at 84% 20%, rgba(0, 184, 169, 0.12), transparent 34%);
  box-shadow: 0 26px 70px rgba(31, 59, 104, 0.13);
}

.board-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  min-height: 50px;
  color: var(--ink);
  font-weight: 900;
}

.board-head img {
  width: 34px;
  height: 34px;
  border-radius: 10px;
}

.board-head b {
  display: inline-flex;
  align-items: center;
  min-height: 30px;
  padding: 0 12px;
  border-radius: 999px;
  color: var(--brand-deep);
  background: rgba(37, 99, 255, 0.1);
  font-size: 12px;
}

.pipeline-track {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.pipeline-node {
  display: grid;
  gap: 10px;
  min-height: 154px;
  align-content: center;
  padding: 16px;
  border: 1px solid rgba(37, 99, 255, 0.11);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
}

.pipeline-node.active {
  background: rgba(0, 184, 169, 0.1);
}

.pipeline-node .el-icon {
  width: 46px;
  height: 46px;
  border-radius: 14px;
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  font-size: 22px;
}

.pipeline-node span {
  color: var(--muted);
  font-size: 13px;
  font-weight: 900;
}

.pipeline-node strong {
  color: var(--ink);
  font-size: 34px;
  line-height: 1;
}

.insight-line {
  display: grid;
  grid-template-columns: auto auto 1fr;
  align-items: center;
  gap: 14px;
  min-height: 62px;
  padding: 0 14px;
  border: 1px solid rgba(37, 99, 255, 0.11);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
}

.insight-line span {
  color: var(--muted);
  font-weight: 900;
}

.insight-line strong {
  color: var(--brand-deep);
  font-size: 28px;
}

.insight-line i {
  height: 10px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--brand), var(--cyan) 72%, rgba(37, 99, 255, 0.1));
}

.auth-panel {
  color: var(--ink);
  padding: 28px;
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 28px;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.97), rgba(247, 251, 255, 0.9)),
    #fff;
  box-shadow: 0 30px 82px rgba(31, 59, 104, 0.16);
}

.auth-head {
  margin-bottom: 24px;
}

.auth-head h2 {
  margin: 4px 0 0;
  color: var(--ink);
  font-family: var(--display-font);
  font-size: 30px;
  font-weight: 800;
  line-height: 1.18;
  letter-spacing: 0;
}

.auth-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 1px;
  background: #dce7f8;
}

.auth-tabs :deep(.el-tabs__item) {
  height: 42px;
  color: #64728f;
  font-weight: 900;
}

.auth-tabs :deep(.el-tabs__item.is-active) {
  color: var(--brand-deep);
}

.auth-tabs :deep(.el-tabs__active-bar) {
  height: 3px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--brand), var(--cyan));
}

.auth-form {
  display: grid;
  gap: 2px;
  padding-top: 10px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.auth-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.auth-form :deep(.el-form-item__label) {
  min-height: 22px;
  display: inline-flex;
  align-items: center;
  color: #263653;
  font-weight: 900;
  line-height: 1.2;
}

.auth-form :deep(.el-input__wrapper) {
  min-height: 50px;
  border-radius: 14px !important;
  background: #f8fbff !important;
  box-shadow: inset 0 0 0 1px #dce7f8 !important;
}

.auth-form :deep(.el-input__inner) {
  height: 50px;
  line-height: 50px;
  color: var(--ink);
  font-weight: 800;
}

.auth-form :deep(.el-input__prefix) {
  color: var(--brand-deep);
}

.submit-btn {
  width: 100%;
  min-height: 52px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: 0;
  border-radius: 14px;
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  box-shadow: 0 18px 38px rgba(37, 99, 255, 0.22);
  font-weight: 950;
}

@media (max-width: 1020px) {
  .login-layout {
    grid-template-columns: 1fr;
  }

  .auth-panel {
    width: min(520px, 100%);
  }
}

@media (max-width: 640px) {
  .login-topbar {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }

  .topbar-tags {
    width: 100%;
    justify-content: flex-start;
    flex-wrap: wrap;
  }

  .product-link {
    width: 100%;
    justify-content: center;
  }

  .login-layout {
    padding: 24px 14px 34px;
  }

  .login-story h1 {
    font-size: 36px;
    line-height: 1.16;
  }

  .stage-lede {
    font-size: 16px;
  }

  .pipeline-track,
  .form-grid,
  .insight-line {
    grid-template-columns: 1fr;
  }

  .insight-line {
    padding: 14px;
  }

  .auth-panel {
    padding: 20px;
  }
}
</style>
