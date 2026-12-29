<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  createHrJob,
  getHrDashboard,
  listHrApplications,
  listHrJobs,
  updateHrApplicationStatus,
  updateHrJobStatus,
  type ApplicationListResponse,
  type HrDashboardResponse,
  type JobItem,
  type JobListResponse,
} from '../../services/recruitment'

const loadingDashboard = ref(false)
const loadingJobs = ref(false)
const loadingApplications = ref(false)
const creatingJob = ref(false)
const updatingJobStatusId = ref<number | null>(null)
const updatingApplicationStatusId = ref<number | null>(null)

const dashboard = ref<HrDashboardResponse | null>(null)
const jobsResponse = ref<JobListResponse>({
  items: [],
  page: 1,
  page_size: 10,
  total: 0,
})
const applicationsResponse = ref<ApplicationListResponse>({
  items: [],
  page: 1,
  page_size: 10,
  total: 0,
})

const jobFilters = reactive({
  status: '',
})
const applicationFilters = reactive({
  status: '',
  job_id: undefined as number | undefined,
})
const jobPagination = reactive({
  page: 1,
  page_size: 10,
})
const applicationPagination = reactive({
  page: 1,
  page_size: 10,
})

const jobStatusDraft = reactive<Record<number, string>>({})
const applicationStatusDraft = reactive<Record<number, string>>({})
const applicationRemarkDraft = reactive<Record<number, string>>({})

const createForm = reactive({
  title: '',
  category: '',
  city: '',
  salary_type: 'month',
  salary_min: undefined as number | undefined,
  salary_max: undefined as number | undefined,
  experience_required: '',
  education_required: '',
  description: '',
  requirements: '',
  status: 'published',
})

const metricItems = computed(() => dashboard.value?.metrics ?? [])
const unreadNotifications = computed(() => dashboard.value?.unread_notifications ?? 0)
const pendingTodos = computed(() => dashboard.value?.pending_todos ?? 0)
const jobOptions = computed(() =>
  jobsResponse.value.items.map((item) => ({
    label: item.title,
    value: item.job_id,
  })),
)

const jobStatusOptions = [
  { label: '待发布', value: 'pending' },
  { label: '已发布', value: 'published' },
  { label: '已关闭', value: 'closed' },
  { label: '已下线', value: 'offline' },
]

const applicationStatusOptions = [
  { label: '已投递', value: 'applied' },
  { label: '筛选中', value: 'reviewing' },
  { label: '面试中', value: 'interview' },
  { label: 'Offer', value: 'offer' },
  { label: '已录用', value: 'hired' },
  { label: '不通过', value: 'rejected' },
  { label: '已撤回', value: 'withdrawn' },
]

const getStatusLabel = (status: string): string => {
  const option = applicationStatusOptions.find((item) => item.value === status)
  return option?.label || status
}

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

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

const formatSalary = (job: JobItem): string => {
  if (job.salary_min === null || job.salary_max === null) {
    return '面议'
  }
  return `${job.salary_min} - ${job.salary_max}`
}

const initJobStatusDraft = () => {
  jobsResponse.value.items.forEach((item) => {
    jobStatusDraft[item.job_id] = item.status
  })
}

const initApplicationStatusDraft = () => {
  applicationsResponse.value.items.forEach((item) => {
    applicationStatusDraft[item.application_id] = item.status
    if (!(item.application_id in applicationRemarkDraft)) {
      applicationRemarkDraft[item.application_id] = ''
    }
  })
}

const loadDashboard = async () => {
  loadingDashboard.value = true
  try {
    dashboard.value = await getHrDashboard()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载HR看板失败，请稍后重试。')
  } finally {
    loadingDashboard.value = false
  }
}

