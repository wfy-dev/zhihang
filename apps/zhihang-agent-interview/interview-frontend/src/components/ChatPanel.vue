<template>
  <div class="chat-panel">
    <div class="chat-history" ref="historyRef">
      <div
        v-for="(msg, index) in store.chatHistory"
        :key="index"
        :class="['message', msg.role]"
      >
        <div class="avatar">{{ msg.role === 'agent' ? 'AI' : '我' }}</div>
        <div class="bubble">{{ msg.content }}</div>
      </div>
    </div>

    <div class="input-area">
      <!-- 录音状态提示 -->
      <div v-if="isRecording" class="recording-indicator">
        <span class="recording-dot"></span>
        正在聆听中... (请大声说话)
      </div>
      
      <!-- 🎤 麦克风状态指示器（始终显示） -->
      <div class="mic-status-bar">
        <span class="mic-icon">{{ isRecording ? '🎙️' : '🔇' }}</span>
        <span class="mic-text">{{ isRecording ? '麦克风已开启' : '麦克风未开启' }}</span>
        <span v-if="isRecording" class="live-badge">LIVE</span>
      </div>
      
      <textarea
        v-model="inputText"
        :placeholder="isRecording ? '正在聆听中... (请大声说话)' : '请输入回答，或按住语音按钮...'"
        @keyup.enter.prevent="handleSend"
      ></textarea>

      <div class="action-buttons">
        <!-- 隐藏的手动麦克风按钮，保留功能但不在UI显示 -->
        <button
          v-show="false"
          :class="['voice-btn', { recording: isRecording }]"
          @mousedown="startRecording"
          @mouseup="stopRecording"
          @mouseleave="stopRecording"
        >
          <span class="icon">{{ isRecording ? '🎙️' : '🎤' }}</span>
          {{ isRecording ? '松开结束并发送' : '按住说话' }}
        </button>

        <button class="send-btn" @click="handleSend" :disabled="!inputText.trim() && !isRecording">
          发送
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useInterviewStore } from '../store/interviewStore'
import { useChatSocket } from '../composables/useChatSocket'

const store = useInterviewStore()
const { sendMessage, socket } = useChatSocket()
const route = useRoute()

const inputText = ref('')
const isRecording = ref(false)
const historyRef = ref<HTMLDivElement | null>(null)

// 监听聊天记录变化，自动滚动到最底部
watch(
  () => store.chatHistory.length,
  async () => {
    await nextTick()
    if (historyRef.value) {
      historyRef.value.scrollTop = historyRef.value.scrollHeight
    }
  }
)

// 发送消息逻辑
const handleSend = () => {
  if (!inputText.value.trim()) return

  // 🌟 核心修复：直接从当前浏览器 URL 强制解析出真正的 sessionId，拒绝使用任何组件内的局部变量！
  const currentSessionId = parseInt(route.query.sessionId as string);
  console.log(`🚀 [准备发送] 当前浏览器地址栏绝对锁定的 sessionId 为: ${currentSessionId}`);

  // 调用全局单例中的发送方法，同时把当前强制锁定的路由 sessionId 传过去
  if (socket.value && socket.value.readyState === WebSocket.OPEN) {
     sendMessage(inputText.value, currentSessionId)
  } else {
     console.error(`❌ [发送失败] 通道未开启或已断开！当前场次: ${currentSessionId}`);
     sendMessage(inputText.value, currentSessionId) // 它会触发重连重发
  }

  inputText.value = ''
}

// ==========================================
// 🚀 核心逻辑：Web Speech API 语音识别 (ASR)
// ==========================================
let recognition: any = null

const initSpeechRecognition = () => {
  // 兼容不同的浏览器内核 (强烈建议在 Chrome 或 Edge 下运行)
  const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
  if (!SpeechRecognition) {
    alert('抱歉，您的浏览器暂不支持原生语音识别，请使用最新版 Chrome 浏览器。')
    return false
  }

  recognition = new SpeechRecognition()
  recognition.continuous = true // 允许连续识别长句子
  recognition.interimResults = true // 允许返回临时结果，实现文字实时上屏的效果
  recognition.lang = 'zh-CN' // 设定为中文普通话

  // 识别到声音时的回调
  recognition.onresult = (event: any) => {
    let finalTranscript = ''

    for (let i = event.resultIndex; i < event.results.length; ++i) {
      if (event.results[i].isFinal) {
        finalTranscript += event.results[i][0].transcript
      }
    }

    // 将最终识别到的结果追加到输入框中
    if (finalTranscript) {
      inputText.value += finalTranscript
    }
  }

  // 处理报错
  recognition.onerror = (event: any) => {
    console.error('语音识别错误:', event.error)
    isRecording.value = false
    store.setCandidateSpeaking(false)
  }

  // 识别结束的回调
  recognition.onend = () => {
    // 只要系统检测到录音结束，并且输入框里有字，就自动帮你点击"发送"！
    if (!isRecording.value && inputText.value.trim()) {
      handleSend()
    }
  }
  return true
}

// 鼠标按下：开始聆听
const startRecording = () => {
  console.log('🎙️ [麦克风] startRecording 被调用')
  
  if (!recognition) {
    console.log('🔧 [麦克风] 初始化语音识别...')
    if (!initSpeechRecognition()) {
      console.error('❌ [麦克风] 语音识别初始化失败')
      return
    }
  }
  
  inputText.value = '' // 开始说话前清空上次残留的文字
  isRecording.value = true
  store.setCandidateSpeaking(true)
  
  try {
    recognition.start()
    console.log('✅ [麦克风] 语音识别已启动，isRecording:', isRecording.value)
  } catch (error) {
    console.error('❌ [麦克风] recognition.start() 失败:', error)
    isRecording.value = false
    store.setCandidateSpeaking(false)
  }
}

