<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  createTodo,
  getHrDashboard,
  listHrApplications,
  listTodos,
  updateTodoStatus,
  type ApplicationItem,
  type HrDashboardResponse,
  type TodoItem,
} from '../../services/recruitment'

interface TrainingSuggestion {
  key: string
  title: string
  description: string
  priority: 'low' | 'medium' | 'high' | 'urgent'
}

const loading = ref(false)
const creatingTodo = ref(false)
const errorMessage = ref('')
const dashboard = ref<HrDashboardResponse | null>(null)
const applications = ref<ApplicationItem[]>([])
const todos = ref<TodoItem[]>([])

const customTodoForm = reactive({
  title: '',
  priority: 'medium' as 'low' | 'medium' | 'high' | 'urgent',
})

const metricMap = computed<Record<string, number>>(() => {
  const map: Record<string, number> = {}
  ;(dashboard.value?.metrics ?? []).forEach((item) => {
    const numeric = Number(item.value)
    map[item.key] = Number.isNaN(numeric) ? 0 : numeric
  })
  return map
})

const totalApplications = computed(() => metricMap.value.applications ?? applications.value.length)
const reviewingCount = computed(() => metricMap.value.reviewing ?? 0)
const offerCount = computed(() => metricMap.value.offers ?? 0)
const hiredCount = computed(() => metricMap.value.hired ?? 0)

const offerRate = computed(() =>
  totalApplications.value === 0 ? 0 : Number(((offerCount.value / totalApplications.value) * 100).toFixed(1)),
)
const hireRate = computed(() =>
  totalApplications.value === 0 ? 0 : Number(((hiredCount.value / totalApplications.value) * 100).toFixed(1)),
)
const reviewingRate = computed(() =>
  totalApplications.value === 0 ? 0 : Number(((reviewingCount.value / totalApplications.value) * 100).toFixed(1)),
)

const rejectedCount = computed(() => applications.value.filter((item) => item.status === 'rejected').length)
const rejectedRate = computed(() =>
  totalApplications.value === 0 ? 0 : Number(((rejectedCount.value / totalApplications.value) * 100).toFixed(1)),
)

const qualityScore = computed(() => {
  const score = 100 - reviewingRate.value * 0.35 - rejectedRate.value * 0.45 + offerRate.value * 0.3 + hireRate.value * 0.4
  return Math.max(0, Math.min(100, Number(score.toFixed(1))))
})

const excellentSamplePool = computed(() =>
  applications.value
    .filter((item) => item.status === 'offer' || item.status === 'hired')
    .slice(0, 12)
    .map((item) => ({
      sampleId: `S${String(item.application_id).padStart(5, '0')}`,
      jobTitle: item.job_title,
      tag: item.status === 'hired' ? '录用样本' : 'Offer样本',
      updatedAt: item.last_update ? item.last_update.replace('T', ' ') : '--',
    })),
)

const optimizationTips = computed(() => {
  const tips: string[] = []
  if (reviewingRate.value > 35) {
    tips.push('筛选阶段积压较高，建议补充“候选人能力速览问题”并缩短首轮判断链路。')
  }
  if (offerRate.value < 20) {
    tips.push('Offer 转化偏低，建议在中后轮加入“业务场景题+协作题”提升识别准确度。')
  }
  if (rejectedRate.value > 40) {
    tips.push('拒绝率偏高，建议复核岗位 JD 与初筛标准是否过严。')
  }
  if (tips.length === 0) {
    tips.push('当前模型表现稳定，建议按周抽样复盘 5 个案例持续优化。')
  }
  return tips
})