const loadJobs = async (resetPage = false) => {
  if (resetPage) {
    jobPagination.page = 1
  }
  loadingJobs.value = true
  try {
    jobsResponse.value = await listHrJobs({
      mine: true,
      page: jobPagination.page,
      page_size: jobPagination.page_size,
      status: jobFilters.status || undefined,
    })
    initJobStatusDraft()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载岗位列表失败，请稍后重试。')
  } finally {
    loadingJobs.value = false
  }
}

const loadApplications = async (resetPage = false) => {
  if (resetPage) {
    applicationPagination.page = 1
  }
  loadingApplications.value = true
  try {
    applicationsResponse.value = await listHrApplications({
      page: applicationPagination.page,
      page_size: applicationPagination.page_size,
      status: applicationFilters.status || undefined,
      job_id: applicationFilters.job_id,
    })
    initApplicationStatusDraft()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载投递列表失败，请稍后重试。')
  } finally {
    loadingApplications.value = false
  }
}

const reloadAll = async () => {
  await Promise.all([loadDashboard(), loadJobs(), loadApplications()])
}

const handleCreateJob = async () => {
  const title = createForm.title.trim()
  if (!title) {
    ElMessage.warning('请填写岗位名称。')
    return
  }
  if (
    createForm.salary_min !== undefined &&
    createForm.salary_max !== undefined &&
    createForm.salary_min > createForm.salary_max
  ) {
    ElMessage.warning('薪资下限不能大于上限。')
    return
  }

  creatingJob.value = true
  try {
    await createHrJob({
      title,
      category: createForm.category || undefined,
      city: createForm.city || undefined,
      salary_type: createForm.salary_type || 'month',
      salary_min: createForm.salary_min,
      salary_max: createForm.salary_max,
      experience_required: createForm.experience_required || undefined,
      education_required: createForm.education_required || undefined,
      description: createForm.description || undefined,
      requirements: createForm.requirements || undefined,
      status: createForm.status,
    })
    ElMessage.success('岗位发布成功。')
    createForm.title = ''
    createForm.category = ''
    createForm.city = ''
    createForm.salary_min = undefined
    createForm.salary_max = undefined
    createForm.experience_required = ''
    createForm.education_required = ''
    createForm.description = ''
    createForm.requirements = ''
    await Promise.all([loadDashboard(), loadJobs(true)])
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '岗位发布失败，请稍后重试。')
  } finally {
    creatingJob.value = false
  }
}

const handleJobFilter = () => {
  void loadJobs(true)
}

const handleApplicationFilter = () => {
  void loadApplications(true)
}

const handleUpdateJobStatus = async (job: JobItem) => {
  const nextStatus = jobStatusDraft[job.job_id]
  if (!nextStatus || nextStatus === job.status) {
    ElMessage.info('岗位状态未变化。')
    return
  }
  updatingJobStatusId.value = job.job_id
  try {
    const updated = await updateHrJobStatus(job.job_id, nextStatus)
    job.status = updated.status
    jobStatusDraft[job.job_id] = updated.status
    ElMessage.success('岗位状态已更新。')
    await loadDashboard()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '岗位状态更新失败，请稍后重试。')
  } finally {
    updatingJobStatusId.value = null
  }
}

const handleUpdateApplicationStatus = async (applicationId: number) => {
  const nextStatus = applicationStatusDraft[applicationId]
  const target = applicationsResponse.value.items.find((item) => item.application_id === applicationId)
  if (!target) {
    return
  }
  if (!nextStatus || nextStatus === target.status) {
    ElMessage.info('投递状态未变化。')
    return
  }
  updatingApplicationStatusId.value = applicationId
  try {
    const updated = await updateHrApplicationStatus(applicationId, {
      status: nextStatus,
      remark: applicationRemarkDraft[applicationId] || undefined,
    })
    target.status = updated.application.status
    target.last_update = updated.application.last_update
    applicationStatusDraft[applicationId] = updated.application.status
    applicationRemarkDraft[applicationId] = ''
    ElMessage.success('投递状态已更新。')
    await loadDashboard()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '投递状态更新失败，请稍后重试。')
  } finally {
    updatingApplicationStatusId.value = null
  }
}

