<script setup lang="ts">
import { ref, nextTick, watch, computed } from 'vue'
import { 
  UserFilled, MagicStick, Promotion, Position, Document, Check, Warning, Opportunity, Microphone
} from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { chatWithJobseekerAgent, type JobseekerAgentResponse, type EmploymentJobRecommendation } from '../services/employmentAgent'
import { ElMessage } from 'element-plus'
import AgentLogo from './AgentLogo.vue'

const router = useRouter()

const props = defineProps<{
  modelValue: boolean
}>()

const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

interface ChatMessage {
  id: string
  role: 'user' | 'agent'
  text: string
  isTyping?: boolean
  structData?: JobseekerAgentResponse
}

const messages = ref<ChatMessage[]>([
  {
    id: 'init',
    role: 'agent',
    text: '你好！我是你的专属求职者助手。你可以告诉我你的意向岗位、期望城市和薪资，我会为你精准推荐合适的职位和政策。',
    isTyping: false
  }
])

const inputMessage = ref('')
const loading = ref(false)
const scrollContainer = ref<HTMLElement | null>(null)

const scrollToBottom = async () => {
  await nextTick()
  if (scrollContainer.value) {
    scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
  }
}

const simulateTypewriter = (msgId: string, fullText: string, structData: JobseekerAgentResponse) => {
  const msg = messages.value.find(m => m.id === msgId)
  if (!msg) return

  msg.isTyping = true
  let currentIndex = 0
  
  const timer = setInterval(() => {
    if (currentIndex < fullText.length) {
      msg.text += fullText[currentIndex]
      currentIndex++
      scrollToBottom()
    } else {
      clearInterval(timer)
      msg.isTyping = false
      // 打字结束后再挂载结构化数据，实现丝滑过渡
      msg.structData = structData
      scrollToBottom()
    }
  }, 30) // 控制打字速度
}

const handleSend = async () => {
  const text = inputMessage.value.trim()
  if (!text || loading.value) return

  inputMessage.value = ''

  // 整理历史对话记录（最多保留最近 10 条）
  const historyPayload = messages.value
    .filter(m => m.id !== 'init' && m.text) // 排除打招呼信息和空消息
    .slice(-10)
    .map(m => ({
      role: m.role === 'agent' ? 'assistant' : 'user',
      content: m.text
    })) as Array<{ role: 'user' | 'assistant'; content: string }>
  
  messages.value.push({
    id: Date.now().toString() + '_user',
    role: 'user',
    text: text
  })
  scrollToBottom()

  loading.value = true
  const agentMsgId = Date.now().toString() + '_agent'
  
  // 先推入一个空代理消息，显示 loading
  messages.value.push({
    id: agentMsgId,
    role: 'agent',
    text: '',
    isTyping: true
  })
  scrollToBottom()

  try {
    const res = await chatWithJobseekerAgent({
      message: text,
      history: historyPayload,
      top_n: 5
    })
    
    // 开始模拟流式打字效果
    simulateTypewriter(agentMsgId, res.reply, res)
    
  } catch (err) {
    const errorMsg = messages.value.find(m => m.id === agentMsgId)
    if (errorMsg) {
      errorMsg.text = '抱歉，服务请求失败，请稍后重试。'
      errorMsg.isTyping = false
    }
    ElMessage.error('智能体对话异常')
  } finally {
    loading.value = false
  }
}

const handleJobClick = (job: EmploymentJobRecommendation) => {
  visible.value = false
  router.push({
    path: '/app/jobs',
    query: {
      job_title: job.title,
      auto_open: 'true'
    }
  })
}

const handleStartInterview = (jobTitle: string) => {
  router.push({ path: '/app/interview', query: { target_job: jobTitle } })
  visible.value = false
}

const suggestions = [
  '想在贵阳找一份Java开发工作',
  '帮我诊断一下我的简历',
  '不知道自己适合什么工作？',
  '贵阳有哪些人才引进政策'
]

const useSuggestion = (text: string) => {
  inputMessage.value = text
  handleSend()
}

const formatSalary = (min: number | undefined, max: number | undefined) => {
  if (!min && !max) return '面议'
  if (min && max && min !== max) return `${min}k - ${max}k`
  return `${min || max}k`
}
</script>

