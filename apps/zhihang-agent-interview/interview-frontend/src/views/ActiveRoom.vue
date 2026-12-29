<template>
  <div class="active-room-container">
    <div class="eyebrow">ZHIHANG AI INTERVIEW</div>
    <h1 class="display-title">虚拟面试室</h1>

    <el-row :gutter="24">
      <!-- 左侧：3D 数字人面试官 + 用户摄像头 -->
      <el-col :span="16">
        <div class="stage-surface">
          <!-- 倒计时浮动卡片：仅在倒计时运行中且面试官没在说话时显示 -->
          <transition name="countdown-fade">
            <div v-if="showCountdownCard" class="countdown-floating-badge" :class="{ warning: timeLeft <= 30 }">
              <div class="countdown-label">回答倒计时</div>
              <div class="countdown-display">
                <span class="countdown-icon">⏱️</span>
                <span class="countdown-time" :class="{ 'time-warning': timeLeft <= 30 }">{{ formattedTime }}</span>
              </div>
            </div>
          </transition>

          <!-- 摄像头悬浮窗口 -->
          <div class="camera-floating-badge">
            <UserCamera />
          </div>

          <!-- 3D VRM Canvas 容器 -->
          <div id="vrm-canvas-container">
            <Avatar3D />
          </div>

          <!-- 底部系统提示栏 -->
          <div class="system-tip-bar">
            <span>系统提示：请开启扬声器并使用麦克风回答</span>
            <div class="room-actions-group">
              <el-button
                class="btn-terminate-interview"
                @click="handleEndInterview"
              >
                结束面试
              </el-button>
            </div>
          </div>
        </div>
      </el-col>

      <!-- 右侧：聊天面板 -->
      <el-col :span="8">
        <div class="chat-panel-card">
          <ChatPanel ref="chatPanelRef" class="chat-history-stream" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useInterviewStore } from '../store/interviewStore'
import { useChatSocket } from '../composables/useChatSocket'
import Avatar3D from '../components/Avatar3D.vue'
import UserCamera from '../components/UserCamera.vue'
import ChatPanel from '../components/ChatPanel.vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const store = useInterviewStore()
const { sendMessage, startChat, closeSocket, setOnAudioComplete } = useChatSocket()

const chatPanelRef = ref<InstanceType<typeof ChatPanel> | null>(null)

// ============================================================
// 倒计时相关状态
// ============================================================
const ANSWER_TIME_LIMIT = 90 // 1分半 = 90秒
const timeLeft = ref(ANSWER_TIME_LIMIT)
const isCountdownRunning = ref(false)
let countdownTimer: ReturnType<typeof setInterval> | null = null

// 控制倒计时卡片的可见性：倒计时运行中 且 面试官没在说话
const showCountdownCard = computed(() => {
  return isCountdownRunning.value && !store.isAgentSpeaking
})

// 格式化倒计时显示 MM:SS
const formattedTime = computed(() => {
  const minutes = Math.floor(timeLeft.value / 60)
  const seconds = timeLeft.value % 60
  return `${String(minutes).padStart(2, '0')} : ${String(seconds).padStart(2, '0')}`
})

// 启动倒计时
const startCountdown = () => {
  if (!chatPanelRef.value) {
    console.warn('⚠️ [倒计时] 组件已卸载或未挂载，取消倒计时启动')
    return
  }

  if (countdownTimer) clearInterval(countdownTimer)
  timeLeft.value = ANSWER_TIME_LIMIT
  isCountdownRunning.value = true
  
  // 倒计时启动时自动开启麦克风（通过ChatPanel组件）
  console.log('🔍 [调试] chatPanelRef:', chatPanelRef.value)
  console.log('🔍 [调试] chatPanelRef.value?.startRecording:', chatPanelRef.value?.startRecording)
  
  if (typeof chatPanelRef.value.startRecording === 'function') {
    console.log('🎤 [倒计时] 准备调用 chatPanelRef.value.startRecording()')
    chatPanelRef.value.startRecording()
    console.log('🎤 [倒计时] 已调用 chatPanelRef.value.startRecording()')
  } else {
    console.error('❌ [倒计时] 无法调用 startRecording，chatPanelRef.value:', chatPanelRef.value)
  }
  
  countdownTimer = setInterval(() => {
    if (timeLeft.value > 0) {
      timeLeft.value--
    } else {
      // 时间到，停止倒计时
      stopCountdown()
      console.log('⏰ 回答时间已到，自动提交回答')
      
      // 🌟 核心：无论是否有内容都提交，空内容也要提交给面试官
      autoSubmitAnswer()
    }
  }, 1000)
  
  console.log(`▶️ 倒计时已启动 (${ANSWER_TIME_LIMIT}秒)，麦克风已自动开启`)
}

// 停止倒计时
const stopCountdown = () => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
  isCountdownRunning.value = false
  
  // 停止麦克风录音
  if (chatPanelRef.value && typeof chatPanelRef.value.stopRecording === 'function') {
    chatPanelRef.value.stopRecording()
  }
  
  console.log('⏹️ 倒计时已停止')
}

