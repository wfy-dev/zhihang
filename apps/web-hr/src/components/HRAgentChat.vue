<script setup lang="ts">
import { ref, nextTick, watch, computed } from 'vue'
import { 
  UserFilled, Promotion, Position, Document, Check, Warning, Opportunity, DocumentAdd
} from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { chatWithHrAgent, type HrAgentChatResponse } from '../api/employmentAgent'
import { ElMessage } from 'element-plus'
import HRAgentLogo from './HRAgentLogo.vue'

const props = defineProps<{
  visible: boolean
}>()
const emit = defineEmits(['update:visible'])

const router = useRouter()
const messages = ref<any[]>([])
const inputMessage = ref('')
const loading = ref(false)
const scrollContainer = ref<HTMLElement | null>(null)

// 初始欢迎语
watch(() => props.visible, (newVal) => {
  if (newVal && messages.value.length === 0) {
    messages.value.push({
      id: Date.now(),
      role: 'agent',
      text: '您好！我是您的专属招聘智能体助手。我可以帮您撰写岗位草稿、推荐人才库候选人，或者为您提供企业招聘竞争力诊断。请问有什么可以帮您？',
      isTyping: false
    })
  }
})

const scrollToBottom = async () => {
  await nextTick()
  if (scrollContainer.value) {
    scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
  }
}