<template>
  <el-drawer
    v-model="visible"
    title="求职者助手"
    direction="rtl"
    size="450px"
    :with-header="false"
    class="agent-chat-drawer"
  >
    <div class="chat-layout">
      <!-- Header -->
      <div class="chat-header">
        <div class="header-brand">
          <AgentLogo :size="32" class="brand-logo" />
          <div class="brand-text">
            <h3>求职者助手</h3>
            <span>Career Navigator Agent</span>
          </div>
        </div>
        <el-button link @click="visible = false">关闭</el-button>
      </div>

      <!-- Messages Area -->
      <div class="chat-messages" ref="scrollContainer">
        <div 
          v-for="msg in messages" 
          :key="msg.id" 
          :class="['message-wrapper', `is-${msg.role}`]"
        >
          <div class="avatar">
            <AgentLogo v-if="msg.role === 'agent'" :size="36" />
            <el-icon v-else><UserFilled /></el-icon>
          </div>
          
          <div class="message-content">
            <!-- Loading Indicator -->
            <div v-if="msg.isTyping && msg.text === ''" class="typing-indicator">
              <span></span><span></span><span></span>
            </div>

            <!-- Text Content -->
            <div v-else class="message-bubble" :class="{ 'is-typing': msg.isTyping }">
              {{ msg.text }}
            </div>

            <!-- Structured Data (Jobs, Policies, Resume, Interview) -->
            <div v-if="!msg.isTyping && msg.structData" class="struct-data-panel">
              
              <!-- 推荐岗位 -->
              <div v-if="msg.structData.recommended_jobs?.length" class="struct-section">
                <div class="section-title">
                  <el-icon><Position /></el-icon> 为您推荐的岗位
                </div>
                <div class="job-cards">
                  <div class="job-card" v-for="job in msg.structData.recommended_jobs" :key="job.job_id" @click="handleJobClick(job)">
                    <div class="job-card-head">
                      <h4>{{ job.title }}</h4>
                      <span class="salary">{{ formatSalary(job.salary_min, job.salary_max) }}</span>
                    </div>
                    <div class="job-card-meta">
                      <span>{{ job.company_name || '知名企业' }}</span>
                      <span v-if="job.city">{{ job.city }}</span>
                    </div>
                    <div class="job-match-reasons">
                      <el-tag size="small" type="success" v-for="(reason, i) in job.match_reasons" :key="i">
                        {{ reason }}
                      </el-tag>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 政策推荐 -->
              <div v-if="msg.structData.policies?.length" class="struct-section">
                <div class="section-title">
                  <el-icon><MagicStick /></el-icon> 相关就业政策
                </div>
                <div class="policy-cards">
                  <div class="policy-card" v-for="(policy, idx) in msg.structData.policies" :key="idx">
                    <h4>{{ policy.title }}</h4>
                    <p>{{ policy.benefits }}</p>
                  </div>
                </div>
              </div>

              <!-- 简历智能诊断报告 -->
              <div v-if="msg.structData.resume_diagnosis" class="struct-section">
                <div class="section-title">
                  <el-icon><Document /></el-icon> 简历智能诊断报告
                </div>
                <div class="diagnosis-card">
                  <div class="diagnosis-score">
                    综合评分：<strong>{{ msg.structData.resume_diagnosis.score }}</strong> 分
                  </div>
                  <div class="diagnosis-item strengths">
                    <h5><el-icon><Check /></el-icon> 核心优势</h5>
                    <ul>
                      <li v-for="(s, i) in msg.structData.resume_diagnosis.strengths" :key="i">{{ s }}</li>
                    </ul>
                  </div>
                  <div class="diagnosis-item weaknesses">
                    <h5><el-icon><Warning /></el-icon> 潜在短板</h5>
                    <ul>
                      <li v-for="(w, i) in msg.structData.resume_diagnosis.weaknesses" :key="i">{{ w }}</li>
                    </ul>
                  </div>
                  <div class="diagnosis-item suggestions">
                    <h5><el-icon><Opportunity /></el-icon> 优化建议</h5>
                    <ul>
                      <li v-for="(sug, i) in msg.structData.resume_diagnosis.suggestions" :key="i">{{ sug }}</li>
                    </ul>
                  </div>
                </div>
              </div>

              <!-- 模拟面试邀请 -->
              <div v-if="msg.structData.suggested_interview_job" class="struct-section">
                <div class="interview-invite-card">
                  <div class="invite-content">
                    <h4><el-icon><Microphone /></el-icon> AI 模拟面试邀约</h4>
                    <p>已为您准备好【{{ msg.structData.suggested_interview_job }}】的专属面试房间。</p>
                  </div>
                  <el-button type="primary" round @click="handleStartInterview(msg.structData.suggested_interview_job)">
                    立即开始面试
                  </el-button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Suggestions Area -->
      <div class="chat-suggestions" v-if="messages.length <= 1 || !loading">
        <el-scrollbar>
          <div class="suggestion-tags">
            <el-tag 
              v-for="(text, idx) in suggestions" 
              :key="idx"
              class="suggestion-tag"
              effect="plain"
              round
              @click="useSuggestion(text)"
            >
              {{ text }}
            </el-tag>
          </div>
        </el-scrollbar>
      </div>

      <!-- Input Area -->
      <div class="chat-input-area">
        <el-input
          v-model="inputMessage"
          type="textarea"
          :rows="3"
          resize="none"
          placeholder="请输入你的求职需求，例如：想在贵阳找一份会计工作..."
          @keydown.enter.prevent="handleSend"
        />
        <div class="input-actions">
          <span class="hint">按 Enter 键发送</span>
          <el-button type="primary" :loading="loading" @click="handleSend" class="send-btn">
            <el-icon><Promotion /></el-icon> 发送
          </el-button>
        </div>
      </div>
    </div>
  </el-drawer>
</template>

<style scoped>
/* 全局样式覆盖 */
:global(.agent-chat-drawer .el-drawer__body) {
  padding: 0;
  overflow: hidden;
}