// 🌟 自动提交回答（倒计时结束时调用）
const autoSubmitAnswer = () => {
  const currentSessionId = parseInt(route.query.sessionId as string)
  
  // 获取 ChatPanel 中的当前输入文本
  let answerText = ''
  if (chatPanelRef.value && chatPanelRef.value.inputText) {
    answerText = chatPanelRef.value.inputText.trim()
  }
  
  // 即使为空也提交，让面试官知道候选人没有回答（超时）
  const submitText = answerText || '[候选人回答超时，未作答]'
  
  console.log(`📤 [自动提交] 提交回答内容: "${submitText}", SessionId: ${currentSessionId}`)
  
  // 直接通过 sendMessage 提交（不经过 ChatPanel 的 handleSend 检查）
  sendMessage(submitText, currentSessionId)
  
  // 在聊天面板中清空输入框
  if (chatPanelRef.value) {
    chatPanelRef.value.inputText = ''
  }
}

// ============================================================
// 🔔 音频播放完成回调：面试官说完话后启动倒计时
// ============================================================
const onInterviewerFinishSpeaking = () => {
  console.log('🔔 [ActiveRoom] 面试官语音播放完毕...')
  
  // 如果面试已结束，等待 3 秒后自动离开房间
  if (store.isInterviewFinished) {
    console.log('🎉 [ActiveRoom] 面试已正式结束，3秒后自动退场...')
    setTimeout(() => {
      handleAutoEndInterview()
    }, 3000)
    return
  }
  
  // 否则，短暂延迟后启动倒计时，给用户一点缓冲时间
  setTimeout(() => {
    startCountdown()
  }, 500)
}

// ============================================================
// 面试结束处理
// ============================================================
const handleAutoEndInterview = async () => {
  stopCountdown()
  closeSocket()
  
  store.isCamOn = false;
  store.isInterviewStarted = false;

  const sessionId = parseInt(route.query.sessionId as string)
  
  ElMessage.info({ message: '面试已自动结束。正在保存录像并生成报告...', duration: 0 });

  try {
    const uploadPromise = new Promise<void>((resolve) => {
      let waitTime = 0;
      const checkInterval = setInterval(() => {
        if (store.isVideoUploaded || waitTime > 150) {
          clearInterval(checkInterval);
          resolve();
        }
        waitTime++;
      }, 100);
    });

    const reportPromise = axios.post('/api/interview/save_result', {
      session_id: sessionId
    });

    await Promise.all([uploadPromise, reportPromise]);
    ElMessage.closeAll();
    console.log('✅ 面试报告生成及录像上传完毕，跳转到结果页...')
  } catch (error) {
    ElMessage.closeAll();
    console.error('面试报告生成或录像保存请求失败:', error)
  }
  
  // 跳转到面试结果页
  router.push(`/interview/result?sessionId=${sessionId}`)
}

// ============================================================
// 主动结束面试处理
// ============================================================
const handleEndInterview = async () => {
  if (!confirm('确定要结束本次面试吗？系统将自动为您生成面试报告并保存录像。')) return
  
  stopCountdown()
  closeSocket()
  
  store.isCamOn = false;
  store.isInterviewStarted = false;

  const sessionId = parseInt(route.query.sessionId as string)
  
  ElMessage.info({ message: '正在保存面试录像并生成报告，请勿关闭页面...', duration: 0 });

  try {
    const uploadPromise = new Promise<void>((resolve) => {
      let waitTime = 0;
      const checkInterval = setInterval(() => {
        if (store.isVideoUploaded || waitTime > 150) {
          clearInterval(checkInterval);
          resolve();
        }
        waitTime++;
      }, 100);
    });

    const reportPromise = axios.post('/api/interview/save_result', {
      session_id: sessionId
    });

    await Promise.all([uploadPromise, reportPromise]);
    ElMessage.closeAll();
    ElMessage.success('面试录像已保存，报告生成完毕！');
    console.log('✅ 面试报告生成完毕，跳转到结果页...')
  } catch (error) {
    ElMessage.closeAll();
    console.error('面试报告生成请求失败:', error)
  }
  
  // 跳转到面试结果页
  router.push(`/interview/result?sessionId=${sessionId}`)
}

// ============================================================
// 生命周期钩子
// ============================================================
onMounted(() => {
  const sessionId = route.query.sessionId as string
  const avatarId = route.query.avatarId as string || 'interviewer.vrm'
  
  console.log('🟢 [ActiveRoom] 组件已挂载, SessionId:', sessionId, ', AvatarId:', avatarId)
  
  // 设置 3D 模型路径
  store.setCurrentModel(`/models/${avatarId}`)
  store.startInterview()
  
  // 注册音频播放完成回调（面试官说完话后触发倒计时）
  setOnAudioComplete(onInterviewerFinishSpeaking)
  
  // 启动面试 WebSocket 对话
  startChat(sessionId)
})

onBeforeUnmount(() => {
  stopCountdown()
  closeSocket()
  setOnAudioComplete(undefined)
  store.resetInterviewState()
})