const trainingSuggestions = computed<TrainingSuggestion[]>(() => {
  const items: TrainingSuggestion[] = []
  if (reviewingRate.value > 35) {
    items.push({
      key: 'reviewing-backlog',
      title: '清理筛选积压任务',
      description: '组织一次筛选标准校准会，补充“必须项/加分项”对照规则。',
      priority: 'high',
    })
  }
  if (offerRate.value < 20) {
    items.push({
      key: 'offer-low',
      title: '优化后轮面试问题模板',
      description: '增加业务实战追问和协作情景题，提升 Offer 判断准确性。',
      priority: 'high',
    })
  }
  if (hiredCount.value < 3) {
    items.push({
      key: 'hired-low',
      title: '复盘近期待录用样本',
      description: '抽取 5 份高分样本，标注“录用关键点”供后续模型训练。',
      priority: 'medium',
    })
  }
  if (items.length === 0) {
    items.push({
      key: 'steady',
      title: '维持周度标注节奏',
      description: '每周完成 10 条优秀回答标注，保持训练数据新鲜度。',
      priority: 'low',
    })
  }
  return items
})

const pendingTodos = computed(() => todos.value.filter((item) => item.status === 'pending'))

const loadTrainingData = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const [dashboardResponse, applicationsResponse, todosResponse] = await Promise.all([
      getHrDashboard(),
      listHrApplications({ page: 1, page_size: 500 }),
      listTodos({ page: 1, page_size: 100 }),
    ])
    dashboard.value = dashboardResponse
    applications.value = applicationsResponse.items
    todos.value = todosResponse.items
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '加载 AI 训练中心失败，请稍后重试。'
    ElMessage.error(errorMessage.value)
  } finally {
    loading.value = false
  }
}

const createTrainingTodo = async (title: string, priority: 'low' | 'medium' | 'high' | 'urgent') => {
  creatingTodo.value = true
  try {
    const created = await createTodo({
      title,
      priority,
      description: '由 AI 训练中心生成，请在本周内完成并复盘。',
    })
    todos.value = [created, ...todos.value]
    ElMessage.success('训练任务已加入待办。')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '创建待办失败，请稍后重试。')
  } finally {
    creatingTodo.value = false
  }
}

const toggleTodo = async (todo: TodoItem) => {
  const nextStatus = todo.status === 'completed' ? 'pending' : 'completed'
  try {
    const updated = await updateTodoStatus(todo.todo_id, nextStatus)
    todos.value = todos.value.map((item) => (item.todo_id === updated.todo_id ? updated : item))
    ElMessage.success(nextStatus === 'completed' ? '已标记完成。' : '已恢复为待办。')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '更新待办状态失败。')
  }
}

const createCustomTodo = async () => {
  const title = customTodoForm.title.trim()
  if (!title) {
    ElMessage.warning('请填写任务标题。')
    return
  }
  await createTrainingTodo(title, customTodoForm.priority)
  customTodoForm.title = ''
  customTodoForm.priority = 'medium'
}

onMounted(() => {
  void loadTrainingData()
})
</script>