// 鼠标松开或移出按钮：结束聆听
const stopRecording = () => {
  if (isRecording.value) {
    isRecording.value = false
    store.setCandidateSpeaking(false)
    if (recognition) {
      recognition.stop() // 这会触发上面的 recognition.onend 自动发送
    }
  }
}


// 👂 监听面试官说话状态，当面试官说话时关闭麦克风
watch(
  () => store.isAgentSpeaking,
  (isSpeaking) => {
    if (isSpeaking && isRecording.value) {
      // 面试官开始说话，关闭麦克风
      console.log('🔇 [麦克风] 检测到面试官说话，自动关闭麦克风')
      stopRecording()
    }
  }
)

// 组件卸载时停止录音
onBeforeUnmount(() => {
  if (isRecording.value) {
    stopRecording()
  }
})

// 暴露方法给父组件调用
defineExpose({
  startRecording,
  stopRecording,
  inputText,
  handleSend
})
</script>

<style scoped>
.chat-panel {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--gradient-card-soft);
  border-radius: var(--radius-lg);
  overflow: hidden;
  backdrop-filter: blur(10px);
}

.chat-history {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 对话气泡样式 */
.message {
  display: flex;
  gap: 12px;
  max-width: 85%;
  animation: zh-surface-in var(--motion-base) both;
}

.message.user {
  align-self: flex-end;
  flex-direction: row-reverse; /* 用户的消息靠右排版 */
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--gradient-button-primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
  font-weight: bold;
  flex-shrink: 0;
  box-shadow: var(--shadow-soft);
}

.message.agent .avatar {
  background: linear-gradient(135deg, #10b981 0%, #00b8a9 100%); /* 面试官头像为青绿渐变 */
}

.bubble {
  background: rgba(255, 255, 255, 0.88);
  padding: 12px 16px;
  border-radius: var(--radius-md);
  line-height: 1.6;
  font-size: 0.95rem;
  color: var(--ink);
  word-wrap: break-word;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-soft);
  transition: all var(--motion-base);
}

.bubble:hover {
  box-shadow: var(--shadow-medium);
  transform: translateY(-1px);
}

.message.user .bubble {
  background: var(--gradient-button-primary); /* 用户气泡为品牌渐变 */
  color: white;
  border: none;
}

/* 录音状态指示器 */
.recording-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgba(244, 63, 94, 0.1);
  border-radius: 8px;
  margin-bottom: 8px;
  font-size: 14px;
  color: #f43f5e;
  font-weight: 600;
  animation: pulse-text 1.5s ease-in-out infinite;
}

.recording-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #f43f5e;
  animation: blink 1s ease-in-out infinite;
}

/* 🎤 麦克风状态栏（始终显示） */
.mic-status-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgba(37, 99, 255, 0.08);
  border-radius: 8px;
  margin-bottom: 8px;
  font-size: 13px;
  color: #2563ff;
  font-weight: 600;
  border: 1px solid rgba(37, 99, 255, 0.15);
}

.mic-icon {
  font-size: 16px;
}

.mic-text {
  flex: 1;
}

.live-badge {
  background: #ef4444;
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1px;
  animation: blink 1s ease-in-out infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

@keyframes pulse-text {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}

/* 底部输入框区域 */
.input-area {
  padding: 16px;
  background: rgba(255, 255, 255, 0.6);
  border-top: 1px solid var(--line);
  backdrop-filter: blur(10px);
}

textarea {
  width: 100%;
  height: 80px;
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  padding: 12px;
  color: var(--ink);
  font-size: 0.95rem;
  resize: none;
  outline: none;
  margin-bottom: 12px;
  font-family: inherit;
  transition: border-color var(--motion-base), box-shadow var(--motion-base);
}

textarea:focus {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 3px rgba(37, 99, 255, 0.08);
}

textarea::placeholder {
  color: var(--muted);
}

.action-buttons {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

button {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  border-radius: var(--radius-round);
  border: none;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--motion-base);
}

.voice-btn {
  background: rgba(99, 113, 140, 0.15);
  color: var(--ink);
  border: 1px solid var(--line);
}

.voice-btn:hover {
  background: rgba(99, 113, 140, 0.25);
  border-color: var(--muted);
  transform: translateY(-1px);
}

/* 录音时的呼吸灯特效 */
.voice-btn.recording {
  background: #f43f5e;
  color: white;
  border: none;
  animation: pulse 1.5s infinite;
}

.send-btn {
  background: var(--gradient-button-primary);
  color: white;
  box-shadow: 0 8px 16px rgba(37, 99, 255, 0.14);
}

.send-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 16px 32px rgba(37, 99, 255, 0.28);
  filter: brightness(1.05);
}

.send-btn:disabled {
  background: rgba(99, 113, 140, 0.15);
  color: var(--muted);
  cursor: not-allowed;
  box-shadow: none;
}

@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.4); }
  70% { box-shadow: 0 0 0 10px rgba(244, 63, 94, 0); }
  100% { box-shadow: 0 0 0 0 rgba(244, 63, 94, 0); }
}

/* 卡片入场动效 */
@keyframes zh-surface-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
