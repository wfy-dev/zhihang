<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import {
  createInterviewChatSession,
  finalizeInterviewChatSession,
  getApplicationDetail,
  getInterviewChatReport,
  getInterviewChatSession,
  listInterviewWorkflowHistory,
  listMyApplications,
  operateInterviewChatSession,
  runInterviewWorkflow,
  sendInterviewChatMessage,
  streamInterviewChatSessionEvents,
  type ApplicationDetailResponse,
  type ApplicationListResponse,
  type InterviewChatActionType,
  type InterviewChatReportResponse,
  type InterviewChatSessionStreamSnapshotEvent,
  type InterviewChatSessionSnapshot,
  type InterviewChatStreamSubscription,
  type InterviewWorkflowHistoryItem,
  type InterviewWorkflowResponse,
} from '../../services/recruitment'
const entryMode = ref<'chat' | 'workflow'>('chat')

const workflowLoading = ref(false)
const workflowResult = ref<InterviewWorkflowResponse | null>(null)
const workflowHistory = ref<InterviewWorkflowHistoryItem[]>([])
const workflowHistoryLoading = ref(false)
const workflowHistoryPagination = reactive({
  page: 1,
  page_size: 10,
  total: 0,
})
const workflowForm = reactive({
  target_job_title: '后端开发工程师',
  request_id: '',
})
const chatSessionLoading = ref(false)
const chatActionLoading = ref(false)
const chatFinalizeLoading = ref(false)
const chatReportLoading = ref(false)
const chatSessionIdInput = ref('')
const chatSession = ref<InterviewChatSessionSnapshot | null>(null)
const chatReport = ref<InterviewChatReportResponse | null>(null)
const chatForm = reactive<{
  target_job_title: string
  request_id: string
  interview_mode: 'text' | 'voice'
  answer: string
}>({
  target_job_title: '后端开发工程师',
  request_id: '',
  interview_mode: 'text',
  answer: '',
})
interface SpeechRecognitionLike {
  lang: string
  continuous: boolean
  interimResults: boolean
  onresult: ((event: any) => void) | null
  onerror: ((event: any) => void) | null
  onend: (() => void) | null
  start: () => void
  stop: () => void
}

type SpeechRecognitionCtor = new () => SpeechRecognitionLike

const chatStreamSubscription = ref<InterviewChatStreamSubscription | null>(null)
const chatStreamConnecting = ref(false)
const chatStreamActive = ref(false)
const chatStreamManualStop = ref(false)
const chatStreamLastEventId = ref<string | null>(null)
const chatStreamServerTime = ref<string | null>(null)
const chatStreamReconnectTimer = ref<number | null>(null)

const chatRecognitionCtor = ref<SpeechRecognitionCtor | null>(null)
const chatRecognition = ref<SpeechRecognitionLike | null>(null)
const chatVoiceInputSupported = ref(false)
const chatSpeechOutputSupported = ref(false)
const chatVoiceListening = ref(false)
const chatAutoSpeakEnabled = ref(false)
const chatSpokenMessageKey = ref('')

const loading = ref(false)
const detailLoading = ref(false)
const detailVisible = ref(false)
const detail = ref<ApplicationDetailResponse | null>(null)
const pagination = reactive({
  page: 1,
  page_size: 12,
})
const filters = reactive({
  status: '',
})
const response = ref<ApplicationListResponse>({
  items: [],
  page: 1,
  page_size: 12,
  total: 0,
})

const statusOptions = [
  { label: '已投递', value: 'applied' },
  { label: '筛选中', value: 'reviewing' },
  { label: '面试中', value: 'interview' },
  { label: 'Offer', value: 'offer' },
  { label: '已录用', value: 'hired' },
  { label: '不通过', value: 'rejected' },
  { label: '已撤回', value: 'withdrawn' },
]

const operatorLabelMap: Record<string, string> = {
  hr: 'HR',
  admin: '管理员',
  job_seeker: '求职者',
}
const dimensionLabelMap: Record<string, string> = {
  professional_skill: '专业技能',
  project_experience: '项目经验',
  communication: '沟通表达',
  learning_ability: '学习能力',
  pressure_resistance: '抗压能力',
  career_fit: '岗位匹配',
}
const phaseLabelMap: Record<string, string> = {
  self_intro: '自我介绍',
  skill_probe: '技能追问',
  project_deep_dive: '项目深挖',
  pressure_simulation: '高压模拟',
}
const nodeLabelMap: Record<string, string> = {
  interviewer: 'interviewer',
  diagnosis: 'diagnosis',
  planner: 'planner',
}

const getStatusLabel = (status: string): string =>
  statusOptions.find((item) => item.value === status)?.label || status

const getStatusTagType = (status: string): 'success' | 'info' | 'warning' | 'danger' => {
  if (status === 'hired' || status === 'offer') {
    return 'success'
  }
  if (status === 'interview' || status === 'reviewing') {
    return 'warning'
  }
  if (status === 'rejected' || status === 'withdrawn') {
    return 'danger'
  }
  return 'info'
}

const buildChatMessageKey = (sessionId: number, message: InterviewChatSessionSnapshot['messages'][number]): string =>
  `${sessionId}:${message.role}:${message.timestamp}:${message.question_order ?? 0}:${message.content}`

const clearChatStreamReconnectTimer = () => {
  if (chatStreamReconnectTimer.value !== null && typeof window !== 'undefined') {
    window.clearTimeout(chatStreamReconnectTimer.value)
  }
  chatStreamReconnectTimer.value = null
}

const stopChatSessionStream = (manual = false) => {
  if (manual) {
    chatStreamManualStop.value = true
  }
  clearChatStreamReconnectTimer()
  const current = chatStreamSubscription.value
  chatStreamSubscription.value = null
  if (current) {
    current.close()
  }
  chatStreamConnecting.value = false
  chatStreamActive.value = false
}

const scheduleChatSessionStreamReconnect = (sessionId: number) => {
  if (chatStreamManualStop.value || entryMode.value !== 'chat' || typeof window === 'undefined') {
    return
  }
  if (chatSession.value?.session_id !== sessionId) {
    return
  }
  if (chatSession.value && ['completed', 'failed'].includes(chatSession.value.status)) {
    return
  }
  clearChatStreamReconnectTimer()
  chatStreamReconnectTimer.value = window.setTimeout(() => {
    if (chatStreamManualStop.value || entryMode.value !== 'chat') {
      return
    }
    if (chatSession.value?.session_id !== sessionId) {
      return
    }
    void startChatSessionStream(sessionId)
  }, 800)
}

