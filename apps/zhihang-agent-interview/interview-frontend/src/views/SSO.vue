<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElIcon } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

onMounted(async () => {
  const token = route.query.token as string

  if (!token) {
    ElMessage.error('缺少认证令牌')
    router.push('/login')
    return
  }

  // 调试日志
  console.log('[SSO DEBUG] Token received:', token.substring(0, 50) + '...')
  console.log('[SSO DEBUG] Full URL:', window.location.href)

  try {
    // 调用后端验证token并获取用户信息
    const response = await fetch('/api/auth/sso', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ token }),
    })

    console.log('[SSO DEBUG] Response status:', response.status)
    
    if (!response.ok) {
      const errorText = await response.text()
      console.error('[SSO DEBUG] Error response:', errorText)
      throw new Error(`Token验证失败 (${response.status})`)
    }

    const data = await response.json()
    console.log('[SSO DEBUG] Success response:', data)

    // 保存用户信息到localStorage（使用正确的键名）
    localStorage.setItem('user_id', data.user.userId.toString())
    localStorage.setItem('username', data.user.username)
    localStorage.setItem('interview_token', token)
    
    console.log('[SSO DEBUG] Saved user info:', {
      userId: data.user.userId,
      username: data.user.username
    })

    ElMessage.success('登录成功')

    // 跳转到面试房间
    router.push('/interview/room')
  } catch (error) {
    console.error('SSO登录错误:', error)
    ElMessage.error('认证失败，请重试')
    router.push('/login')
  }
})
</script>

<template>
  <div class="sso-container">
    <div class="sso-loading">
      <ElIcon class="loading-icon" :size="48">
        <Loading />
      </ElIcon>
      <p>正在验证身份...</p>
    </div>
  </div>
</template>

<style scoped>
.sso-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.sso-loading {
  text-align: center;
  color: #fff;
}

.loading-icon {
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.sso-loading p {
  font-size: 18px;
  font-weight: 500;
  margin: 0;
}
</style>