<template>
  <section class="ai-training-page">
    <el-card class="header-card">
      <div class="header-top">
        <div>
          <h3>AI 训练中心</h3>
          <p>沉淀优秀样本、优化问题模板，并把训练任务闭环到待办执行。</p>
        </div>
        <el-button type="primary" :loading="loading" @click="loadTrainingData">刷新数据</el-button>
      </div>
      <div class="metric-grid">
        <el-statistic title="质量健康分" :value="qualityScore" />
        <el-statistic title="Offer 转化率" :value="offerRate" suffix="%" />
        <el-statistic title="录用转化率" :value="hireRate" suffix="%" />
        <el-statistic title="筛选积压占比" :value="reviewingRate" suffix="%" />
        <el-statistic title="待处理训练待办" :value="pendingTodos.length" />
      </div>
    </el-card>

    <el-skeleton v-if="loading" animated :rows="12" />

    <el-result v-else-if="errorMessage" icon="error" title="AI 训练中心加载失败">
      <template #sub-title>{{ errorMessage }}</template>
      <template #extra>
        <el-button type="primary" @click="loadTrainingData">重新加载</el-button>
      </template>
    </el-result>

    <template v-else>
      <el-row :gutter="12">
        <el-col :lg="10" :md="24">
          <el-card>
            <template #header>
              <span>训练建议</span>
            </template>
            <div class="suggestion-list">
              <article v-for="item in trainingSuggestions" :key="item.key" class="suggestion-item">
                <header>
                  <h4>{{ item.title }}</h4>
                  <el-tag :type="item.priority === 'high' || item.priority === 'urgent' ? 'danger' : 'warning'" size="small">
                    {{ item.priority }}
                  </el-tag>
                </header>
                <p>{{ item.description }}</p>
                <el-button
                  size="small"
                  :loading="creatingTodo"
                  @click="createTrainingTodo(item.title, item.priority)"
                >
                  加入待办
                </el-button>
              </article>
            </div>
          </el-card>
        </el-col>
        <el-col :lg="14" :md="24">
          <el-card>
            <template #header>
              <span>问题优化建议</span>
            </template>
            <ul class="tip-list">
              <li v-for="tip in optimizationTips" :key="tip">{{ tip }}</li>
            </ul>
            <el-divider />
            <el-form inline>
              <el-form-item label="自定义任务">
                <el-input v-model="customTodoForm.title" placeholder="如：复盘本周拒绝样本" style="width: 280px" />
              </el-form-item>
              <el-form-item label="优先级">
                <el-select v-model="customTodoForm.priority" style="width: 110px">
                  <el-option label="low" value="low" />
                  <el-option label="medium" value="medium" />
                  <el-option label="high" value="high" />
                  <el-option label="urgent" value="urgent" />
                </el-select>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" :loading="creatingTodo" @click="createCustomTodo">创建</el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </el-col>
      </el-row>

      <el-card>
        <template #header>
          <span>优秀回答标注池（样本）</span>
        </template>
        <el-empty v-if="excellentSamplePool.length === 0" description="暂无可用样本，先推进 Offer/录用流程。" />
        <el-table v-else :data="excellentSamplePool" border>
          <el-table-column prop="sampleId" label="样本ID" width="120" />
          <el-table-column prop="jobTitle" label="岗位" min-width="220" />
          <el-table-column prop="tag" label="样本类型" width="120" />
          <el-table-column prop="updatedAt" label="最近更新时间" width="180" />
        </el-table>
      </el-card>

      <el-card>
        <template #header>
          <span>训练待办闭环</span>
        </template>
        <el-empty v-if="todos.length === 0" description="暂无训练相关待办，先添加建议任务。" />
        <el-table v-else :data="todos" border>
          <el-table-column prop="title" label="任务" min-width="280" />
          <el-table-column prop="priority" label="优先级" width="100" />
          <el-table-column prop="status" label="状态" width="120" />
          <el-table-column label="操作" width="130">
            <template #default="{ row }">
              <el-button size="small" @click="toggleTodo(row)">
                {{ row.status === 'completed' ? '恢复待办' : '标记完成' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </template>
  </section>
</template>

<style scoped>
.ai-training-page {
  display: grid;
  gap: 14px;
}

.header-card {
  border-color: var(--zh-color-border-soft);
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.header-top h3 {
  margin: 0;
  font-size: 20px;
}

.header-top p {
  margin: 6px 0 0;
  color: var(--zh-color-text-secondary);
}

.metric-grid {
  margin-top: 14px;
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(5, minmax(0, 1fr));
}

.suggestion-list {
  display: grid;
  gap: 10px;
}

.suggestion-item {
  border: 1px solid var(--zh-color-border-soft);
  border-radius: 10px;
  padding: 10px;
  background: #fff;
}

.suggestion-item header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.suggestion-item h4 {
  margin: 0;
  font-size: 14px;
}

.suggestion-item p {
  margin: 8px 0 10px;
  color: var(--zh-color-text-secondary);
  line-height: 1.5;
}

.tip-list {
  margin: 0;
  padding-left: 20px;
  display: grid;
  gap: 8px;
  color: var(--zh-color-text-secondary);
}

@media (max-width: 1080px) {
  .metric-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .metric-grid {
    grid-template-columns: 1fr;
  }
}
</style>