const speakText = (content: string) => {
  if (!chatSpeechOutputSupported.value || typeof window === 'undefined') {
    return
  }
  const normalized = content.trim()
  if (!normalized) {
    return
  }
  window.speechSynthesis.cancel()
  const utterance = new SpeechSynthesisUtterance(normalized)
  utterance.lang = 'zh-CN'
  utterance.rate = 1
  window.speechSynthesis.speak(utterance)
}

const stopSpeaking = () => {
  if (!chatSpeechOutputSupported.value || typeof window === 'undefined') {
    return
  }
  window.speechSynthesis.cancel()
}

const speakLatestInterviewerQuestion = (force = false) => {
  const session = chatSession.value
  if (!session) {
    return
  }
  const latestInterviewerMessage = [...session.messages].reverse().find((item) => item.role === 'interviewer')
  if (!latestInterviewerMessage) {
    return
  }
  const messageKey = buildChatMessageKey(session.session_id, latestInterviewerMessage)
  if (!force && messageKey === chatSpokenMessageKey.value) {
    return
  }
  chatSpokenMessageKey.value = messageKey
  speakText(latestInterviewerMessage.content)
}

const appendVoiceTranscript = (transcript: string) => {
  const normalized = transcript.trim()
  if (!normalized) {
    return
  }
  chatForm.answer = chatForm.answer ? `${chatForm.answer}\n${normalized}` : normalized
}

const resolveRecognitionCtor = (): SpeechRecognitionCtor | null => {
  if (typeof window === 'undefined') {
    return null
  }
  const ctor = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
  if (!ctor) {
    return null
  }
  return ctor as SpeechRecognitionCtor
}

const ensureChatRecognition = (): SpeechRecognitionLike | null => {
  if (chatRecognition.value) {
    return chatRecognition.value
  }
  const ctor = chatRecognitionCtor.value || resolveRecognitionCtor()
  if (!ctor) {
    return null
  }
  chatRecognitionCtor.value = ctor
  const recognition = new ctor()
  recognition.lang = 'zh-CN'
  recognition.continuous = false
  recognition.interimResults = false
  recognition.onresult = (event: any) => {
    const results = event?.results
    if (!results || typeof results.length !== 'number') {
      return
    }
    const startIndex = typeof event?.resultIndex === 'number' ? event.resultIndex : 0
    let finalTranscript = ''
    for (let index = startIndex; index < results.length; index += 1) {
      const currentResult = results[index]
      if (!currentResult || !currentResult[0]?.transcript) {
        continue
      }
      if (currentResult.isFinal ?? true) {
        finalTranscript += String(currentResult[0].transcript)
      }
    }
    appendVoiceTranscript(finalTranscript)
  }
  recognition.onerror = (event: any) => {
    chatVoiceListening.value = false
    const detail = event?.error ? String(event.error) : 'unknown'
    ElMessage.warning(`语音输入失败：${detail}`)
  }
  recognition.onend = () => {
    chatVoiceListening.value = false
  }
  chatRecognition.value = recognition
  return recognition
}

const stopVoiceInput = () => {
  if (!chatVoiceListening.value) {
    return
  }
  chatVoiceListening.value = false
  chatRecognition.value?.stop()
}

const startVoiceInput = () => {
  if (!chatVoiceInputSupported.value) {
    ElMessage.warning('当前浏览器不支持语音输入。')
    return
  }
  if (!chatSession.value) {
    ElMessage.warning('请先创建或加载会话。')
    return
  }
  if (!chatCanSendMessage.value) {
    ElMessage.warning('当前会话状态不支持继续语音作答。')
    return
  }
  if (chatVoiceListening.value) {
    stopVoiceInput()
    return
  }
  const recognition = ensureChatRecognition()
  if (!recognition) {
    ElMessage.warning('语音识别初始化失败，请检查浏览器能力。')
    return
  }
  try {
    recognition.start()
    chatVoiceListening.value = true
  } catch (error) {
    chatVoiceListening.value = false
    ElMessage.warning(error instanceof Error ? error.message : '语音输入启动失败。')
  }
}

const handleSpeakLatestQuestion = () => {
  if (!chatSpeechOutputSupported.value) {
    ElMessage.warning('当前浏览器不支持语音朗读。')
    return
  }
  speakLatestInterviewerQuestion(true)
}

const applyChatStreamSnapshot = (
  payload: InterviewChatSessionStreamSnapshotEvent,
  context: { eventId?: string },
) => {
  chatSession.value = payload.session
  chatSessionIdInput.value = String(payload.session.session_id)
  if (context.eventId) {
    chatStreamLastEventId.value = context.eventId
  }
  chatStreamServerTime.value = payload.server_time || null
  if (chatAutoSpeakEnabled.value || chatForm.interview_mode === 'voice') {
    speakLatestInterviewerQuestion()
  }
}

const startChatSessionStream = async (sessionId: number, resetLastEventId = false) => {
  if (entryMode.value !== 'chat') {
    return
  }
  chatStreamManualStop.value = false
  stopChatSessionStream()
  if (resetLastEventId) {
    chatStreamLastEventId.value = null
  }
  chatStreamConnecting.value = true
  try {
    const subscription = await streamInterviewChatSessionEvents(sessionId, {
      poll_interval: 1.2,
      max_events: 240,
      last_event_id: chatStreamLastEventId.value || undefined,
      onSnapshot: applyChatStreamSnapshot,
      onDone: (_, context) => {
        if (context.eventId) {
          chatStreamLastEventId.value = context.eventId
        }
      },
      onError: (message, context) => {
        if (context.eventId) {
          chatStreamLastEventId.value = context.eventId
        }
        if (!chatStreamManualStop.value) {
          ElMessage.warning(message)
        }
      },
    })
    chatStreamSubscription.value = subscription
    chatStreamConnecting.value = false
    chatStreamActive.value = true
    void subscription.closed.finally(() => {
      if (chatStreamSubscription.value !== subscription) {
        return
      }
      chatStreamSubscription.value = null
      chatStreamConnecting.value = false
      chatStreamActive.value = false
      scheduleChatSessionStreamReconnect(sessionId)
    })
  } catch (error) {
    chatStreamConnecting.value = false
    chatStreamActive.value = false
    if (!chatStreamManualStop.value) {
      ElMessage.error(error instanceof Error ? error.message : '会话实时流连接失败。')
    }
  }
}

const handleReconnectChatStream = () => {
  if (!chatSession.value) {
    ElMessage.warning('请先创建或加载会话。')
    return
  }
  void startChatSessionStream(chatSession.value.session_id)
}