const handleJobPageChange = (page: number) => {
  jobPagination.page = page
  void loadJobs()
}

const handleApplicationPageChange = (page: number) => {
  applicationPagination.page = page
  void loadApplications()
}

onMounted(() => {
  void reloadAll()

  const draftStr = sessionStorage.getItem('hr_job_draft')
  if (draftStr) {
    try {
      const draft = JSON.parse(draftStr)
      if (draft.title) createForm.title = draft.title
      if (draft.category) createForm.category = draft.category
      if (draft.city) createForm.city = draft.city
      if (draft.salary_min) createForm.salary_min = Number(draft.salary_min)
      if (draft.salary_max) createForm.salary_max = Number(draft.salary_max)
      if (draft.experience_required) createForm.experience_required = draft.experience_required
      if (draft.education_required) createForm.education_required = draft.education_required
      if (draft.description) createForm.description = draft.description
      if (draft.requirements) createForm.requirements = draft.requirements
      
      ElMessage.success('已自动填入智能体起草的岗位信息')
    } catch (e) {
      console.error('Failed to parse hr_job_draft', e)
    } finally {
      sessionStorage.removeItem('hr_job_draft')
    }
  }
})
</script>

<template>
  <section class="recruit-manage-page">
    <el-card v-loading="loadingDashboard">
      <template #header>
        <div class="section-head">
          <span>招聘驾驶舱</span>
          <el-button @click="reloadAll">刷新</el-button>
        </div>
      </template>
      <div class="dashboard-hero">
        <div class="dashboard-copy">
          <span class="dashboard-kicker">Recruit Ops</span>
          <h3>从岗位到候选人，一屏掌握招聘节奏</h3>
          <p>聚合岗位发布、状态流转、投递处理和待办提醒。</p>
        </div>
        <div class="dashboard-panel">
          <div class="dashboard-top">
            <el-statistic title="未读通知" :value="unreadNotifications" />
            <el-statistic title="待办事项" :value="pendingTodos" />
          </div>
          <div class="flow-lines" aria-hidden="true">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
      </div>
      <el-row :gutter="12">
        <el-col v-for="metric in metricItems" :key="metric.key" :md="6" :sm="12" :xs="24">
          <el-card shadow="never" class="metric-card">
            <div class="metric-label">{{ metric.label }}</div>
            <div class="metric-value">{{ metric.value }}</div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>

    <el-card>
      <template #header>
        <span>发布岗位</span>
      </template>
      <el-form label-position="top">
        <el-row :gutter="12">
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="岗位名称">
              <el-input v-model="createForm.title" placeholder="如：后端开发工程师" />
            </el-form-item>
          </el-col>
          <el-col :md="6" :sm="12" :xs="24">
            <el-form-item label="岗位类别">
              <el-input v-model="createForm.category" placeholder="如：后端开发" />
            </el-form-item>
          </el-col>
          <el-col :md="5" :sm="12" :xs="24">
            <el-form-item label="城市">
              <el-input v-model="createForm.city" placeholder="如：上海" />
            </el-form-item>
          </el-col>
          <el-col :md="5" :sm="12" :xs="24">
            <el-form-item label="状态">
              <el-select v-model="createForm.status">
                <el-option
                  v-for="option in jobStatusOptions"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="12">
          <el-col :md="4" :sm="12" :xs="24">
            <el-form-item label="薪资类型">
              <el-select v-model="createForm.salary_type">
                <el-option label="月薪" value="month" />
                <el-option label="年薪" value="year" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :md="4" :sm="12" :xs="24">
            <el-form-item label="薪资下限">
              <el-input-number v-model="createForm.salary_min" :min="0" :step="1000" />
            </el-form-item>
          </el-col>
          <el-col :md="4" :sm="12" :xs="24">
            <el-form-item label="薪资上限">
              <el-input-number v-model="createForm.salary_max" :min="0" :step="1000" />
            </el-form-item>
          </el-col>
          <el-col :md="6" :sm="12" :xs="24">
            <el-form-item label="经验要求">
              <el-input v-model="createForm.experience_required" placeholder="如：3年及以上" />
            </el-form-item>
          </el-col>
          <el-col :md="6" :sm="12" :xs="24">
            <el-form-item label="学历要求">
              <el-input v-model="createForm.education_required" placeholder="如：本科及以上" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="岗位要求">
          <el-input v-model="createForm.requirements" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="岗位描述">
          <el-input v-model="createForm.description" type="textarea" :rows="4" />
        </el-form-item>
      </el-form>
      <div class="actions-row">
        <el-button type="primary" :loading="creatingJob" @click="handleCreateJob">发布岗位</el-button>
      </div>
    </el-card>

    <el-card>
      <template #header>
        <div class="section-head">
          <span>我的岗位</span>
          <el-space>
            <el-select v-model="jobFilters.status" placeholder="全部状态" clearable style="width: 140px">
              <el-option
                v-for="option in jobStatusOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              />
            </el-select>
            <el-button type="primary" @click="handleJobFilter">筛选</el-button>
          </el-space>
        </div>
      </template>
      <el-table v-loading="loadingJobs" :data="jobsResponse.items" border>
        <el-table-column prop="title" label="岗位" min-width="210" />
        <el-table-column prop="city" label="城市" width="110" />
        <el-table-column prop="category" label="类别" width="120" />
        <el-table-column label="薪资" width="140">
          <template #default="{ row }">
            {{ formatSalary(row) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="当前状态" width="120" />
        <el-table-column label="状态更新" width="250">
          <template #default="{ row }">
            <el-space>
              <el-select v-model="jobStatusDraft[row.job_id]" size="small" style="width: 130px">
                <el-option
                  v-for="option in jobStatusOptions"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
              <el-button
                size="small"
                type="primary"
                :loading="updatingJobStatusId === row.job_id"
                @click="handleUpdateJobStatus(row)"
              >
                更新
              </el-button>
            </el-space>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="jobsResponse.total"
          :current-page="jobPagination.page"
          :page-size="jobPagination.page_size"
          @current-change="handleJobPageChange"
        />
      </div>
    </el-card>

    <el-card>
      <template #header>
        <div class="section-head">
          <span>岗位投递列表</span>
          <el-space>
            <el-select
              v-model="applicationFilters.job_id"
              placeholder="按岗位筛选"
              clearable
              style="width: 200px"
            >
              <el-option v-for="option in jobOptions" :key="option.value" :label="option.label" :value="option.value" />
            </el-select>
            <el-select
              v-model="applicationFilters.status"
              placeholder="按状态筛选"
              clearable
              style="width: 140px"
            >
              <el-option
                v-for="option in applicationStatusOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              />
            </el-select>
            <el-button type="primary" @click="handleApplicationFilter">筛选</el-button>
          </el-space>
        </div>
      </template>
      <el-table v-loading="loadingApplications" :data="applicationsResponse.items" border>
        <el-table-column prop="job_title" label="岗位" min-width="210" />
        <el-table-column prop="company_name" label="公司" min-width="150" />
        <el-table-column label="当前状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)" effect="light">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.last_update) }}
          </template>
        </el-table-column>
        <el-table-column label="状态流转" width="360">
          <template #default="{ row }">
            <el-space direction="vertical" alignment="start" style="width: 100%">
              <el-space>
                <el-select v-model="applicationStatusDraft[row.application_id]" size="small" style="width: 140px">
                  <el-option
                    v-for="option in applicationStatusOptions"
                    :key="option.value"
                    :label="option.label"
                    :value="option.value"
                  />
                </el-select>
                <el-button
                  size="small"
                  type="primary"
                  :loading="updatingApplicationStatusId === row.application_id"
                  @click="handleUpdateApplicationStatus(row.application_id)"
                >
                  更新状态
                </el-button>
              </el-space>
              <el-input
                v-model="applicationRemarkDraft[row.application_id]"
                size="small"
                placeholder="备注（可选）"
              />
            </el-space>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="applicationsResponse.total"
          :current-page="applicationPagination.page"
          :page-size="applicationPagination.page_size"
          @current-change="handleApplicationPageChange"
        />
      </div>
    </el-card>
  </section>
