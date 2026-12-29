<template>
  <div class="login-wrapper">
    <div class="login-card">
      <h2>职航 AI 面试系统</h2>
      <p class="subtitle">请输入主系统注册的账号密码，验证身份并开启 3D 数字人面试舱。</p>

      <el-form :model="loginForm" label-position="top">
        <el-form-item label="用户名">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="安全密码">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>

        <div class="btn-group">
          <el-button type="primary" class="login-btn" @click="handleLogin">登录</el-button>
          <el-button type="success" class="reg-btn">注册</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { useInterviewStore } from '../store/interviewStore';

const router = useRouter();
const route = useRoute();
const store = useInterviewStore();

const loginForm = ref({
  username: '',
  password: ''
});

onMounted(() => {
  // 🌟 单点登录 (SSO) 自动跳转逻辑
  // 检查 URL 中是否携带了大项目传过来的登录参数
  const token = route.query.token;
  const userIdStr = route.query.userId;
  const username = route.query.username;

  if (token && userIdStr) {
    const userId = parseInt(userIdStr);
    if (!isNaN(userId)) {
      console.log("⚡ [SSO 自动登录] 捕获到主系统凭证:", { userId, username, token });
      
      // 写入 Pinia Store
      store.setUserInfo(userId, username || '2214348074@qq.com', token);
      
      // 写入本地缓存
      localStorage.setItem('user_id', String(userId));
      localStorage.setItem('username', username || '2214348074@qq.com');
      localStorage.setItem('token', token);
      
      // 直接跳转至考官大厅
      router.push('/interview/room');
    }
  }
});

const handleLogin = () => {
  // 这里可以加入真实的登录请求逻辑
  // 登录验证成功后的跳转逻辑
  console.log("登录成功，正在进入面试系统...");
  
  // 假设当前登录用户的 ID 为 1，如果在测试环境下输入了特定账号，可以在此处修改为真实的后台 user_id 或者后续依赖后端的逻辑
  // 注意：我们在后端路由 (interview_ws.py) 已增加了如果 user_id 为 1 自动反查 2214348074@qq.com 账户的功能
  // 我们同样可以通过用户名来在前端设置用户名等信息。
  const mockUserId = 1; // 在实际项目中，这应该从后端返回的 token 中解析出来，现在保持1作为兼容后端的兜底值。
  store.setUserInfo(mockUserId, loginForm.value.username || '2214348074@qq.com', 'mock_token');
  
  // 可以保存到 localStorage 以便全局使用
  localStorage.setItem('user_id', mockUserId);
  localStorage.setItem('username', loginForm.value.username || '2214348074@qq.com');

  console.log('用户信息已设置:', {
    userId: store.userId,
    username: store.username,
    isLoggedIn: store.isLoggedIn
  });

  // 成功后跳转到主框架系统 (面试舱准备页面)
  router.push('/interview/room');
};
</script>

<style scoped>
/* 渐变流光背景，融入环境软阴影与浮光 */
.login-wrapper {
  background: linear-gradient(135deg, #f0f4fa 0%, #e5eef9 50%, #f5f8ff 100%);
  height: 100vh;
  width: 100vw;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
  overflow: hidden;
}

/* 增加精致的背景光球，打破机械感，带来通透感 */
.login-wrapper::before,
.login-wrapper::after {
  content: '';
  position: absolute;
  border-radius: 50%;
  filter: blur(120px);
  z-index: 1;
  opacity: 0.6;
}
.login-wrapper::before {
  width: 400px;
  height: 400px;
  background: radial-gradient(circle, rgba(37, 99, 255, 0.15) 0%, rgba(37, 99, 255, 0) 70%);
  top: -100px;
  right: -100px;
}
.login-wrapper::after {
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(0, 184, 169, 0.12) 0%, rgba(0, 184, 169, 0) 70%);
  bottom: -150px;
  left: -150px;
}

/* 乳白玻璃拟态卡片 */
.login-card {
  position: relative;
  z-index: 10;
  background: rgba(255, 255, 255, 0.8) !important;
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.7) !important;
  padding: 48px 40px;
  border-radius: 24px;
  width: 420px;
  color: #13213a;
  text-align: center;
  box-shadow: 
    0 20px 40px -15px rgba(28, 42, 75, 0.08),
    0 0 1px 1px rgba(28, 42, 75, 0.02) !important;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.login-card:hover {
  transform: translateY(-2px);
  box-shadow: 
    0 30px 60px -20px rgba(28, 42, 75, 0.12),
    0 0 1px 1px rgba(28, 42, 75, 0.02) !important;
}

.login-card h2 {
  margin-top: 0;
  font-size: 26px;
  font-weight: 800;
  background: linear-gradient(135deg, #13213a 0%, #2563ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 8px;
}

.subtitle {
  color: #63718c;
  font-size: 13.5px;
  line-height: 1.6;
  margin-bottom: 32px;
  font-weight: 500;
}

.btn-group {
  display: flex;
  justify-content: space-between;
  margin-top: 36px;
}

.login-btn {
  width: 48%;
  height: 44px !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  background: #2563ff !important;
  border: none !important;
  box-shadow: 0 4px 12px rgba(37, 99, 255, 0.2) !important;
  transition: all 0.2s ease !important;
}
.login-btn:hover {
  background: #1d4ed8 !important;
  box-shadow: 0 6px 16px rgba(37, 99, 255, 0.3) !important;
  transform: translateY(-1px);
}

.reg-btn {
  width: 48%;
  height: 44px !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  background: #ffffff !important;
  border: 1px solid rgba(37, 99, 255, 0.15) !important;
  color: #63718c !important;
  box-shadow: 0 2px 6px rgba(28, 42, 75, 0.02) !important;
  transition: all 0.2s ease !important;
}
.reg-btn:hover {
  background: #f1f5f9 !important;
  color: #2563ff !important;
  border-color: rgba(37, 99, 255, 0.3) !important;
}

/* 深度穿透，美化 Element Plus 输入框 */
:deep(.el-form-item__label) {
  color: #13213a !important;
  font-weight: 700 !important;
  font-size: 13.5px !important;
  padding-bottom: 6px !important;
}

:deep(.el-input__wrapper) {
  background-color: rgba(255, 255, 255, 0.9) !important;
  border: 1px solid rgba(19, 33, 58, 0.08) !important;
  box-shadow: none !important;
  border-radius: 10px !important;
  height: 40px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

:deep(.el-input__wrapper.is-focus) {
  border-color: #2563ff !important;
  box-shadow: 0 0 0 1px rgba(37, 99, 255, 0.2) !important;
}
</style>