const handleDisconnectChatStream = () => {
  stopChatSessionStream(true)
}

const getOperatorLabel = (operatorType: string | null): string => {
  if (!operatorType) {
    return '系统'
  }
  return operatorLabelMap[operatorType] || operatorType
}

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')
const formatScore = (score: number | null | undefined): string => (typeof score === 'number' ? score.toFixed(1) : '--')
const getDimensionLabel = (dimension: string): string => dimensionLabelMap[dimension] || dimension
const getPhaseLabel = (phase: string): string => phaseLabelMap[phase] || phase
const getWorkflowStatusTagType = (
  status: InterviewWorkflowResponse['status'],
): 'success' | 'warning' | 'danger' => {
  if (status === 'ok') {
    return 'success'
  }
  if (status === 'partial') {
    return 'warning'
  }
  return 'danger'
}
const getRetryStatusTagType = (status: string): 'success' | 'warning' | 'danger' | 'info' => {
  if (status === 'success') {
    return 'success'
  }
  if (status === 'failed') {
    return 'danger'
  }
  if (status === 'retrying') {
    return 'warning'
  }
  return 'info'
}
const workflowHistoryRows = computed(() => workflowHistory.value)
const retryLogRows = computed(() => workflowResult.value?.observability?.retry_logs || [])
const chatMessageRows = computed(() => chatSession.value?.messages || [])
const chatCanSendMessage = computed(() => {
  if (!chatSession.value) {
    return false
  }
  return !['paused', 'finalizing', 'completed', 'failed'].includes(chatSession.value.status)
})
const chatCanFinalize = computed(() => {
  if (!chatSession.value) {
    return false
  }
  return chatSession.value.total_answered > 0 && ['in_progress', 'finalizing', 'completed'].includes(chatSession.value.status)
})
const chatStreamStatusText = computed(() => {
  if (chatStreamActive.value) {
    return '已连接'
  }
  if (chatStreamConnecting.value) {
    return '连接中'
  }
  return '未连接'
})
const chatStreamStatusTagType = computed<'success' | 'warning' | 'info'>(() => {
  if (chatStreamActive.value) {
    return 'success'
  }
  if (chatStreamConnecting.value) {
    return 'warning'
  }
  return 'info'
})

const cloneWorkflowResult = (value: InterviewWorkflowResponse): InterviewWorkflowResponse =>
  JSON.parse(JSON.stringify(value)) as InterviewWorkflowResponse
const loadWorkflowHistory = async (resetPage = false) => {
  if (resetPage) {
    workflowHistoryPagination.page = 1
  }
  workflowHistoryLoading.value = true
  try {
    const historyResponse = await listInterviewWorkflowHistory({
      page: workflowHistoryPagination.page,
      page_size: workflowHistoryPagination.page_size,
    })
    workflowHistory.value = historyResponse.items
    workflowHistoryPagination.total = historyResponse.total
    workflowHistoryPagination.page = historyResponse.page
    workflowHistoryPagination.page_size = historyResponse.page_size
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载智能体执行历史失败，请稍后重试。')
  } finally {
    workflowHistoryLoading.value = false
  }
}

const handleLoadHistory = (requestId: string) => {
  const target = workflowHistory.value.find((item) => item.request_id === requestId)
  if (!target) {
    ElMessage.warning('未找到对应历史结果。')
    return
  }
  workflowResult.value = cloneWorkflowResult(target)
  workflowForm.target_job_title = target.target_job_title
  workflowForm.request_id = target.request_id
  ElMessage.success(`已回载历史结果：${requestId}`)
}
const handleWorkflowHistoryPageChange = (page: number) => {
  workflowHistoryPagination.page = page
  void loadWorkflowHistory()
}

const handleRefreshWorkflowHistory = () => {
  void loadWorkflowHistory()
}

const getChatRoleLabel = (role: string): string => {
  if (role === 'interviewer') {
    return '面试官'
  }
  if (role === 'candidate') {
    return '你'
  }
  return '系统'
}

const getChatStatusTagType = (status: string): 'success' | 'warning' | 'danger' | 'info' => {
  if (status === 'completed') {
    return 'success'
  }
  if (status === 'paused' || status === 'finalizing') {
    return 'warning'
  }
  if (status === 'failed') {
    return 'danger'
  }
  return 'info'
}

const handleCreateChatSession = async () => {
  const targetJobTitle = chatForm.target_job_title.trim()
  if (!targetJobTitle) {
    ElMessage.warning('请先填写目标岗位。')
    return
  }
  chatSessionLoading.value = true
  try {
    const snapshot = await createInterviewChatSession({
      target_job_title: targetJobTitle,
      request_id: chatForm.request_id.trim() || undefined,
      interview_mode: chatForm.interview_mode,
    })
    chatSession.value = snapshot
    chatSessionIdInput.value = String(snapshot.session_id)
    chatForm.answer = ''
    chatReport.value = null
    ElMessage.success(`会话已创建（#${snapshot.session_id}）。`)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '创建会话失败，请稍后重试。')
  } finally {
    chatSessionLoading.value = false
  }
}

const handleLoadChatSession = async () => {
  const sessionId = Number(chatSessionIdInput.value)
  if (!Number.isInteger(sessionId) || sessionId <= 0) {
    ElMessage.warning('请输入有效的 session_id。')
    return
  }
  chatSessionLoading.value = true
  try {
    const snapshot = await getInterviewChatSession(sessionId)
    chatSession.value = snapshot
    chatForm.target_job_title = snapshot.target_job_title
    chatReport.value = null
    if (['completed', 'finalizing'].includes(snapshot.status)) {
      try {
        chatReport.value = await getInterviewChatReport(sessionId)
      } catch {}
    }
    ElMessage.success(`会话 #${sessionId} 已加载。`)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载会话失败，请稍后重试。')
  } finally {
    chatSessionLoading.value = false
  }
}

