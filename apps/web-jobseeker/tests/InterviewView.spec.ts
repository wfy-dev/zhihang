import { flushPromises, mount } from '@vue/test-utils'
import { defineComponent, h, nextTick } from 'vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import InterviewView from '../src/views/jobseeker/InterviewView.vue'

const elementPlusMocks = vi.hoisted(() => ({
  messageSuccess: vi.fn(),
  messageWarning: vi.fn(),
  messageError: vi.fn(),
}))

const recruitmentMocks = vi.hoisted(() => ({
  createInterviewChatSession: vi.fn(),
  finalizeInterviewChatSession: vi.fn(),
  getApplicationDetail: vi.fn(),
  getInterviewChatReport: vi.fn(),
  getInterviewChatSession: vi.fn(),
  listInterviewWorkflowHistory: vi.fn(),
  listMyApplications: vi.fn(),
  operateInterviewChatSession: vi.fn(),
  runInterviewWorkflow: vi.fn(),
  sendInterviewChatMessage: vi.fn(),
  streamInterviewChatSessionEvents: vi.fn(),
}))

vi.mock('element-plus', () => ({
  ElMessage: {
    success: elementPlusMocks.messageSuccess,
    warning: elementPlusMocks.messageWarning,
    error: elementPlusMocks.messageError,
  },
}))

vi.mock('../src/services/recruitment', () => ({
  createInterviewChatSession: recruitmentMocks.createInterviewChatSession,
  finalizeInterviewChatSession: recruitmentMocks.finalizeInterviewChatSession,
  getApplicationDetail: recruitmentMocks.getApplicationDetail,
  getInterviewChatReport: recruitmentMocks.getInterviewChatReport,
  getInterviewChatSession: recruitmentMocks.getInterviewChatSession,
  listInterviewWorkflowHistory: recruitmentMocks.listInterviewWorkflowHistory,
  listMyApplications: recruitmentMocks.listMyApplications,
  operateInterviewChatSession: recruitmentMocks.operateInterviewChatSession,
  runInterviewWorkflow: recruitmentMocks.runInterviewWorkflow,
  sendInterviewChatMessage: recruitmentMocks.sendInterviewChatMessage,
  streamInterviewChatSessionEvents: recruitmentMocks.streamInterviewChatSessionEvents,
}))

const createPassThroughStub = (name: string) =>
  defineComponent({
    name,
    setup(_, { slots }) {
      return () => h('div', { 'data-stub': name }, slots.default?.())
    },
  })

const ElTabsStub = defineComponent({
  name: 'ElTabs',
  props: {
    modelValue: {
      type: String,
      default: '',
    },
  },
  emits: ['update:modelValue'],
  setup(props, { slots }) {
    return () => h('div', { 'data-tabs-model': props.modelValue }, slots.default?.())
  },
})

const ElInputStub = defineComponent({
  name: 'ElInput',
  props: {
    modelValue: {
      type: [String, Number],
      default: '',
    },
    type: {
      type: String,
      default: 'text',
    },
    placeholder: {
      type: String,
      default: '',
    },
    disabled: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const emitValue = (event: Event) => {
      const target = event.target as HTMLInputElement | HTMLTextAreaElement
      emit('update:modelValue', target.value)
    }
    return () =>
      props.type === 'textarea'
        ? h('textarea', {
            value: String(props.modelValue ?? ''),
            placeholder: props.placeholder,
            disabled: props.disabled,
            onInput: emitValue,
          })
        : h('input', {
            value: String(props.modelValue ?? ''),
            placeholder: props.placeholder,
            disabled: props.disabled,
            onInput: emitValue,
          })
  },
})

