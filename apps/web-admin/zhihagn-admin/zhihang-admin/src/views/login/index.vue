<template>
  <main class="admin-login">
    <header class="login-topbar">
      <a class="brand-lockup" :href="productHomeHref" aria-label="职航产品首页">
        <img :src="logoImage" alt="职航" />
        <span>
          <strong>职航</strong>
          <small>管理端</small>
        </span>
      </a>
      <div class="topbar-tags" aria-hidden="true">
        <span>治理中枢</span>
        <span>审核风控</span>
        <span>数据认领</span>
        <span>系统运营</span>
      </div>
      <a class="product-link" :href="productHomeHref">产品首页</a>
    </header>

    <section class="login-layout">
      <section class="login-story" aria-label="后台治理中枢概览">
        <p class="eyebrow">Governance Center</p>
        <h1>审核、数据、风控和运营从这里接入</h1>
        <p class="stage-lede">
          管理端负责把企业、岗位、投诉、公共就业数据和 AI 质量治理串起来，让平台每天的异常都有清晰去处
        </p>

        <div class="story-board" aria-hidden="true">
          <div class="board-head">
            <span><img :src="logoImage" alt="" />Platform Control</span>
            <b>Live</b>
          </div>
          <div class="ops-grid">
            <div class="ops-cell active">
              <el-icon><Monitor /></el-icon>
              <span>系统健康</span>
              <strong>99.8%</strong>
            </div>
            <div class="ops-cell">
              <el-icon><DataAnalysis /></el-icon>
              <span>数据认领</span>
              <strong>126</strong>
            </div>
            <div class="ops-cell">
              <el-icon><Management /></el-icon>
              <span>审核待办</span>
              <strong>32</strong>
            </div>
            <div class="ops-cell risk">
              <el-icon><Warning /></el-icon>
              <span>风险复核</span>
              <strong>7</strong>
            </div>
          </div>
          <div class="audit-line">
            <span>AI 建议复核</span>
            <i></i>
            <strong>已开启</strong>
          </div>
        </div>
      </section>

      <section class="auth-panel" aria-label="管理员账号中心">
        <div class="auth-head">
          <img :src="logoImage" alt="职航" />
          <div>
            <p class="eyebrow">Secure Sign In</p>
            <h2>管理员账号中心</h2>
          </div>
        </div>

        <form class="login-form" @submit.prevent="handleLogin">
          <label class="field-group">
            <span>用户名</span>
            <div class="input-shell">
              <el-icon><User /></el-icon>
              <input v-model="loginForm.username" type="text" placeholder="请输入管理员账号" required />
            </div>
          </label>

          <label class="field-group">
            <span>密码</span>
            <div class="input-shell">
              <el-icon><Lock /></el-icon>
              <input v-model="loginForm.password" type="password" placeholder="请输入密码" required />
            </div>
          </label>

          <div class="form-options">
            <label class="remember-me">
              <input v-model="loginForm.remember" type="checkbox" />
              <span>记住登录状态</span>
            </label>
            <span class="security-note">权限校验中</span>
          </div>

          <button type="submit" class="submit-btn" :disabled="loading">
            <el-icon v-if="loading" class="loading-icon"><Loading /></el-icon>
            <span>{{ loading ? '登录中' : '进入治理后台' }}</span>
            <el-icon v-if="!loading"><ArrowRight /></el-icon>
          </button>
        </form>

        <footer class="login-footer">
          <span>© 2026 职航科技</span>
          <span>AI Powered Career</span>
        </footer>
      </section>
    </section>
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowRight, DataAnalysis, Loading, Lock, Management, Monitor, User, Warning } from '@element-plus/icons-vue'

import { useUserStore } from '../../store/user'
import logoImage from '../../assets/images/logo.png'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const productHomeHref = (() => {
  const { protocol, hostname } = window.location
  return `${protocol}//${hostname}:5174/`
})()
const loginForm = reactive({
  username: 'admin',
  password: 'admin123',
  remember: false,
})