const handleSendChatMessage = async () => {
  if (!chatSession.value) {
    ElMessage.warning('请先创建或加载会话。')
    return
  }
  if (!chatCanSendMessage.value) {
    ElMessage.warning('当前会话状态不允许继续作答。')
    return
  }
  
  // 获取并清理回答内容
  const answer = chatForm.answer.trim()
  
  // 严格验证：确保回答不为空且长度合理
  if (!answer || answer.length === 0) {
    ElMessage.warning('请输入回答内容后再提交。')
    return
  }
  
  if (answer.length < 3) {
    ElMessage.warning('回答内容过短，请至少输入 3 个字符。')
    return
  }
  
  console.log('[Interview] 准备发送回答:', {
    sessionId: chatSession.value.session_id,
    answerLength: answer.length,
    answerPreview: answer.substring(0, 50) + '...'
  })
  
  chatSessionLoading.value = true
  try {
    const response = await sendInterviewChatMessage(chatSession.value.session_id, { answer })
    chatSession.value = response.session
    chatForm.answer = ''
    
    if (response.next_question) {
      ElMessage.success('✅ 回答已提交，已进入下一题。')
    } else {
      ElMessage.success('✅ 回答已提交。')
    }
  } catch (error) {
    const errorMsg = error instanceof Error ? error.message : '提交回答失败'
    console.error('[Interview] 提交回答失败:', error)
    
    // 根据错误类型显示不同的提示
    if (errorMsg.includes('不能为空')) {
      ElMessage.error('❌ 回答内容为空，请重新输入后提交。')
    } else if (errorMsg.includes('没有待回答')) {
      ElMessage.warning('⚠️ 当前没有待回答的问题，请点击"结束问答"生成报告。')
    } else if (errorMsg.includes('400')) {
      ElMessage.error('❌ 请求格式错误，请检查回答内容后重试。')
    } else {
      ElMessage.error(`❌ ${errorMsg}`)
    }
  } finally {
    chatSessionLoading.value = false
  }
}

const handleChatAction = async (action: InterviewChatActionType) => {
  if (!chatSession.value) {
    ElMessage.warning('请先创建或加载会话。')
    return
  }
  chatActionLoading.value = true
  try {
    const response = await operateInterviewChatSession(chatSession.value.session_id, { action })
    chatSession.value = response.session
    if (response.action_message) {
      ElMessage.success(response.action_message)
    }
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '执行会话动作失败，请稍后重试。')
  } finally {
    chatActionLoading.value = false
  }
}

const handleFinalizeChatSession = async () => {
  if (!chatSession.value) {
    ElMessage.warning('请先创建或加载会话。')
    return
  }
  if (!chatCanFinalize.value) {
    ElMessage.warning('请先至少完成一轮问答后再生成报告。')
    return
  }
  chatFinalizeLoading.value = true
  try {
    const report = await finalizeInterviewChatSession(chatSession.value.session_id)
    chatReport.value = report
    chatSession.value = await getInterviewChatSession(chatSession.value.session_id)
    ElMessage.success('对话式面试报告已生成。')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '生成报告失败，请稍后重试。')
  } finally {
    chatFinalizeLoading.value = false
  }
}

const handleLoadChatReport = async () => {
  if (!chatSession.value) {
    ElMessage.warning('请先创建或加载会话。')
    return
  }
  chatReportLoading.value = true
  try {
    chatReport.value = await getInterviewChatReport(chatSession.value.session_id)
    ElMessage.success('报告加载成功。')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载报告失败，请稍后重试。')
  } finally {
    chatReportLoading.value = false
  }
}