const ElSelectStub = defineComponent({
  name: 'ElSelect',
  props: {
    modelValue: {
      type: [String, Number],
      default: '',
    },
    disabled: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['update:modelValue'],
  setup(props, { emit, slots }) {
    return () =>
      h(
        'select',
        {
          value: String(props.modelValue ?? ''),
          disabled: props.disabled,
          onChange: (event: Event) => {
            const target = event.target as HTMLSelectElement
            emit('update:modelValue', target.value)
          },
        },
        slots.default?.(),
      )
  },
})

const ElOptionStub = defineComponent({
  name: 'ElOption',
  props: {
    label: {
      type: String,
      default: '',
    },
    value: {
      type: String,
      default: '',
    },
  },
  setup(props) {
    return () => h('option', { value: props.value }, props.label || props.value)
  },
})

const ElButtonStub = defineComponent({
  name: 'ElButton',
  props: {
    disabled: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['click'],
  setup(props, { emit, slots }) {
    return () =>
      h(
        'button',
        {
          disabled: props.disabled,
          onClick: (event: MouseEvent) => emit('click', event),
        },
        slots.default?.(),
      )
  },
})

const ElSwitchStub = defineComponent({
  name: 'ElSwitch',
  props: {
    modelValue: {
      type: Boolean,
      default: false,
    },
    disabled: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    return () =>
      h('input', {
        type: 'checkbox',
        checked: props.modelValue,
        disabled: props.disabled,
        onChange: (event: Event) => {
          const target = event.target as HTMLInputElement
          emit('update:modelValue', target.checked)
        },
      })
  },
})

const ElTableColumnStub = defineComponent({
  name: 'ElTableColumn',
  setup(_, { slots }) {
    return () => h('div', { 'data-stub': 'el-table-column' }, slots.default?.({ row: {} }))
  },
})
const globalStubs = {
  'el-alert': createPassThroughStub('el-alert'),
  'el-button': ElButtonStub,
  'el-card': createPassThroughStub('el-card'),
  'el-descriptions': createPassThroughStub('el-descriptions'),
  'el-descriptions-item': createPassThroughStub('el-descriptions-item'),
  'el-divider': createPassThroughStub('el-divider'),
  'el-drawer': createPassThroughStub('el-drawer'),
  'el-empty': createPassThroughStub('el-empty'),
  'el-input': ElInputStub,
  'el-option': ElOptionStub,
  'el-pagination': createPassThroughStub('el-pagination'),
  'el-select': ElSelectStub,
  'el-space': createPassThroughStub('el-space'),
  'el-switch': ElSwitchStub,
  'el-tab-pane': createPassThroughStub('el-tab-pane'),
  'el-table': createPassThroughStub('el-table'),
  'el-table-column': ElTableColumnStub,
  'el-tabs': ElTabsStub,
  'el-tag': createPassThroughStub('el-tag'),
  'el-timeline': createPassThroughStub('el-timeline'),
  'el-timeline-item': createPassThroughStub('el-timeline-item'),
}

const createDeferred = () => {
  let resolve: (() => void) | null = null
  const promise = new Promise<void>((resolver) => {
    resolve = resolver
  })
  return {
    promise,
    resolve: () => resolve?.(),
  }
}

type StreamController = {
  close: ReturnType<typeof vi.fn>
  resolve: () => void
}

let streamControllers: StreamController[] = []

const buildSessionSnapshot = (
  overrides: Partial<Record<string, unknown>> = {},
) => ({
  session_id: 101,
  request_id: 'req-chat-1',
  user_id: '1',
  target_job_title: '后端开发工程师',
  status: 'in_progress',
  interview_mode: 'text',
  current_stage: 'self_intro',
  started_at: '2026-05-28T10:00:00+00:00',
  ended_at: null,
  total_answered: 1,
  total_questions: 2,
  can_finalize: true,
  pending_question_order: 2,
  messages: [
    {
      role: 'interviewer',
      content: '请简要介绍一下你的项目经历。',
      timestamp: '2026-05-28T10:00:00+00:00',
      phase: 'self_intro',
      question_order: 1,
    },
    {
      role: 'candidate',
      content: '我负责过后端服务重构与性能优化。',
      timestamp: '2026-05-28T10:00:10+00:00',
      phase: 'self_intro',
      question_order: 1,
    },
  ],
  latest_feedback: {
    score: 82,
    feedback: '回答较完整，建议补充量化结果。',
    dimension_hint: '沟通表达',
  },
  ...overrides,
})

const buildChatReport = (
  overrides: Partial<Record<string, unknown>> = {},
) => ({
  session_id: 101,
  request_id: 'req-chat-1',
  status: 'ok',
  user_id: '1',
  target_job_title: '后端开发工程师',
  started_at: '2026-05-28T10:00:00+00:00',
  interview_session: null,
  diagnosis_report: null,
  learning_path: null,
  errors: [],
  observability: null,
  ...overrides,
})

const mountInterviewView = () =>
  mount(InterviewView, {
    global: {
      directives: {
        loading: {},
      },
      stubs: globalStubs,
    },
  })

const clickButtonByText = async (wrapper: ReturnType<typeof mount>, text: string) => {
  const button = wrapper.findAll('button').find((item) => item.text().includes(text))
  expect(button, `按钮不存在：${text}`).toBeTruthy()
  await button!.trigger('click')
  await flushPromises()
  await nextTick()
}

const createChatSession = async (wrapper: ReturnType<typeof mount>) => {
  await clickButtonByText(wrapper, '新建会话')
  await flushPromises()
  await nextTick()
}

beforeEach(() => {
  streamControllers = []
  vi.clearAllMocks()
  recruitmentMocks.listInterviewWorkflowHistory.mockResolvedValue({
    items: [],
    page: 1,
    page_size: 10,
    total: 0,
  })
  recruitmentMocks.listMyApplications.mockResolvedValue({
    items: [],
    page: 1,
    page_size: 12,
    total: 0,
  })
  recruitmentMocks.runInterviewWorkflow.mockResolvedValue({
    request_id: 'workflow-1',
    status: 'ok',
    user_id: '1',
    target_job_title: '后端开发工程师',
    started_at: '2026-05-28T10:00:00+00:00',
    interview_session: null,
    diagnosis_report: null,
    learning_path: null,
    errors: [],
    observability: null,
  })
  recruitmentMocks.createInterviewChatSession.mockResolvedValue(buildSessionSnapshot())
  recruitmentMocks.getInterviewChatSession.mockResolvedValue(buildSessionSnapshot())
  recruitmentMocks.getInterviewChatReport.mockResolvedValue(buildChatReport())
  recruitmentMocks.finalizeInterviewChatSession.mockResolvedValue(buildChatReport())
  recruitmentMocks.sendInterviewChatMessage.mockResolvedValue({
    session: buildSessionSnapshot({ total_answered: 2, total_questions: 3 }),
    next_question: '请描述一个你处理线上事故的案例。',
  })
  recruitmentMocks.operateInterviewChatSession.mockImplementation(async (_sessionId: number, payload: { action: string }) => {
    const action = payload.action
    if (action === 'pause') {
      return {
        session: buildSessionSnapshot({ status: 'paused' }),
        action_message: '会话已暂停，可稍后继续。',
      }
    }
    if (action === 'resume') {
      return {
        session: buildSessionSnapshot({ status: 'in_progress' }),
        action_message: '会话已恢复。',
      }
    }
    if (action === 'finish') {
      return {
        session: buildSessionSnapshot({ status: 'finalizing' }),
        action_message: '会话已结束，可继续执行 finalize 生成完整报告。',
      }
    }
    return {
      session: buildSessionSnapshot(),
      action_message: `action:${action}`,
    }
  })
  recruitmentMocks.getApplicationDetail.mockResolvedValue({
    application: {
      application_id: 1,
      job_id: 1,
      job_title: '后端开发工程师',
      company_name: '示例公司',
      resume_id: 1,
      status: 'applied',
      match_score: 80,
      cover_letter: null,
      applied_time: '2026-05-28T10:00:00+00:00',
      last_update: '2026-05-28T10:00:00+00:00',
    },
    logs: [],
  })
  recruitmentMocks.streamInterviewChatSessionEvents.mockImplementation(async () => {
    const deferred = createDeferred()
    const close = vi.fn(() => deferred.resolve())
    streamControllers.push({
      close,
      resolve: deferred.resolve,
    })
    return {
      close,
      closed: deferred.promise,
    }
  })
})

afterEach(() => {
  vi.useRealTimers()
})

describe('InterviewView chat automation', () => {
  it('switches chat/workflow mode and reconnects stream when returning to chat', async () => {
    const wrapper = mountInterviewView()
    await flushPromises()

    await createChatSession(wrapper)
    expect(recruitmentMocks.streamInterviewChatSessionEvents).toHaveBeenCalledTimes(1)
    expect(streamControllers).toHaveLength(1)

    const firstStream = streamControllers[0]
    wrapper.findComponent(ElTabsStub).vm.$emit('update:modelValue', 'workflow')
    await nextTick()
    expect(firstStream.close).toHaveBeenCalledTimes(1)

    wrapper.findComponent(ElTabsStub).vm.$emit('update:modelValue', 'chat')
    await flushPromises()
    expect(recruitmentMocks.streamInterviewChatSessionEvents).toHaveBeenCalledTimes(2)
  })

  it('reconnects SSE stream when reconnect action is triggered', async () => {
    const wrapper = mountInterviewView()
    await flushPromises()

    await createChatSession(wrapper)
    expect(recruitmentMocks.streamInterviewChatSessionEvents).toHaveBeenCalledTimes(1)
    const firstStream = streamControllers[0]

    await clickButtonByText(wrapper, '重连实时流')

    expect(firstStream.close).toHaveBeenCalledTimes(1)
    expect(recruitmentMocks.streamInterviewChatSessionEvents).toHaveBeenCalledTimes(2)
  })

  it('covers action branches for hint/skip/redo/pause/resume/finish', async () => {
    const wrapper = mountInterviewView()
    await flushPromises()
    await createChatSession(wrapper)

    await clickButtonByText(wrapper, '提示')
    await clickButtonByText(wrapper, '跳过')
    await clickButtonByText(wrapper, '重答上一题')
    await clickButtonByText(wrapper, '暂停')
    await clickButtonByText(wrapper, '恢复')
    await clickButtonByText(wrapper, '结束问答')

    const actions = recruitmentMocks.operateInterviewChatSession.mock.calls.map(([, payload]) => payload.action)
    expect(actions).toEqual(['hint', 'skip', 'redo', 'pause', 'resume', 'finish'])
  })

  it('handles finalize and report readback flow', async () => {
    const wrapper = mountInterviewView()
    await flushPromises()
    await createChatSession(wrapper)

    recruitmentMocks.getInterviewChatSession.mockResolvedValue(
      buildSessionSnapshot({
        status: 'completed',
        ended_at: '2026-05-28T10:30:00+00:00',
      }),
    )

    await clickButtonByText(wrapper, '生成报告')
    expect(recruitmentMocks.finalizeInterviewChatSession).toHaveBeenCalledWith(101)
    expect(recruitmentMocks.getInterviewChatSession).toHaveBeenCalled()

    await clickButtonByText(wrapper, '加载会话')
    expect(recruitmentMocks.getInterviewChatReport).toHaveBeenCalledTimes(1)

    await clickButtonByText(wrapper, '读取报告')
    expect(recruitmentMocks.getInterviewChatReport).toHaveBeenCalledTimes(2)
  })
})