// 🔊 监听面试官说话状态变化
// 当面试官开始说话时，如果正在倒计时，需要暂停（但不重置）
// 用户点发送时已经通过 sendMessage -> stopAudio 中断了面试官说话
watch(
  () => store.isAgentSpeaking,
  (isSpeaking) => {
    if (isSpeaking && isCountdownRunning.value) {
      // 面试官开始说话了，暂停倒计时计时器（但保留状态）
      if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
      }
      console.log('⏸️ [倒计时] 面试官开始说话，暂停倒计时')
    }
  }
)
</script>

<style scoped>
/* ============================================================
   ActiveRoom 面试主舞台样式 (VIS 规范)
   ============================================================ */
.active-room-container {
  min-height: 94vh;
  padding: 30px;
  background: linear-gradient(180deg, #f8fbff 0%, #eef5ff 48%, #ffffff 100%);
  animation: zh-surface-in var(--motion-page) both;
}

.eyebrow {
  font-size: 11px;
  font-weight: 950;
  letter-spacing: 0.15em;
  color: #2563ff;
  margin-bottom: 4px;
}

.display-title {
  font-size: 24px;
  font-weight: 800;
  color: #13213a;
  margin: 0 0 24px;
}

/* 3D 舞台主体 */
.stage-surface {
  position: relative;
  height: 65vh;
  overflow: hidden;
  background: #f1f5f9 !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 20px !important;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05) !important;
}

#vrm-canvas-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

/* ============================================================
   倒计时浮动卡片样式
   ============================================================ */
.countdown-floating-badge {
  position: absolute;
  top: 20px;
  left: 20px;
  z-index: 15;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(12px);
  border-radius: 16px;
  border: 1px solid rgba(37, 99, 255, 0.15);
  padding: 14px 22px;
  box-shadow: 0 8px 24px rgba(37, 99, 255, 0.1);
  min-width: 160px;
}

.countdown-label {
  font-size: 12px;
  font-weight: 700;
  color: #63718c;
  margin-bottom: 6px;
  letter-spacing: 0.05em;
}

.countdown-display {
  display: flex;
  align-items: center;
  gap: 8px;
}

.countdown-icon {
  font-size: 24px;
}

.countdown-time {
  font-size: 28px;
  font-weight: 800;
  color: #13213a;
  font-family: 'Courier New', 'SF Mono', monospace;
  letter-spacing: 0.05em;
}

/* 倒计时低于30秒时变红色警告 */
.countdown-floating-badge:has(.countdown-time) {
  transition: all 0.3s ease;
}

/* 过渡动画 */
.countdown-fade-enter-active,
.countdown-fade-leave-active {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.countdown-fade-enter-from {
  opacity: 0;
  transform: translateY(-16px) scale(0.9);
}

.countdown-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.95);
}

/* 摄像头悬浮窗 */
.camera-floating-badge {
  position: absolute;
  top: 20px;
  right: 20px;
  width: 240px;
  height: 160px;
  border-radius: var(--radius-md);
  overflow: hidden;
  z-index: 10;
  box-shadow: var(--shadow-medium);
  border: 2px solid rgba(37, 99, 255, 0.2);
}

/* 底部系统提示栏 */
.system-tip-bar {
  position: absolute;
  bottom: 16px;
  left: 20px;
  right: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  backdrop-filter: blur(10px);
  z-index: 10;
  background: rgba(255, 255, 255, 0.85) !important;
  border: 1px solid rgba(37, 99, 255, 0.1) !important;
  border-radius: 12px !important;
  box-shadow: 0 8px 24px rgba(28, 42, 75, 0.04);
}

.system-tip-bar span {
  font-size: 13px;
  font-weight: 600;
  color: #63718c !important;
}

.subtitle-text {
  font-size: 16px;
  font-weight: 700;
  color: #13213a;
  min-height: 20px;
  margin: 4px 0 0;
}

.room-actions-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-terminate-interview {
  padding: 12px 24px;
  font-weight: 700;
  color: #ffffff !important;
  background: linear-gradient(135deg, #ff6b6b 0%, #f03e3e 100%) !important;
  border: none !important;
  box-shadow: 0 6px 16px rgba(240, 62, 62, 0.2) !important;
  transition: transform 0.2s, box-shadow 0.2s;
}

.btn-terminate-interview:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 24px rgba(240, 62, 62, 0.3) !important;
}

/* 右侧聊天面板卡片 */
.chat-panel-card {
  display: flex;
  flex-direction: column;
  height: 65vh;
}

.chat-history-stream {
  height: 100%;
}

/* 入场动效 */
@keyframes zh-surface-in {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 倒计时警告状态：剩余 ≤30s 时红色脉冲 */
.countdown-floating-badge.warning {
  border-color: rgba(244, 63, 94, 0.4);
  box-shadow: 0 8px 24px rgba(244, 63, 94, 0.15);
  animation: countdown-pulse 1.5s ease-in-out infinite;
}

.countdown-time.time-warning {
  color: #f43f5e !important;
}

@keyframes countdown-pulse {
  0%, 100% { box-shadow: 0 8px 24px rgba(244, 63, 94, 0.15); }
  50% { box-shadow: 0 8px 32px rgba(244, 63, 94, 0.3); }
}
</style>
