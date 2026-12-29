<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { DataLine, Files, Refresh, Search, Timer } from '@element-plus/icons-vue'
import {
  createLearningRecommendation,
  fetchKnowledgeBase,
  fetchLearningJobs,
  fetchLearningUsers,
  type KnowledgeResource,
  type LearningJob,
  type LearningRecommendation,
  type LearningUser,
  type RecommendedResource,
} from '../../services/learning'

const users = ref<LearningUser[]>([])
const jobs = ref<LearningJob[]>([])
const knowledgeResources = ref<KnowledgeResource[]>([])
const recommendation = ref<LearningRecommendation | null>(null)
const loading = ref(false)
const knowledgeLoading = ref(false)

const form = reactive({
  userId: undefined as number | undefined,
  jobId: undefined as number | undefined,
  availableHoursPerWeek: 8,
  targetWeeks: 4,
  persist: false,
})

const filters = reactive({
  skill: '',
  resourceType: '',
  difficulty: '',
})

const selectedUser = computed(() => users.value.find((item) => item.id === form.userId))
const selectedJob = computed(() => jobs.value.find((item) => item.id === form.jobId))
const sortedResources = computed(() => recommendation.value?.recommended_resources.slice(0, 8) || [])
const topGaps = computed(() => recommendation.value?.gap_analysis.dimension_gaps || [])
const knowledgeTypeRows = computed(() => {
  const distribution = recommendation.value?.knowledge_base_summary?.resource_type_distribution || {}
  return Object.entries(distribution).map(([type, count]) => ({ type, count }))
})

const difficultyText: Record<string, string> = {
  basic: '基础',
  intermediate: '进阶',
  advanced: '高级',
}

const typeText: Record<string, string> = {
  course: '课程',
  exercise: '练习',
  interview: '面经',
  project: '项目',
  article: '文章',
  video: '视频',
}

const severityType: Record<string, 'danger' | 'warning' | 'success' | 'info'> = {
  critical: 'danger',
  high: 'warning',
  medium: 'info',
  low: 'success',
}

const fitType: Record<string, 'success' | 'warning' | 'info'> = {
  strong: 'success',
  good: 'success',
  normal: 'warning',
  weak: 'info',
}

const loadInitialData = async () => {
  loading.value = true
  try {
    const [userRows, jobRows, resourceRows] = await Promise.all([
      fetchLearningUsers(),
      fetchLearningJobs(),
      fetchKnowledgeBase(),
    ])
    users.value = userRows
    jobs.value = jobRows
    knowledgeResources.value = resourceRows
    form.userId = userRows[0]?.id
    form.jobId = jobRows[0]?.id
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '初始化数据失败')
  } finally {
    loading.value = false
  }
}

const generateRecommendation = async () => {
  if (!form.userId || !form.jobId) {
    ElMessage.warning('请选择用户和目标岗位。')
    return
  }
  loading.value = true
  try {
    recommendation.value = await createLearningRecommendation({
      user_id: form.userId,
      target_job_id: form.jobId,
      available_hours_per_week: form.availableHoursPerWeek,
      target_weeks: form.targetWeeks,
      persist: form.persist,
    })
    ElMessage.success(form.persist ? '推荐已生成并保存学习计划。' : '推荐已生成。')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '生成推荐失败')
  } finally {
    loading.value = false
  }
}