.chat-layout {
  display: flex;
  flex-direction: column;
  height: 100%;
  background-color: #f7f9fc;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: white;
  border-bottom: 1px solid #ebeef5;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.02);
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  font-size: 24px;
  color: var(--el-color-primary);
  background: var(--el-color-primary-light-9);
  padding: 8px;
  border-radius: 8px;
}

.brand-text h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.brand-text span {
  font-size: 12px;
  color: #909399;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px 20px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.message-wrapper {
  display: flex;
  gap: 12px;
  max-width: 90%;
}

.message-wrapper.is-user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  color: #606266;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  flex-shrink: 0;
}

.is-agent .avatar {
  background: var(--el-color-primary);
  color: white;
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: flex-start;
}

.is-user .message-content {
  align-items: flex-end;
}

.message-bubble {
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  border-top-left-radius: 4px;
  font-size: 14px;
  line-height: 1.6;
  color: #303133;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  white-space: pre-wrap;
  word-break: break-all;
}

.is-user .message-bubble {
  background: var(--el-color-primary);
  color: white;
  border-radius: 12px;
  border-top-right-radius: 4px;
}

.message-bubble.is-typing::after {
  content: '▋';
  display: inline-block;
  animation: blink 1s step-end infinite;
  margin-left: 4px;
  color: var(--el-color-primary);
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 12px 16px;
  background: white;
  border-radius: 12px;
  border-top-left-radius: 4px;
}

.typing-indicator span {
  width: 6px;
  height: 6px;
  background: #c0c4cc;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out both;
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.struct-data-panel {
  width: 320px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  animation: slideUp 0.4s ease-out;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.section-title {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.job-cards {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.job-card {
  background: white;
  border: 1px solid #ebeef5;
  border-radius: 8px;
  padding: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.job-card:hover {
  border-color: var(--el-color-primary-light-5);
  box-shadow: 0 4px 12px rgba(37,99,255,0.08);
}

.job-card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.job-card-head h4 {
  margin: 0;
  font-size: 14px;
  color: #303133;
}

.salary {
  font-size: 13px;
  font-weight: 600;
  color: #ff6a00;
}

.job-card-meta {
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
  display: flex;
  gap: 12px;
}

.job-match-reasons {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.policy-cards {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.policy-card {
  padding: 10px;
  background: var(--el-bg-color-page);
  border-radius: 6px;
  border: 1px solid var(--el-border-color-lighter);
}
.policy-card h4 {
  margin: 0 0 4px 0;
  font-size: 13px;
  color: var(--el-text-color-primary);
}
.policy-card p {
  margin: 0;
  font-size: 12px;
  color: var(--el-text-color-secondary);
  line-height: 1.4;
}

.diagnosis-card {
  background: var(--el-bg-color);
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.02);
}
.diagnosis-score {
  font-size: 15px;
  margin-bottom: 12px;
  color: var(--el-text-color-primary);
}
.diagnosis-score strong {
  font-size: 24px;
  color: var(--el-color-primary);
}
.diagnosis-item {
  margin-bottom: 12px;
}
.diagnosis-item:last-child {
  margin-bottom: 0;
}
.diagnosis-item h5 {
  margin: 0 0 6px 0;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 4px;
}
.diagnosis-item.strengths h5 { color: var(--el-color-success); }
.diagnosis-item.weaknesses h5 { color: var(--el-color-warning); }
.diagnosis-item.suggestions h5 { color: var(--el-color-primary); }
.diagnosis-item ul {
  margin: 0;
  padding-left: 20px;
  font-size: 13px;
  color: var(--el-text-color-regular);
  line-height: 1.5;
}

.interview-invite-card {
  background: linear-gradient(135deg, rgba(64,158,255,0.05) 0%, rgba(64,158,255,0.15) 100%);
  border: 1px solid var(--el-color-primary-light-7);
  border-radius: 8px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: center;
  text-align: center;
}
.invite-content h4 {
  margin: 0 0 6px 0;
  color: var(--el-color-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 15px;
}
.invite-content p {
  margin: 0;
  font-size: 13px;
  color: var(--el-text-color-regular);
}

.chat-suggestions {
  padding: 12px 20px 0 20px;
  background: white;
}
.suggestion-tags {
  display: flex;
  gap: 10px;
  padding-bottom: 8px;
  white-space: nowrap;
}
.suggestion-tag {
  cursor: pointer;
  transition: all 0.3s;
}
.suggestion-tag:hover {
  transform: translateY(-2px);
  background-color: var(--el-color-primary-light-9);
}

.chat-input-area {
  padding: 16px 20px;
  background: white;
  border-top: 1px solid #ebeef5;
}

.chat-input-area :deep(.el-textarea__inner) {
  background: #f5f7fa;
  border: none;
  box-shadow: none !important;
  padding: 12px;
  font-size: 14px;
}

.chat-input-area :deep(.el-textarea__inner:focus) {
  background: white;
  box-shadow: 0 0 0 1px var(--el-color-primary) inset !important;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}

.hint {
  font-size: 12px;
  color: #b1b3b8;
}

.send-btn {
  padding: 8px 24px;
  border-radius: 20px;
}
</style>