const handleSend = async () => {
  if (!inputMessage.value.trim() || loading.value) return
  
  const userText = inputMessage.value.trim()
  inputMessage.value = ''
  
  // 组装发给后端的 history
  const history = messages.value
    .filter(m => !m.isTyping && m.text)
    .slice(-10)
    .map(m => ({
      role: m.role === 'user' ? 'user' : 'assistant',
      content: m.text
    }))
    
  messages.value.push({
    id: Date.now(),
    role: 'user',
    text: userText,
    isTyping: false
  })
  
  scrollToBottom()
  
  loading.value = true
  const agentMsgId = Date.now() + 1
  messages.value.push({
    id: agentMsgId,
    role: 'agent',
    text: '',
    isTyping: true
  })
  
  scrollToBottom()
  
  try {
    const res = await chatWithHrAgent({ message: userText, history })
    
    // 更新代理消息
    const msgIndex = messages.value.findIndex(m => m.id === agentMsgId)
    if (msgIndex !== -1) {
      const targetMsg = messages.value[msgIndex]
      targetMsg.isTyping = false
      targetMsg.structData = res
      
      // 流式打字机效果显示文字
      targetMsg.text = ''
      const fullText = res.reply
      let i = 0
      const timer = setInterval(() => {
        targetMsg.text += fullText[i]
        i++
        scrollToBottom()
        if (i >= fullText.length) {
          clearInterval(timer)
        }
      }, 30)
    }
  } catch (err: any) {
    const msgIndex = messages.value.findIndex(m => m.id === agentMsgId)
    if (msgIndex !== -1) {
      messages.value[msgIndex].isTyping = false
      messages.value[msgIndex].text = err.message || '抱歉，服务出现异常。'
    }
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const handleGoToDraft = (draft: any, index: number) => {
  if (draft) {
    sessionStorage.setItem('hr_job_draft', JSON.stringify(draft))
    // 找到紧挨着这个回复的上一条用户消息
    for (let i = index - 1; i >= 0; i--) {
      if (messages.value[i].role === 'user') {
        sessionStorage.setItem('hr_job_draft_prompt', messages.value[i].text)
        break
      }
    }
  }
  router.push({ path: '/recruit-agent' }).then(() => {
    window.dispatchEvent(new Event('sync-draft-from-storage'))
  })
  emit('update:visible', false)
}

const handleCandidateClick = (candidate: any) => {
  ElMessage.success(`已发起对 ${candidate.name} 的面试邀约流程 (示例)`)
}

const suggestions = [
  '帮我起草一个Java开发岗位',
  '帮我诊断企业招聘竞争力',
  '最近招人难，有什么建议？',
  '有合适的候选人推荐吗？'
]

const useSuggestion = (text: string) => {
  inputMessage.value = text
  handleSend()
}

</script>

<template>
  <el-drawer
    :model-value="visible"
    @update:model-value="emit('update:visible', $event)"
    direction="rtl"
    size="450px"
    :with-header="false"
    class="agent-chat-drawer"
  >
    <div class="chat-container">
      <!-- Header -->
      <div class="chat-header">
        <div class="chat-title">
          <div class="bot-avatar">
            <HRAgentLogo :size="32" />
          </div>
          <div>
            <h3>HR 招聘助手</h3>
            <span>HR Recruitment Agent</span>
          </div>
        </div>
        <el-button link @click="emit('update:visible', false)">关闭</el-button>
      </div>

      <!-- Messages Area -->
      <div class="chat-messages" ref="scrollContainer">
        <div 
          v-for="(msg, index) in messages" 
          :key="msg.id" 
          :class="['message-wrapper', `is-${msg.role}`]"
        >
          <div class="avatar">
            <HRAgentLogo v-if="msg.role === 'agent'" :size="36" />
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

            <!-- Structured Data -->
            <div v-if="!msg.isTyping && msg.structData" class="struct-data-panel">
              
              <!-- 岗位草稿表单卡片 -->
              <div v-if="msg.structData.draft" class="struct-section">
                <div class="draft-card">
                  <div class="draft-head">
                    <el-icon><DocumentAdd /></el-icon>
                    <h4>已生成结构化岗位草稿</h4>
                  </div>
                  <div class="draft-content">
                    <p><strong>岗位名称：</strong>{{ msg.structData.draft.title }}</p>
                    <p><strong>要求：</strong>{{ msg.structData.draft.experience_required }} · {{ msg.structData.draft.education_required }}</p>
                    <p><strong>薪资：</strong>{{ msg.structData.draft.salary_min }} - {{ msg.structData.draft.salary_max }}</p>
                  </div>
                  <el-button type="primary" size="small" plain @click="handleGoToDraft(msg.structData.draft, index)">
                    去仪表盘发布
                  </el-button>
                </div>
              </div>

              <!-- 推荐候选人 -->
              <div v-if="msg.structData.candidates?.length" class="struct-section">
                <div class="section-title">
                  <el-icon><UserFilled /></el-icon> 伯乐人才推荐
                </div>
                <div class="candidate-cards">
                  <div class="candidate-card" v-for="cand in msg.structData.candidates" :key="cand.record_id" @click="handleCandidateClick(cand)">
                    <div class="cand-head">
                      <h4>{{ cand.name }}</h4>
                      <span class="match-score">匹配度 {{ cand.match_score }}</span>
                    </div>
                    <div class="cand-meta">
                      <span>{{ cand.education }}</span>
                      <span>{{ cand.company || '未知公司' }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 企业竞争力诊断报告 -->
              <div v-if="msg.structData.company_diagnosis" class="struct-section">
                <div class="section-title">
                  <el-icon><Document /></el-icon> 企业招聘竞争力诊断
                </div>
                <div class="diagnosis-card">
                  <div class="diagnosis-score">
                    健康度评分：<strong>{{ msg.structData.company_diagnosis.score }}</strong> 分
                  </div>
                  <div class="diagnosis-item strengths">
                    <h5><el-icon><Check /></el-icon> 招聘优势</h5>
                    <ul>
                      <li v-for="(s, i) in msg.structData.company_diagnosis.strengths" :key="i">{{ s }}</li>
                    </ul>
                  </div>
                  <div class="diagnosis-item weaknesses">
                    <h5><el-icon><Warning /></el-icon> 潜在短板</h5>
                    <ul>
                      <li v-for="(w, i) in msg.structData.company_diagnosis.weaknesses" :key="i">{{ w }}</li>
                    </ul>
                  </div>
                  <div class="diagnosis-item suggestions">
                    <h5><el-icon><Opportunity /></el-icon> 提升建议</h5>
                    <ul>
                      <li v-for="(sug, i) in msg.structData.company_diagnosis.suggestions" :key="i">{{ sug }}</li>
                    </ul>
                  </div>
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
          placeholder="请输入您的需求，例如：帮我起草一个Java开发岗位..."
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
.chat-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--el-bg-color);
}

.chat-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--el-border-color-light);
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  z-index: 10;
  box-shadow: 0 2px 8px rgba(0,0,0,0.02);
}