const loadData = async (resetPage = false) => {
  if (resetPage) {
    pagination.page = 1
  }
  loading.value = true
  try {
    response.value = await listMyApplications({
      page: pagination.page,
      page_size: pagination.page_size,
      status: filters.status || undefined,
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载投递进度失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

const handleRunWorkflow = async () => {
  const targetJobTitle = workflowForm.target_job_title.trim()
  if (!targetJobTitle) {
    ElMessage.warning('请填写目标岗位。')
    return
  }

  workflowLoading.value = true
  try {
    workflowResult.value = await runInterviewWorkflow({
      target_job_title: targetJobTitle,
      request_id: workflowForm.request_id.trim() || undefined,
    })
    await loadWorkflowHistory(true)

    if (workflowResult.value.status === 'ok') {
      ElMessage.success('智能体编排执行成功。')
    } else if (workflowResult.value.status === 'partial') {
      ElMessage.warning('智能体编排执行完成，但存在部分异常。')
    } else {
      ElMessage.error('智能体编排执行失败，请根据错误信息排查。')
    }
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '智能体编排调用失败，请稍后重试。')
  } finally {
    workflowLoading.value = false
  }
}

const getDimensionRows = (scores: Record<string, number> | null | undefined) => {
  if (!scores) {
    return []
  }
  return Object.entries(scores).map(([dimension, score]) => ({
    dimension,
    label: getDimensionLabel(dimension),
    score,
  }))
}

const getNodeTimingRows = () => {
  const nodeTimings = workflowResult.value?.observability?.node_timings_ms
  if (!nodeTimings) {
    return []
  }
  return Object.entries(nodeTimings).map(([node, timing]) => ({
    node,
    label: nodeLabelMap[node] || node,
    timing: Number(timing),
  }))
}

const handlePageChange = (page: number) => {
  pagination.page = page
  void loadData()
}

const handleOpenDetail = async (applicationId: number) => {
  detailVisible.value = true
  detailLoading.value = true
  detail.value = null
  try {
    detail.value = await getApplicationDetail(applicationId)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载投递详情失败，请稍后重试。')
  } finally {
    detailLoading.value = false
  }
}

watch(
  () => chatSession.value?.session_id,
  (sessionId, previousSessionId) => {
    if (!sessionId) {
      stopChatSessionStream(true)
      return
    }
    chatSessionIdInput.value = String(sessionId)
    if (entryMode.value === 'chat' && sessionId !== previousSessionId) {
      void startChatSessionStream(sessionId, true)
    }
  },
)

watch(
  () => chatSession.value?.messages.length ?? 0,
  () => {
    if (chatAutoSpeakEnabled.value || chatForm.interview_mode === 'voice') {
      speakLatestInterviewerQuestion()
    }
  },
)

watch(chatAutoSpeakEnabled, (enabled) => {
  if (enabled) {
    speakLatestInterviewerQuestion()
  }
})

watch(entryMode, (mode) => {
  if (mode !== 'chat') {
    stopChatSessionStream(true)
    stopVoiceInput()
    stopSpeaking()
    return
  }
  if (chatSession.value?.session_id) {
    void startChatSessionStream(chatSession.value.session_id)
  }
})

onMounted(() => {
  chatRecognitionCtor.value = resolveRecognitionCtor()
  chatVoiceInputSupported.value = Boolean(chatRecognitionCtor.value)
  chatSpeechOutputSupported.value =
    typeof window !== 'undefined' &&
    'speechSynthesis' in window &&
    typeof SpeechSynthesisUtterance !== 'undefined'
  void loadWorkflowHistory(true)
  void loadData(true)
})

onBeforeUnmount(() => {
  stopChatSessionStream(true)
  stopVoiceInput()
  stopSpeaking()
})
</script>

<template>
  <section class="interview-page">
    <el-card class="workflow-card">
      <template #header>
        <div class="section-head">
          <div>
            <span>智能面试入口</span>
            <p class="head-subtitle">支持「对话式面试」与「一键闭环」双入口，面试过程与结果统一沉淀。</p>
          </div>
        </div>
      </template>
      <el-tabs v-model="entryMode" class="entry-tabs">
        <el-tab-pane label="对话式面试" name="chat">
          <div class="chat-session-form">
            <el-input v-model="chatForm.target_job_title" placeholder="目标岗位（例如：后端开发工程师）" />
            <el-input v-model="chatForm.request_id" placeholder="可选：request_id（链路追踪）" />
            <el-select v-model="chatForm.interview_mode">
              <el-option label="文本模式（推荐）" value="text" />
              <el-option label="语音模式（语音输入 + 朗读）" value="voice" />
            </el-select>
            <el-button type="primary" :loading="chatSessionLoading" @click="handleCreateChatSession">新建会话</el-button>
          </div>
          <div class="chat-session-toolbar">
            <el-input v-model="chatSessionIdInput" placeholder="输入 session_id 恢复会话" clearable />
            <el-button :loading="chatSessionLoading" @click="handleLoadChatSession">加载会话</el-button>
            <template v-if="chatSession">
              <el-tag type="info" effect="light">session #{{ chatSession.session_id }}</el-tag>
              <el-tag :type="getChatStatusTagType(chatSession.status)" effect="light">{{ chatSession.status }}</el-tag>
              <el-tag effect="plain">{{ getPhaseLabel(chatSession.current_stage) }}</el-tag>
              <el-tag type="success" effect="plain">已答 {{ chatSession.total_answered }}/{{ chatSession.total_questions }}</el-tag>
            </template>
            <el-tag :type="chatStreamStatusTagType" effect="plain">实时流：{{ chatStreamStatusText }}</el-tag>
            <el-tag v-if="chatStreamServerTime" type="info" effect="plain">服务端：{{ formatTime(chatStreamServerTime) }}</el-tag>
            <el-button text :disabled="!chatSession || chatStreamConnecting" @click="handleReconnectChatStream">
              重连实时流
            </el-button>
            <el-button text :disabled="!chatStreamActive" @click="handleDisconnectChatStream">断开实时流</el-button>
          </div>

          <el-empty
            v-if="!chatSession"
            description="先创建会话，再通过聊天方式逐题作答。"
            :image-size="70"
          />
          <template v-else>
            <div class="chat-layout">
              <article class="chat-main-panel">
                <div class="chat-message-list">
                  <el-empty v-if="chatMessageRows.length === 0" description="暂无消息" :image-size="52" />
                  <div
                    v-for="(message, idx) in chatMessageRows"
                    :key="`${message.timestamp}-${message.role}-${idx}`"
                    class="chat-message-item"
                    :class="`is-${message.role}`"
                  >
                    <div class="chat-message-meta">
                      <strong>{{ getChatRoleLabel(message.role) }}</strong>
                      <span>{{ message.phase ? getPhaseLabel(message.phase) : '系统消息' }}</span>
                      <small>{{ formatTime(message.timestamp) }}</small>
                    </div>
                    <p>{{ message.content }}</p>
                  </div>
                </div>
                <div class="chat-answer-area">
                  <el-input
                    v-model="chatForm.answer"
                    type="textarea"
                    :rows="4"
                    maxlength="4000"
                    show-word-limit
                    placeholder="输入你的回答，建议按：背景-行动-结果（STAR）组织。"
                    :disabled="!chatCanSendMessage || chatSessionLoading || chatActionLoading"
                  />
                  <div class="chat-answer-actions">
                    <el-button
                      type="primary"
                      :loading="chatSessionLoading"
                      :disabled="!chatCanSendMessage"
                      @click="handleSendChatMessage"
                    >
                      发送回答
                    </el-button>
                    <el-button
                      :loading="chatActionLoading"
                      :disabled="!chatCanSendMessage"
                      @click="handleChatAction('hint')"
                    >
                      提示
                    </el-button>
                    <el-button
                      :loading="chatActionLoading"
                      :disabled="!chatCanSendMessage"
                      @click="handleChatAction('skip')"
                    >
                      跳过
                    </el-button>
                    <el-button
                      :loading="chatActionLoading"
                      :disabled="chatSession.total_answered <= 0"
                      @click="handleChatAction('redo')"
                    >
                      重答上一题
                    </el-button>
                    <el-button
                      :disabled="!chatVoiceInputSupported || !chatCanSendMessage"
                      @click="startVoiceInput"
                    >
                      {{ chatVoiceListening ? '停止语音输入' : '语音输入' }}
                    </el-button>
                  </div>
                </div>
              </article>

              <aside class="chat-side-panel">
                <h4>即时反馈</h4>
                <el-empty v-if="!chatSession.latest_feedback" description="答题后显示反馈" :image-size="48" />
                <div v-else class="chat-feedback-box">
                  <el-tag type="success" effect="light">实时得分：{{ formatScore(chatSession.latest_feedback.score) }}</el-tag>
                  <p>{{ chatSession.latest_feedback.feedback || '暂无反馈' }}</p>
                  <small>关注维度：{{ chatSession.latest_feedback.dimension_hint || '--' }}</small>
                </div>

                <el-divider />
                <h4>会话控制</h4>
                <div class="chat-control-actions">
                  <el-button
                    :loading="chatActionLoading"
                    :disabled="chatSession.status === 'paused' || ['completed', 'failed'].includes(chatSession.status)"
                    @click="handleChatAction('pause')"
                  >
                    暂停
                  </el-button>
                  <el-button
                    :loading="chatActionLoading"
                    :disabled="chatSession.status !== 'paused'"
                    @click="handleChatAction('resume')"
                  >
                    恢复
                  </el-button>
                  <el-button
                    type="warning"
                    :loading="chatActionLoading"
                    :disabled="!chatCanSendMessage || chatSession.total_answered <= 0"
                    @click="handleChatAction('finish')"
                  >
                    结束问答
                  </el-button>
                </div>

                <el-divider />
                <h4>报告输出</h4>
                <div class="chat-control-actions">
                  <el-button type="primary" :loading="chatFinalizeLoading" :disabled="!chatCanFinalize" @click="handleFinalizeChatSession">
                    生成报告
                  </el-button>
                  <el-button :loading="chatReportLoading" @click="handleLoadChatReport">读取报告</el-button>
                </div>

                <el-divider />
                <h4>语音交互</h4>
                <div class="chat-control-actions">
                  <el-button :disabled="!chatSpeechOutputSupported" @click="handleSpeakLatestQuestion">朗读最新题目</el-button>
                  <el-button :disabled="!chatSpeechOutputSupported" @click="stopSpeaking">停止朗读</el-button>
                  <el-switch
                    v-model="chatAutoSpeakEnabled"
                    active-text="自动朗读新题目"
                    :disabled="!chatSpeechOutputSupported"
                  />
                </div>
                <small v-if="!chatVoiceInputSupported || !chatSpeechOutputSupported" class="chat-voice-hint">
                  当前浏览器语音能力受限：输入={{ chatVoiceInputSupported ? '可用' : '不可用' }}，朗读={{ chatSpeechOutputSupported ? '可用' : '不可用' }}。
                </small>
              </aside>
            </div>

            <el-card class="chat-report-card" shadow="never">
              <template #header>
                <div class="section-head">
                  <span>对话式报告</span>
                  <el-tag v-if="chatReport" type="success" effect="light">session #{{ chatReport.session_id }}</el-tag>
                </div>
              </template>
              <el-empty v-if="!chatReport" description="完成问答后，可生成并查看报告。" :image-size="56" />
              <template v-else>
                <el-descriptions :column="4" border class="workflow-overview">
                  <el-descriptions-item label="request_id">{{ chatReport.request_id }}</el-descriptions-item>
                  <el-descriptions-item label="状态">
                    <el-tag :type="getWorkflowStatusTagType(chatReport.status)" effect="light">{{ chatReport.status }}</el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="目标岗位">{{ chatReport.target_job_title }}</el-descriptions-item>
                  <el-descriptions-item label="开始时间">{{ formatTime(chatReport.started_at) }}</el-descriptions-item>
                </el-descriptions>
                <div class="workflow-grid">
                  <article class="workflow-panel">
                    <h4>会话摘要</h4>
                    <template v-if="chatReport.interview_session">
                      <div class="panel-meta">
                        <el-tag effect="light">难度：{{ chatReport.interview_session.difficulty }}</el-tag>
                        <el-tag type="success" effect="light">总分：{{ formatScore(chatReport.interview_session.overall_score) }}</el-tag>
                      </div>
                      <div class="tag-group">
                        <el-tag
                          v-for="row in getDimensionRows(chatReport.interview_session.dimension_scores)"
                          :key="row.dimension"
                          size="small"
                          effect="plain"
                        >
                          {{ row.label }} {{ formatScore(row.score) }}
                        </el-tag>
                      </div>
                    </template>
                    <el-empty v-else description="无会话摘要" :image-size="50" />
                  </article>
                  <article class="workflow-panel">
                    <h4>能力诊断</h4>
                    <template v-if="chatReport.diagnosis_report">
                      <div class="panel-meta">
                        <el-tag type="success" effect="light">
                          诊断总分：{{ formatScore(chatReport.diagnosis_report.overall_score) }}
                        </el-tag>
                      </div>
                      <div class="tag-group">
                        <el-tag
                          v-for="gap in chatReport.diagnosis_report.top_gap_dimensions"
                          :key="gap"
                          type="warning"
                          size="small"
                        >
                          {{ getDimensionLabel(gap) }}
                        </el-tag>
                      </div>
                    </template>
                    <el-empty v-else description="无诊断数据" :image-size="50" />
                  </article>
                  <article class="workflow-panel">
                    <h4>学习路径</h4>
                    <template v-if="chatReport.learning_path">
                      <div class="panel-meta">
                        <el-tag effect="light">周期：{{ chatReport.learning_path.total_weeks }} 周</el-tag>
                        <el-tag type="success" effect="light">
                          总时长：{{ formatScore(chatReport.learning_path.estimated_total_hours) }}h
                        </el-tag>
                      </div>
                      <div class="week-list">
                        <div v-for="week in chatReport.learning_path.weeks" :key="week.week" class="week-item">
                          <strong>第 {{ week.week }} 周｜{{ week.theme }}</strong>
                          <p>{{ week.milestone }}</p>
                        </div>
                      </div>
                    </template>
                    <el-empty v-else description="无学习路径" :image-size="50" />
                  </article>
                </div>
              </template>
            </el-card>
          </template>
        </el-tab-pane>
        <el-tab-pane label="快速闭环" name="workflow">

      <div class="workflow-form">
        <el-input v-model="workflowForm.target_job_title" placeholder="请输入目标岗位，如：后端开发工程师" />
        <el-input v-model="workflowForm.request_id" placeholder="可选：request_id（便于链路追踪）" />
        <el-button type="primary" :loading="workflowLoading" @click="handleRunWorkflow">运行智能体闭环</el-button>
      </div>

      <el-empty
        v-if="!workflowResult"
        description="尚未触发智能体编排，填写岗位后点击“运行智能体闭环”。"
        :image-size="70"
      />

      <template v-else>
        <el-descriptions :column="4" border class="workflow-overview">
          <el-descriptions-item label="request_id">{{ workflowResult.request_id }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getWorkflowStatusTagType(workflowResult.status)" effect="light">
              {{ workflowResult.status }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="目标岗位">{{ workflowResult.target_job_title }}</el-descriptions-item>
          <el-descriptions-item label="开始时间">{{ formatTime(workflowResult.started_at) }}</el-descriptions-item>
        </el-descriptions>

        <el-alert
          v-if="workflowResult.errors.length"
          class="workflow-errors"
          type="warning"
          :closable="false"
          show-icon
          :title="`执行异常：${workflowResult.errors.join('；')}`"
        />

        <div class="workflow-grid">
          <article class="workflow-panel">
            <h4>面试会话</h4>
            <template v-if="workflowResult.interview_session">
              <div class="panel-meta">
                <el-tag effect="light">难度：{{ workflowResult.interview_session.difficulty }}</el-tag>
                <el-tag effect="light" type="success">
                  总分：{{ formatScore(workflowResult.interview_session.overall_score) }}
                </el-tag>
              </div>
              <div class="tag-group">
                <el-tag
                  v-for="row in getDimensionRows(workflowResult.interview_session.dimension_scores)"
                  :key="row.dimension"
                  size="small"
                  effect="plain"
                >
                  {{ row.label }} {{ formatScore(row.score) }}
                </el-tag>
              </div>
              <div class="question-list">
                <div
                  v-for="record in workflowResult.interview_session.question_records.slice(0, 4)"
                  :key="record.question_id"
                  class="question-item"
                >
                  <div class="question-head">
                    <strong>{{ getPhaseLabel(record.phase) }}</strong>
                    <span>{{ formatScore(record.score) }}</span>
                  </div>
                  <p>{{ record.question }}</p>
                  <small>{{ record.feedback }}</small>
                </div>
              </div>
            </template>
            <el-empty v-else description="无面试会话输出" :image-size="55" />
          </article>

          <article class="workflow-panel">
            <h4>能力诊断</h4>
            <template v-if="workflowResult.diagnosis_report">
              <div class="panel-meta">
                <el-tag effect="light" type="success">
                  诊断总分：{{ formatScore(workflowResult.diagnosis_report.overall_score) }}
                </el-tag>
              </div>
              <div class="tag-group">
                <el-tag
                  v-for="gap in workflowResult.diagnosis_report.top_gap_dimensions"
                  :key="gap"
                  type="warning"
                  size="small"
                >
                  {{ getDimensionLabel(gap) }}
                </el-tag>
              </div>
              <ul class="suggestion-list">
                <li v-for="item in workflowResult.diagnosis_report.improvement_suggestions" :key="item.dimension">
                  <strong>{{ item.title }}</strong>
                  <p>{{ item.action_items.join('；') }}</p>
                </li>
              </ul>
            </template>
            <el-empty v-else description="无诊断报告输出" :image-size="55" />
          </article>

          <article class="workflow-panel">
            <h4>学习路径</h4>
            <template v-if="workflowResult.learning_path">
              <div class="panel-meta">
                <el-tag effect="light">周期：{{ workflowResult.learning_path.total_weeks }} 周</el-tag>
                <el-tag effect="light" type="success">
                  总时长：{{ formatScore(workflowResult.learning_path.estimated_total_hours) }}h
                </el-tag>
              </div>
              <div class="week-list">
                <div v-for="week in workflowResult.learning_path.weeks" :key="week.week" class="week-item">
                  <strong>第 {{ week.week }} 周｜{{ week.theme }}</strong>
                  <p>{{ week.milestone }}</p>
                  <ul>
                    <li v-for="task in week.tasks" :key="task.task_id">
                      {{ task.title }}（{{ formatScore(task.estimated_hours) }}h）
                    </li>
                  </ul>
                </div>
              </div>
            </template>
            <el-empty v-else description="无学习路径输出" :image-size="55" />
          </article>
        </div>

        <el-card class="observability-card" shadow="never">
          <template #header>
            <div class="section-head">
              <span>可观测性</span>
              <el-tag v-if="workflowResult.observability?.failed_node" type="danger" effect="light">
                failed_node: {{ workflowResult.observability.failed_node }}
              </el-tag>
            </div>
          </template>
          <el-table :data="getNodeTimingRows()" size="small" border>
            <el-table-column prop="label" label="节点" width="160" />
            <el-table-column label="耗时(ms)">
              <template #default="{ row }">{{ formatScore(row.timing) }}</template>
            </el-table-column>
          </el-table>

          <el-divider content-position="left">重试日志</el-divider>
          <el-empty v-if="retryLogRows.length === 0" description="暂无重试日志" :image-size="50" />
          <el-table v-else :data="retryLogRows" size="small" border>
            <el-table-column label="节点" width="140">
              <template #default="{ row }">{{ nodeLabelMap[row.node] || row.node }}</template>
            </el-table-column>
            <el-table-column prop="attempt" label="尝试次数" width="100" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getRetryStatusTagType(row.status)" effect="light">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="耗时(ms)" width="110">
              <template #default="{ row }">{{ formatScore(row.duration_ms) }}</template>
            </el-table-column>
            <el-table-column prop="error" label="错误信息" min-width="220" />
            <el-table-column label="时间" width="190">
              <template #default="{ row }">{{ formatTime(row.timestamp) }}</template>
            </el-table-column>
          </el-table>
        </el-card>

        <el-card class="history-card" shadow="never">
          <template #header>
            <div class="section-head">
              <span>执行历史（按 request_id）</span>
              <el-button text :loading="workflowHistoryLoading" @click="handleRefreshWorkflowHistory">
                刷新
              </el-button>
            </div>
          </template>
          <el-empty
            v-if="!workflowHistoryLoading && workflowHistoryRows.length === 0"
            description="暂无历史记录"
            :image-size="50"
          />
          <el-table v-else v-loading="workflowHistoryLoading" :data="workflowHistoryRows" size="small" border>
            <el-table-column prop="request_id" label="request_id" min-width="220" />
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getWorkflowStatusTagType(row.status)" effect="light">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="target_job_title" label="目标岗位" min-width="150" />
            <el-table-column label="触发时间" width="190">
              <template #default="{ row }">{{ formatTime(row.invoked_at || row.started_at) }}</template>
            </el-table-column>
            <el-table-column label="失败节点" width="150">
              <template #default="{ row }">{{ row.observability?.failed_node || '--' }}</template>
            </el-table-column>
            <el-table-column label="操作" width="100" fixed="right">
              <template #default="{ row }">
                <el-button size="small" @click="handleLoadHistory(row.request_id)">回载</el-button>
              </template>
            </el-table-column>
          </el-table>
          <div class="pagination-wrap">
            <el-pagination
              background
              layout="total, prev, pager, next"
              :total="workflowHistoryPagination.total"
              :current-page="workflowHistoryPagination.page"
              :page-size="workflowHistoryPagination.page_size"
              @current-change="handleWorkflowHistoryPageChange"
            />
          </div>
        </el-card>
      </template>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-card>
      <template #header>
        <div class="section-head">
          <span>投递进度中心</span>
          <el-space>
            <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 150px">
              <el-option
                v-for="option in statusOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              />
            </el-select>
            <el-button type="primary" @click="loadData(true)">筛选</el-button>
          </el-space>
        </div>
      </template>

      <el-table v-loading="loading" :data="response.items" border>
        <el-table-column prop="job_title" label="岗位" min-width="210" />
        <el-table-column prop="company_name" label="公司" min-width="150" />
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)" effect="light">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="投递时间" width="190">
          <template #default="{ row }">
            {{ formatTime(row.applied_time) }}
          </template>
        </el-table-column>
        <el-table-column label="最近更新" width="190">
          <template #default="{ row }">
            {{ formatTime(row.last_update) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleOpenDetail(row.application_id)">状态日志</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="response.total"
          :current-page="pagination.page"
          :page-size="pagination.page_size"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <el-drawer v-model="detailVisible" title="投递状态日志" size="44%">
      <div v-loading="detailLoading">
        <template v-if="detail">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="岗位">{{ detail.application.job_title }}</el-descriptions-item>
            <el-descriptions-item label="公司">{{ detail.application.company_name || '--' }}</el-descriptions-item>
            <el-descriptions-item label="当前状态">
              <el-tag :type="getStatusTagType(detail.application.status)" effect="light">
                {{ getStatusLabel(detail.application.status) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="求职附言">
              {{ detail.application.cover_letter || '无' }}
            </el-descriptions-item>
          </el-descriptions>

          <el-divider>流转记录</el-divider>
          <el-empty v-if="detail.logs.length === 0" description="暂无状态日志" :image-size="80" />
          <el-timeline v-else>
            <el-timeline-item
              v-for="log in detail.logs"
              :key="log.log_id"
              :timestamp="formatTime(log.created_at)"
              placement="top"
            >
              <div class="log-title">
                <el-tag :type="getStatusTagType(log.to_status)" effect="light">
                  {{ getStatusLabel(log.to_status) }}
                </el-tag>
                <span>
                  {{ log.from_status ? `${getStatusLabel(log.from_status)} → ` : '' }}{{ getStatusLabel(log.to_status) }}
                </span>
              </div>
              <p class="log-meta">操作者：{{ getOperatorLabel(log.operator_type) }}</p>
              <p class="log-remark">{{ log.remark || '无备注' }}</p>
            </el-timeline-item>
          </el-timeline>
        </template>
      </div>
    </el-drawer>
  </section>
</template>

<style scoped>
.interview-page {
  display: grid;
  gap: 16px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.head-subtitle {
  margin: 6px 0 0;
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.entry-tabs {
  margin-top: -6px;
}

.chat-session-form {
  display: grid;
  grid-template-columns: 1.6fr 1.1fr 0.8fr auto;
  gap: 10px;
  margin-bottom: 12px;
  padding: 12px;
  border: 1px solid rgba(77, 166, 255, 0.22);
  border-radius: var(--zh-radius-md);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.95) 0%, rgba(247, 251, 255, 0.92) 100%);
}

.chat-session-toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 12px;
  padding: 10px 12px;
  border: var(--zh-border-base);
  border-radius: var(--zh-radius-md);
  background: rgba(255, 255, 255, 0.82);
}

.chat-session-toolbar .el-input {
  max-width: 280px;
}

.chat-layout {
  display: grid;
  grid-template-columns: 1.8fr 1fr;
  gap: 12px;
}

.chat-main-panel,
.chat-side-panel {
  border: 1px solid rgba(77, 166, 255, 0.2);
  border-radius: var(--zh-radius-md);
  padding: 12px;
  background: linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
  box-shadow: 0 10px 24px rgba(30, 41, 59, 0.06);
}

.chat-side-panel h4 {
  margin: 0;
}

.chat-message-list {
  display: grid;
  gap: 8px;
  max-height: 420px;
  overflow: auto;
  padding-right: 4px;
}

.chat-message-item {
  border: var(--zh-border-base);
  border-radius: var(--zh-radius-sm);
  padding: 10px;
  background: var(--zh-color-surface-soft);
}

.chat-message-item.is-candidate {
  border-color: rgba(77, 166, 255, 0.32);
  background: rgba(77, 166, 255, 0.12);
}

.chat-message-item.is-system {
  border-style: dashed;
  background: var(--zh-color-surface-muted);
}

.chat-message-meta {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  color: var(--zh-color-text-secondary);
  font-size: 12px;
}

.chat-message-item p {
  margin: 6px 0 0;
  white-space: pre-wrap;
  color: var(--zh-color-text-primary);
}

.chat-answer-area {
  margin-top: 10px;
  display: grid;
  gap: 10px;
}

.chat-answer-actions,
.chat-control-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.chat-control-actions {
  margin-top: 10px;
}

.chat-feedback-box p {
  margin: 8px 0 0;
  color: var(--zh-color-text-primary);
}

.chat-feedback-box small {
  display: inline-block;
  margin-top: 6px;
  color: var(--zh-color-text-secondary);
}

.chat-voice-hint {
  display: inline-block;
  margin-top: 8px;
  color: var(--zh-color-text-secondary);
  font-size: 12px;
}

.chat-report-card {
  margin-top: 12px;
}

.workflow-form {
  display: grid;
  grid-template-columns: 1.6fr 1fr auto;
  gap: 10px;
  margin-bottom: 14px;
  padding: 12px;
  border: 1px solid rgba(77, 166, 255, 0.2);
  border-radius: var(--zh-radius-md);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.95) 0%, rgba(247, 251, 255, 0.9) 100%);
}

.workflow-overview,
.workflow-errors {
  margin-bottom: 12px;
}

.workflow-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.workflow-panel {
  border: 1px solid rgba(77, 166, 255, 0.2);
  border-radius: var(--zh-radius-md);
  padding: 12px;
  background: linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
}

.workflow-panel h4 {
  margin: 0 0 10px;
}

.panel-meta,
.tag-group {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.question-list,
.week-list {
  display: grid;
  gap: 8px;
}

.question-item,
.week-item {
  border: var(--zh-border-base);
  border-radius: var(--zh-radius-sm);
  padding: 8px;
  background: var(--zh-color-surface-soft);
}

.question-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.question-item p,
.week-item p {
  margin: 6px 0 0;
  color: var(--zh-color-text-primary);
}

.question-item small {
  display: inline-block;
  margin-top: 6px;
  color: var(--zh-color-text-secondary);
}

.week-item ul {
  margin: 6px 0 0;
  padding-left: 18px;
}

.suggestion-list {
  margin: 8px 0 0;
  padding-left: 16px;
  display: grid;
  gap: 8px;
}

.suggestion-list p {
  margin: 4px 0 0;
  color: var(--zh-color-text-secondary);
}

.observability-card {
  margin-top: 12px;
}

.pagination-wrap {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}

.log-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.log-meta {
  margin: 6px 0 0;
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.log-remark {
  margin: 4px 0 0;
  color: var(--zh-color-text-primary);
}

.interview-page :deep(.el-card:first-child) {
  border: 1px solid rgba(77, 166, 255, 0.24);
  background:
    radial-gradient(circle at 88% 8%, rgba(122, 181, 132, 0.18), transparent 30%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.96) 0%, rgba(247, 251, 255, 0.92) 100%);
}

@media (max-width: 1200px) {
  .chat-layout {
    grid-template-columns: 1fr;
  }
  .workflow-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 900px) {
  .chat-session-form {
    grid-template-columns: 1fr;
  }
  .workflow-form {
    grid-template-columns: 1fr;
  }
}
</style>