</template>

<style scoped>
.recruit-manage-page {
  display: grid;
  gap: 16px;
}

.dashboard-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(280px, 0.62fr);
  gap: 18px;
  margin-bottom: 14px;
}

.dashboard-copy {
  min-height: 170px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.dashboard-kicker {
  width: fit-content;
  margin-bottom: 10px;
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.68);
  color: var(--zh-color-primary-strong);
  font-size: 12px;
  font-weight: 700;
  padding: 5px 10px;
}

.dashboard-copy h3 {
  margin: 0;
  font-size: clamp(23px, 2.8vw, 32px);
  line-height: 1.25;
}

.dashboard-copy p {
  margin: 8px 0 0;
  max-width: 520px;
  color: var(--zh-color-text-secondary);
  line-height: 1.7;
}

.dashboard-panel {
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 20px;
  background:
    linear-gradient(90deg, rgba(37, 99, 255, 0.07) 1px, transparent 1px),
    linear-gradient(0deg, rgba(37, 99, 255, 0.07) 1px, transparent 1px),
    rgba(255, 255, 255, 0.58);
  background-size: 34px 34px;
  padding: 16px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.78);
}

.dashboard-top {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.dashboard-top :deep(.el-statistic) {
  border-radius: var(--zh-radius-md);
  border: 1px solid rgba(37, 99, 255, 0.16);
  background: rgba(255, 255, 255, 0.8);
  padding: 14px;
  box-shadow: 0 12px 28px rgba(28, 42, 75, 0.07);
}

.flow-lines {
  margin-top: 18px;
  display: grid;
  gap: 10px;
}

.flow-lines span {
  display: block;
  height: 10px;
  border-radius: 999px;
  background: linear-gradient(90deg, rgba(37, 99, 255, 0.78), rgba(0, 194, 168, 0.56), rgba(255, 255, 255, 0.68));
  transform-origin: left center;
  animation: flow-grow 900ms var(--zh-easing-enter) both;
}

.flow-lines span:nth-child(2) {
  width: 78%;
  animation-delay: 80ms;
}

.flow-lines span:nth-child(3) {
  width: 58%;
  animation-delay: 160ms;
}

.metric-card {
  border-color: rgba(37, 99, 255, 0.16);
  background:
    var(--zh-gradient-card-accent),
    linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
  transition:
    transform var(--zh-motion-base) var(--zh-easing-standard),
    box-shadow var(--zh-motion-base) var(--zh-easing-standard);
}

.metric-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--zh-shadow-medium);
}

.metric-label {
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.metric-value {
  margin-top: 6px;
  font-size: 24px;
  font-weight: 700;
  color: var(--zh-color-primary-strong);
}

.actions-row {
  display: flex;
  justify-content: flex-end;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.recruit-manage-page :deep(.el-card:first-child) {
  border: 1px solid rgba(37, 99, 255, 0.22);
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 194, 168, 0.08)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.96) 0%, rgba(247, 251, 255, 0.92) 100%);
  box-shadow: var(--zh-shadow-strong);
}

.pagination-wrap {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}

@keyframes flow-grow {
  from {
    opacity: 0;
    transform: scaleX(0.72);
  }
  to {
    opacity: 1;
    transform: scaleX(1);
  }
}

@media (max-width: 768px) {
  .dashboard-hero {
    grid-template-columns: 1fr;
  }

  .dashboard-top {
    grid-template-columns: 1fr;
  }
}
</style>