.chat-title {
  display: flex;
  align-items: center;
  gap: 12px;
}
.bot-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--el-color-primary) 0%, #3a78ff 100%);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 20px;
  box-shadow: 0 4px 12px rgba(64,158,255,0.3);
}
.chat-title h3 {
  margin: 0;
  font-size: 16px;
  color: var(--el-text-color-primary);
}
.chat-title span {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  scroll-behavior: smooth;
  background: #f9fbfd;
}

.message-wrapper {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}
.message-wrapper.is-user {
  flex-direction: row-reverse;
}
.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}
.is-agent .avatar {
  background: var(--el-color-primary-light-9);
  color: var(--el-color-primary);
}
.is-user .avatar {
  background: var(--el-text-color-primary);
  color: white;
}

.message-content {
  max-width: 85%;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.is-user .message-content {
  align-items: flex-end;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  word-wrap: break-word;
  white-space: pre-wrap;
}
.is-agent .message-bubble {
  background: white;
  color: var(--el-text-color-primary);
  border: 1px solid var(--el-border-color-lighter);
  border-top-left-radius: 4px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.02);
}
.is-user .message-bubble {
  background: var(--el-color-primary);
  color: white;
  border-top-right-radius: 4px;
  box-shadow: 0 2px 6px rgba(64,158,255,0.2);
}

.typing-indicator {
  padding: 12px 16px;
  background: white;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 12px;
  border-top-left-radius: 4px;
  display: inline-flex;
  gap: 4px;
}
.typing-indicator span {
  width: 6px;
  height: 6px;
  background: var(--el-text-color-placeholder);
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
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-top: 4px;
  width: 100%;
}
.struct-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.section-title {
  font-size: 13px;
  color: var(--el-text-color-secondary);
  display: flex;
  align-items: center;
  gap: 6px;
}

.draft-card {
  background: #fff;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.02);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.draft-head {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--el-color-primary);
}
.draft-head h4 {
  margin: 0;
  font-size: 14px;
}
.draft-content p {
  margin: 4px 0;
  font-size: 13px;
  color: var(--el-text-color-regular);
}

.candidate-cards {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.candidate-card {
  padding: 12px;
  background: white;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}
.candidate-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  border-color: var(--el-color-primary-light-5);
}
.cand-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.cand-head h4 {
  margin: 0;
  font-size: 14px;
  color: var(--el-text-color-primary);
}
.match-score {
  font-size: 12px;
  color: #ff9800;
  font-weight: bold;
}
.cand-meta {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  display: flex;
  gap: 8px;
}

.diagnosis-card {
  background: white;
  border: 1px solid var(--el-border-color-lighter);
  border-radius: 8px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.02);
}
.diagnosis-score {
  font-size: 14px;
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
  font-size: 12px;
  color: var(--el-text-color-regular);
  line-height: 1.5;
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
  padding: 16px;
  background: white;
  border-top: 1px solid var(--el-border-color-lighter);
}
:deep(.el-textarea__inner) {
  border-radius: 8px;
  background: var(--el-bg-color-page);
  border-color: transparent;
  box-shadow: none;
}
:deep(.el-textarea__inner:focus) {
  background: white;
  border-color: var(--el-color-primary);
  box-shadow: 0 0 0 1px var(--el-color-primary) inset;
}
.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
}
.hint {
  font-size: 12px;
  color: var(--el-text-color-placeholder);
}
.send-btn {
  padding: 8px 24px;
  border-radius: 20px;
}
</style>