const loadKnowledgeBase = async () => {
  knowledgeLoading.value = true
  try {
    knowledgeResources.value = await fetchKnowledgeBase({
      skill: filters.skill.trim() || undefined,
      resource_type: filters.resourceType || undefined,
      difficulty: filters.difficulty || undefined,
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '查询知识库失败')
  } finally {
    knowledgeLoading.value = false
  }
}

const resetKnowledgeFilters = async () => {
  filters.skill = ''
  filters.resourceType = ''
  filters.difficulty = ''
  await loadKnowledgeBase()
}

const scorePercent = (value: number) => Math.round(value * 100)

const openResource = (resource: RecommendedResource | KnowledgeResource) => {
  if (resource.url) {
    window.open(resource.url, '_blank', 'noopener,noreferrer')
  }
}

onMounted(loadInitialData)
</script>

<template>
  <div class="learning-page" v-loading="loading">
    <section class="control-band">
      <div class="selector-grid">
        <el-form-item label="用户">
          <el-select v-model="form.userId" filterable placeholder="选择用户">
            <el-option
              v-for="user in users"
              :key="user.id"
              :label="`${user.username} · ${user.target_position || '未设置方向'}`"
              :value="user.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="目标岗位">
          <el-select v-model="form.jobId" filterable placeholder="选择岗位">
            <el-option
              v-for="job in jobs"
              :key="job.id"
              :label="`${job.title} · ${job.company || '未知公司'}`"
              :value="job.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="每周小时">
          <el-input-number v-model="form.availableHoursPerWeek" :min="1" :max="40" />
        </el-form-item>

        <el-form-item label="周期">
          <el-input-number v-model="form.targetWeeks" :min="1" :max="12" />
        </el-form-item>
      </div>

      <div class="action-row">
        <el-checkbox v-model="form.persist">保存计划</el-checkbox>
        <el-button :icon="Refresh" @click="loadInitialData">刷新数据</el-button>
        <el-button type="primary" :icon="DataLine" @click="generateRecommendation">
          生成推荐
        </el-button>
      </div>
    </section>

    <section class="summary-band">
      <div class="summary-item">
        <span>当前用户</span>
        <strong>{{ selectedUser?.username || '-' }}</strong>
      </div>
      <div class="summary-item">
        <span>目标岗位</span>
        <strong>{{ selectedJob?.title || '-' }}</strong>
      </div>
      <div class="summary-item">
        <span>资源库</span>
        <strong>{{ recommendation?.knowledge_base_summary?.resource_count || knowledgeResources.length }}</strong>
      </div>
      <div class="summary-item">
        <span>置信度</span>
        <strong>{{ recommendation?.recommendation_meta?.confidence_score ?? '-' }}</strong>
      </div>
      <div class="summary-item">
        <span>预计时长</span>
        <strong>{{ recommendation ? `${recommendation.estimated_total_hours}h` : '-' }}</strong>
      </div>
    </section>

    <el-alert
      v-if="recommendation?.plan_id"
      class="saved-alert"
      type="success"
      :closable="false"
      :title="`学习计划已保存，plan_id：${recommendation.plan_id}`"
    />

    <el-tabs class="result-tabs" model-value="path">
      <el-tab-pane label="学习路径" name="path">
        <el-empty v-if="!recommendation" description="暂无推荐结果" />
        <el-timeline v-else>
          <el-timeline-item
            v-for="plan in recommendation.weekly_plan"
            :key="plan.week"
            :timestamp="`第 ${plan.week} 周 · ${plan.estimated_hours}h`"
            placement="top"
          >
            <div class="week-panel">
              <div class="week-head">
                <h3>{{ plan.theme }}</h3>
                <el-tag>{{ plan.focus_dimension_name }}</el-tag>
              </div>
              <div class="task-list">
                <div v-for="task in plan.tasks" :key="`${plan.week}-${task.resource_id}`" class="task-row">
                  <el-icon><Timer /></el-icon>
                  <span>{{ task.task_content }}</span>
                  <em>{{ task.estimated_hours }}h</em>
                </div>
              </div>
              <p class="milestone">{{ plan.milestone }}</p>
              <p class="review">{{ plan.review_task }}</p>
            </div>
          </el-timeline-item>
        </el-timeline>
      </el-tab-pane>

      <el-tab-pane label="推荐资源" name="resources">
        <el-empty v-if="!recommendation" description="暂无推荐结果" />
        <div v-else class="resource-grid">
          <article v-for="resource in sortedResources" :key="resource.resource_id" class="resource-card">
            <div class="resource-top">
              <h3>{{ resource.title }}</h3>
              <el-tag :type="fitType[resource.fit_level || 'normal']">
                {{ resource.fit_level || 'normal' }}
              </el-tag>
            </div>
            <div class="resource-meta">
              <el-tag size="small">{{ typeText[resource.type] || resource.type }}</el-tag>
              <el-tag size="small" type="info">{{ difficultyText[resource.difficulty] }}</el-tag>
              <span>{{ resource.estimated_hours }}h</span>
              <span>score {{ resource.priority_score }}</span>
            </div>
            <p>{{ resource.reason }}</p>
            <p class="objective">{{ resource.learning_objective }}</p>
            <div class="score-bars">
              <div v-for="(value, key) in resource.score_detail" :key="key" class="score-row">
                <span>{{ key }}</span>
                <el-progress :percentage="scorePercent(value)" :stroke-width="8" />
              </div>
            </div>
            <div class="tag-line">
              <el-tag v-for="skill in resource.matched_skills" :key="skill" size="small" effect="plain">
                {{ skill }}
              </el-tag>
            </div>
            <el-button v-if="resource.url" text type="primary" @click="openResource(resource)">打开资源</el-button>
          </article>
        </div>
      </el-tab-pane>

      <el-tab-pane label="差距分析" name="gaps">
        <el-empty v-if="!recommendation" description="暂无推荐结果" />
        <div v-else class="analysis-layout">
          <div class="gap-list">
            <div v-for="gap in topGaps" :key="gap.dimension" class="gap-row">
              <div class="gap-title">
                <strong>{{ gap.dimension_name }}</strong>
                <el-tag :type="severityType[gap.severity || 'medium']">{{ gap.severity }}</el-tag>
              </div>
              <el-progress :percentage="gap.gap" :stroke-width="10" :format="() => `${gap.current}/${gap.expected}`" />
            </div>
          </div>
          <div class="missing-panel">
            <h3>缺失技能</h3>
            <div class="tag-line">
              <el-tag
                v-for="skill in recommendation.gap_analysis.missing_skills"
                :key="skill.id"
                :type="skill.importance >= 5 ? 'danger' : 'warning'"
              >
                {{ skill.name }} · {{ skill.importance }}
              </el-tag>
            </div>
            <p>{{ recommendation.expected_improvement }}</p>
            <p>准备度：{{ recommendation.gap_analysis.readiness_score }}</p>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="知识库" name="knowledge">
        <div class="knowledge-toolbar">
          <el-input v-model="filters.skill" clearable placeholder="技能标签" :prefix-icon="Search" />
          <el-select v-model="filters.resourceType" clearable placeholder="资源类型">
            <el-option label="课程" value="course" />
            <el-option label="练习" value="exercise" />
            <el-option label="面经" value="interview" />
            <el-option label="项目" value="project" />
            <el-option label="文章" value="article" />
            <el-option label="视频" value="video" />
          </el-select>
          <el-select v-model="filters.difficulty" clearable placeholder="难度">
            <el-option label="基础" value="basic" />
            <el-option label="进阶" value="intermediate" />
            <el-option label="高级" value="advanced" />
          </el-select>
          <el-button :icon="Search" type="primary" @click="loadKnowledgeBase">查询</el-button>
          <el-button :icon="Refresh" @click="resetKnowledgeFilters">重置</el-button>
        </div>

        <div class="knowledge-layout" v-loading="knowledgeLoading">
          <el-table :data="knowledgeResources" height="430">
            <el-table-column prop="title" label="资源" min-width="220" />
            <el-table-column label="类型" width="90">
              <template #default="{ row }">{{ typeText[row.type] || row.type }}</template>
            </el-table-column>
            <el-table-column label="难度" width="90">
              <template #default="{ row }">{{ difficultyText[row.difficulty] || row.difficulty }}</template>
            </el-table-column>
            <el-table-column prop="estimated_hours" label="小时" width="80" />
            <el-table-column label="技能" min-width="220">
              <template #default="{ row }">
                <el-tag v-for="skill in row.skills" :key="skill.id" size="small" effect="plain">
                  {{ skill.name }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>

          <div class="distribution-panel">
            <h3><el-icon><Files /></el-icon>资源分布</h3>
            <div v-if="knowledgeTypeRows.length" class="distribution-list">
              <div v-for="row in knowledgeTypeRows" :key="row.type">
                <span>{{ typeText[row.type] || row.type }}</span>
                <strong>{{ row.count }}</strong>
              </div>
            </div>
            <el-empty v-else description="生成推荐后显示分布" />
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<style scoped>
.learning-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.control-band,
.summary-band,
.result-tabs {
  border: 1px solid var(--zh-color-border-soft);
  border-radius: 8px;
  background: var(--zh-color-surface);
}

.control-band {
  padding: 16px;
}

.selector-grid {
  display: grid;
  grid-template-columns: minmax(220px, 1.3fr) minmax(260px, 1.6fr) 150px 130px;
  gap: 14px;
  align-items: end;
}

.selector-grid :deep(.el-form-item) {
  margin-bottom: 0;
}

.action-row {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 10px;
  margin-top: 14px;
}

.summary-band {
  display: grid;
  grid-template-columns: repeat(5, minmax(120px, 1fr));
  gap: 1px;
  overflow: hidden;
}

.summary-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 14px 16px;
  background: rgba(255, 255, 255, 0.72);
}

.summary-item span {
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.summary-item strong {
  font-size: 18px;
}

.saved-alert {
  border-radius: 8px;
}

.result-tabs {
  padding: 8px 16px 16px;
}

.week-panel {
  border: 1px solid var(--zh-color-border-soft);
  border-radius: 8px;
  padding: 14px;
  background: #fff;
}

.week-head,
.resource-top,
.gap-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.week-head h3,
.resource-card h3,
.missing-panel h3,
.distribution-panel h3 {
  margin: 0;
  font-size: 16px;
}

.task-list {
  display: grid;
  gap: 8px;
  margin: 12px 0;
}

.task-row {
  display: grid;
  grid-template-columns: 22px 1fr auto;
  align-items: center;
  gap: 8px;
  color: var(--zh-color-text-primary);
}

.task-row em {
  color: var(--zh-color-text-secondary);
  font-style: normal;
}

.milestone,
.review,
.objective,
.resource-card p,
.missing-panel p {
  margin: 8px 0 0;
  color: var(--zh-color-text-secondary);
  line-height: 1.7;
}

.resource-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.resource-card {
  border: 1px solid var(--zh-color-border-soft);
  border-radius: 8px;
  padding: 14px;
  background: #fff;
}

.resource-meta,
.tag-line {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin-top: 10px;
}

.resource-meta span {
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.score-bars {
  display: grid;
  gap: 8px;
  margin-top: 12px;
}

.score-row {
  display: grid;
  grid-template-columns: 120px 1fr;
  align-items: center;
  gap: 10px;
  font-size: 12px;
}

.analysis-layout,
.knowledge-layout {
  display: grid;
  grid-template-columns: 1fr 300px;
  gap: 16px;
}

.gap-list {
  display: grid;
  gap: 12px;
}

.gap-row,
.missing-panel,
.distribution-panel {
  border: 1px solid var(--zh-color-border-soft);
  border-radius: 8px;
  padding: 14px;
  background: #fff;
}

.knowledge-toolbar {
  display: grid;
  grid-template-columns: minmax(160px, 1fr) 160px 140px auto auto;
  gap: 10px;
  margin-bottom: 14px;
}

.distribution-panel h3 {
  display: flex;
  align-items: center;
  gap: 8px;
}

.distribution-list {
  display: grid;
  gap: 10px;
  margin-top: 14px;
}

.distribution-list div {
  display: flex;
  justify-content: space-between;
  border-bottom: 1px solid var(--zh-color-border-soft);
  padding-bottom: 8px;
}

@media (max-width: 1100px) {
  .selector-grid,
  .summary-band,
  .resource-grid,
  .analysis-layout,
  .knowledge-layout,
  .knowledge-toolbar {
    grid-template-columns: 1fr;
  }
}
</style>