const handleLogin = async () => {
  if (!loginForm.username || !loginForm.password) return

  loading.value = true
  try {
    await userStore.login(loginForm)
    router.push('/')
  } catch (error) {
    console.error('登录失败:', error)
    ElMessage.error(error.response?.data?.msg || error.message || '登录失败，请检查账号密码')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.admin-login {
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

.admin-login::before {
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
  width: min(700px, 100%);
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

.ops-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.ops-cell {
  display: grid;
  gap: 10px;
  min-height: 154px;
  align-content: center;
  padding: 16px;
  border: 1px solid rgba(37, 99, 255, 0.11);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
}

.ops-cell.active {
  background: rgba(0, 184, 169, 0.1);
}

.ops-cell.risk {
  background: rgba(244, 166, 41, 0.12);
}

.ops-cell .el-icon {
  width: 46px;
  height: 46px;
  border-radius: 14px;
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  font-size: 22px;
}

.ops-cell.risk .el-icon {
  background: linear-gradient(135deg, #f4a629 0%, #df7a22 100%);
}

.ops-cell span {
  color: var(--muted);
  font-size: 13px;
  font-weight: 900;
}

.ops-cell strong {
  color: var(--ink);
  font-size: 30px;
  line-height: 1;
}

.audit-line {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 14px;
  min-height: 62px;
  padding: 0 14px;
  border: 1px solid rgba(37, 99, 255, 0.11);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
}

.audit-line span {
  color: var(--muted);
  font-weight: 900;
}

.audit-line i {
  height: 10px;
  border-radius: 999px;
  background: linear-gradient(90deg, var(--brand), var(--cyan) 72%, rgba(37, 99, 255, 0.1));
}

.audit-line strong {
  color: var(--brand-deep);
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
  margin-bottom: 28px;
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

.login-form {
  display: grid;
  gap: 18px;
}

.field-group {
  display: grid;
  gap: 8px;
}

.field-group > span {
  color: #263653;
  font-size: 14px;
  font-weight: 900;
}

.input-shell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 52px;
  padding: 0 14px;
  border: 1px solid #dce7f8;
  border-radius: 14px;
  background: #f8fbff;
  transition:
    border-color 160ms cubic-bezier(0.2, 0, 0, 1),
    box-shadow 160ms cubic-bezier(0.2, 0, 0, 1);
}

.input-shell:focus-within {
  border-color: var(--brand);
  box-shadow: 0 0 0 3px rgba(37, 99, 255, 0.16);
}

.input-shell .el-icon {
  flex: 0 0 auto;
  color: var(--brand-deep);
  font-size: 18px;
}

.input-shell input {
  width: 100%;
  height: 50px;
  border: 0;
  outline: 0;
  color: var(--ink);
  background: transparent;
  font-size: 15px;
  font-weight: 800;
  line-height: 50px;
}

.input-shell input::placeholder {
  color: #93a2bd;
}

.form-options {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: #64728f;
  font-size: 13px;
  font-weight: 800;
}

.remember-me {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.remember-me input {
  width: 16px;
  height: 16px;
  accent-color: var(--brand);
}

.security-note {
  color: var(--brand-deep);
}

.submit-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 52px;
  border: 0;
  border-radius: 14px;
  color: #fff;
  background: linear-gradient(135deg, var(--brand) 0%, var(--cyan) 100%);
  box-shadow: 0 18px 38px rgba(37, 99, 255, 0.22);
  font-size: 15px;
  font-weight: 950;
  cursor: pointer;
  transition:
    transform 160ms cubic-bezier(0.2, 0, 0, 1),
    filter 160ms cubic-bezier(0.2, 0, 0, 1);
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  filter: brightness(1.02);
}

.submit-btn:disabled {
  cursor: wait;
  opacity: 0.78;
}

.loading-icon {
  animation: spin 1s linear infinite;
}

.login-footer {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-top: 26px;
  padding-top: 18px;
  border-top: 1px solid #dce7f8;
  color: #64728f;
  font-size: 12px;
  font-weight: 800;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 1020px) {
  .login-layout {
    grid-template-columns: 1fr;
  }

  .auth-panel {
    width: min(520px, 100%);
  }
}

@media (max-width: 720px) {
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

  .ops-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .audit-line,
  .form-options,
  .login-footer {
    align-items: flex-start;
    grid-template-columns: 1fr;
    flex-direction: column;
  }

  .audit-line {
    padding: 14px;
  }

  .auth-panel {
    padding: 20px;
  }
}

@media (max-width: 460px) {
  .ops-grid {
    grid-template-columns: 1fr;
  }
}
</style>
