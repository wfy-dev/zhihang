<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  analyzeJobMatch,
  applyJob,
  favoriteJob,
  getApplicationDetail,
  getSimilarJobs,
  listMyApplications,
  listPublishedJobs,
  unfavoriteJob,
  type ApplicationDetailResponse,
  type ApplicationItem,
  type ApplicationListResponse,
  type JobItem,
  type JobListResponse,
  type JobMatchResponse,
  type JobSimilarItem,
  type JobSimilarResponse,
} from '../../services/recruitment'

const route = useRoute()
const router = useRouter()

const loadingJobs = ref(false)
const loadingApplications = ref(false)
const togglingFavoriteJobId = ref<number | null>(null)
const applyingJobId = ref<number | null>(null)
const detailVisible = ref(false)
const selectedJob = ref<JobItem | null>(null)
const matchAnalysisLoading = ref(false)
const matchAnalysisData = ref<JobMatchResponse | null>(null)
const similarJobsLoading = ref(false)
const similarJobsData = ref<JobSimilarResponse | null>(null)
const applicationDetailVisible = ref(false)
const applicationDetailLoading = ref(false)
const selectedApplicationDetail = ref<ApplicationDetailResponse | null>(null)

const queryForm = reactive({
  keyword: '',
  city: '',
  category: '',
})
const pagination = reactive({
  page: 1,
  page_size: 10,
})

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

const activeStatusSet = new Set(['applied', 'reviewing', 'interview', 'offer'])
const activeApplicationJobIds = computed(
  () =>
    new Set(
      applicationsResponse.value.items
        .filter((item) => activeStatusSet.has(item.status))
        .map((item) => item.job_id),
    ),
)

const statusLabelMap: Record<string, string> = {
  applied: '已投递',
  reviewing: '筛选中',
  interview: '面试中',
  offer: 'Offer',
  hired: '已录用',
  rejected: '不通过',
  withdrawn: '已撤回',
}

const operatorLabelMap: Record<string, string> = {
  hr: 'HR',
  admin: '管理员',
  job_seeker: '求职者',
}

const getStatusLabel = (status: string): string => statusLabelMap[status] || status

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

const getOperatorLabel = (operatorType: string | null): string => {
  if (!operatorType) {
    return '系统'
  }
  return operatorLabelMap[operatorType] || operatorType
}

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

const formatSalary = (job: JobItem): string => {
  if (job.salary_min === null || job.salary_max === null) {
    return '面议'
  }
  return `${job.salary_min} - ${job.salary_max}`
}

const loadJobs = async (resetPage = false) => {
  if (resetPage) {
    pagination.page = 1
  }
  loadingJobs.value = true
  try {
    jobsResponse.value = await listPublishedJobs({
      page: pagination.page,
      page_size: pagination.page_size,
      keyword: queryForm.keyword || undefined,
      city: queryForm.city || undefined,
      category: queryForm.category || undefined,
    })
    
    if (route.query.auto_open === 'true' && jobsResponse.value.items.length > 0) {
      // delay opening slightly to ensure DOM is ready
      setTimeout(() => {
        handleOpenDetail(jobsResponse.value.items[0])
        router.replace({ query: {} })
      }, 50)
    }
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载岗位列表失败，请稍后重试。')
  } finally {
    loadingJobs.value = false
  }
}

const loadMyApplications = async () => {
  loadingApplications.value = true
  try {
    applicationsResponse.value = await listMyApplications({
      page: 1,
      page_size: 20,
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载投递记录失败，请稍后重试。')
  } finally {
    loadingApplications.value = false
  }
}

const handleSearch = () => {
  void loadJobs(true)
}

const handleReset = () => {
  queryForm.keyword = ''
  queryForm.city = ''
  queryForm.category = ''
  void loadJobs(true)
}

const handlePageChange = (page: number) => {
  pagination.page = page
  void loadJobs()
}

const handleOpenDetail = async (job: JobItem) => {
  selectedJob.value = job
  detailVisible.value = true
  
  // 加载匹配分析数据
  matchAnalysisLoading.value = true
  matchAnalysisData.value = null
  try {
    matchAnalysisData.value = await analyzeJobMatch(job.job_id)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载匹配分析失败')
  } finally {
    matchAnalysisLoading.value = false
  }
  
  // 加载相似岗位数据
  similarJobsLoading.value = true
  similarJobsData.value = null
  try {
    similarJobsData.value = await getSimilarJobs(job.job_id, 5)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载相似岗位失败')
  } finally {
    similarJobsLoading.value = false
  }
}

const handleOpenSimilarJob = async (job: JobSimilarItem) => {
  // 关闭当前详情抽屉
  detailVisible.value = false
  
  // 重新加载该岗位的完整信息
  try {
    // 由于相似岗位接口返回的信息不完整，我们需要从列表中找到完整的岗位信息
    // 这里我们直接使用相似岗位的基本信息创建一个新的JobItem
    const jobItem: JobItem = {
      job_id: job.job_id,
      company_id: 0,
      title: job.title,
      company_name: job.company_name || '未填写公司',
      city: job.city,
      salary_min: job.salary_min,
      salary_max: job.salary_max,
      salary_type: 'month',
      category: '',
      description: '',
      requirements: '',
      experience_required: null,
      education_required: null,
      status: 'published',
      publish_time: null,
      close_time: null,
      created_by: null,
      is_favorited: false,
      created_at: '',
      updated_at: '',
    }
    
    await handleOpenDetail(jobItem)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载岗位详情失败')
  }
}

const handleOpenApplicationDetail = async (application: ApplicationItem) => {
  applicationDetailVisible.value = true
  applicationDetailLoading.value = true
  selectedApplicationDetail.value = null
  try {
    selectedApplicationDetail.value = await getApplicationDetail(application.application_id)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载投递详情失败，请稍后重试。')
  } finally {
    applicationDetailLoading.value = false
  }
}

const handleToggleFavorite = async (job: JobItem) => {
  togglingFavoriteJobId.value = job.job_id
  try {
    if (job.is_favorited) {
      await unfavoriteJob(job.job_id)
      job.is_favorited = false
      ElMessage.success('已取消收藏。')
    } else {
      await favoriteJob(job.job_id)
      job.is_favorited = true
      ElMessage.success('收藏成功。')
    }
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '收藏操作失败，请稍后重试。')
  } finally {
    togglingFavoriteJobId.value = null
  }
}

const handleApply = async (job: JobItem) => {
  applyingJobId.value = job.job_id
  try {
    await applyJob(job.job_id)
    ElMessage.success('投递成功。')
    await loadMyApplications()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '投递失败，请稍后重试。')
  } finally {
    applyingJobId.value = null
  }
}

onMounted(() => {
  if (route.query.job_title) {
    queryForm.keyword = route.query.job_title as string
  }
  void loadJobs(true)
  void loadMyApplications()
})

watch(() => route.query.job_title, (newTitle) => {
  if (newTitle) {
    queryForm.keyword = newTitle as string
    void loadJobs(true)
  }
})
</script>

<template>
  <section class="jobs-page">
    <el-card class="search-card">
      <el-form inline>
        <el-form-item label="关键词">
          <el-input v-model="queryForm.keyword" placeholder="岗位名/公司名" clearable />
        </el-form-item>
        <el-form-item label="城市">
          <el-input v-model="queryForm.city" placeholder="如：上海" clearable />
        </el-form-item>
        <el-form-item label="类别">
          <el-input v-model="queryForm.category" placeholder="如：后端开发" clearable />
        </el-form-item>
        <el-form-item>
          <el-space>
            <el-button type="primary" @click="handleSearch">筛选</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-space>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <template #header>
        <span>岗位列表</span>
      </template>
      <el-table v-loading="loadingJobs" :data="jobsResponse.items" border>
        <el-table-column prop="title" label="岗位" min-width="220" />
        <el-table-column prop="company_name" label="公司" min-width="150" />
        <el-table-column prop="city" label="城市" width="110" />
        <el-table-column prop="category" label="类别" width="120" />
        <el-table-column label="薪资" width="150">
          <template #default="{ row }">
            {{ formatSalary(row) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-space wrap>
              <el-button size="small" @click="handleOpenDetail(row)">详情</el-button>
              <el-button
                size="small"
                :loading="togglingFavoriteJobId === row.job_id"
                @click="handleToggleFavorite(row)"
              >
                {{ row.is_favorited ? '取消收藏' : '收藏' }}
              </el-button>
              <el-button
                size="small"
                type="primary"
                :disabled="activeApplicationJobIds.has(row.job_id)"
                :loading="applyingJobId === row.job_id"
                @click="handleApply(row)"
              >
                {{ activeApplicationJobIds.has(row.job_id) ? '已投递' : '立即投递' }}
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
          :current-page="pagination.page"
          :page-size="pagination.page_size"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <el-card>
      <template #header>
        <span>我的投递记录</span>
      </template>
      <el-table v-loading="loadingApplications" :data="applicationsResponse.items" border>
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
        <el-table-column label="更新时间" width="190">
          <template #default="{ row }">
            {{ formatTime(row.last_update) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleOpenApplicationDetail(row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-drawer v-model="detailVisible" title="岗位详情" size="50%">
      <template v-if="selectedJob">
        <div class="detail-block">
          <h3>{{ selectedJob.title }}</h3>
          <p class="detail-sub">
            {{ selectedJob.company_name || '未填写公司' }} · {{ selectedJob.city || '城市待定' }} ·
            {{ formatSalary(selectedJob) }}
          </p>
        </div>

        <!-- 匹配分析区域 -->
        <el-divider>匹配分析</el-divider>
        <div v-loading="matchAnalysisLoading" class="match-analysis-section">
          <template v-if="matchAnalysisData">
            <div class="match-score-card">
              <div class="score-circle">
                <span class="score-number">{{ matchAnalysisData.match_score }}</span>
                <span class="score-label">综合匹配度</span>
              </div>
              <div class="match-details">
                <el-tag :type="matchAnalysisData.city_match ? 'success' : 'warning'" size="small">
                  {{ matchAnalysisData.city_match ? '城市匹配' : '城市不匹配' }}
                </el-tag>
                <el-tag :type="matchAnalysisData.salary_match ? 'success' : 'info'" size="small">
                  {{ matchAnalysisData.salary_match ? '薪资匹配' : '需面议' }}
                </el-tag>
              </div>
            </div>

            <div class="skills-match">
              <h4>匹配的技能 ({{ matchAnalysisData.match_skills.length }})</h4>
              <el-space wrap v-if="matchAnalysisData.match_skills.length > 0">
                <el-tag v-for="skill in matchAnalysisData.match_skills" :key="skill" type="success" effect="plain">
                  {{ skill }}
                </el-tag>
              </el-space>
              <p v-else class="no-skills">暂无匹配技能</p>
            </div>

            <div class="skills-missing" v-if="matchAnalysisData.match_missing.length > 0">
              <h4>缺失的技能 ({{ matchAnalysisData.match_missing.length }})</h4>
              <el-space wrap>
                <el-tag v-for="skill in matchAnalysisData.match_missing" :key="skill" type="danger" effect="plain">
                  {{ skill }}
                </el-tag>
              </el-space>
            </div>

            <div class="match-summary">
              <h4>匹配总结</h4>
              <p>{{ matchAnalysisData.match_summary }}</p>
            </div>
          </template>
          <el-empty v-else description="暂无匹配分析数据" :image-size="80" />
        </div>

        <!-- 相似岗位区域 -->
        <el-divider>相似岗位推荐</el-divider>
        <div v-loading="similarJobsLoading" class="similar-jobs-section">
          <template v-if="similarJobsData && similarJobsData.similar_jobs.length > 0">
            <el-card
              v-for="job in similarJobsData.similar_jobs"
              :key="job.job_id"
              class="similar-job-card"
              shadow="hover"
              @click="handleOpenSimilarJob(job)"
              style="cursor: pointer;"
            >
              <div class="similar-job-header">
                <h5 class="similar-job-title">{{ job.title }}</h5>
                <el-tag type="primary" size="small" effect="plain">
                  相似度: {{ job.similarity_score.toFixed(0) }}%
                </el-tag>
              </div>
              <p class="similar-job-company">
                {{ job.company_name || '未填写公司' }} · {{ job.city || '城市待定' }}
              </p>
              <p class="similar-job-salary">
                {{ job.salary_min && job.salary_max ? `${job.salary_min} - ${job.salary_max}` : '面议' }}
              </p>
              <div class="similar-job-skills" v-if="job.common_skills && job.common_skills.length > 0">
                <el-space wrap>
                  <el-tag v-for="skill in job.common_skills" :key="skill" size="small" effect="plain">
                    {{ skill }}
                  </el-tag>
                </el-space>
              </div>
            </el-card>
          </template>
          <el-empty v-else description="暂无相似岗位推荐" :image-size="80" />
        </div>

        <el-divider>岗位要求</el-divider>
        <p class="detail-text">{{ selectedJob.requirements || '暂无要求说明' }}</p>
        <el-divider>岗位描述</el-divider>
        <p class="detail-text">{{ selectedJob.description || '暂无描述' }}</p>
        <div class="detail-actions">
          <el-button
            :loading="togglingFavoriteJobId === selectedJob.job_id"
            @click="handleToggleFavorite(selectedJob)"
          >
            {{ selectedJob.is_favorited ? '取消收藏' : '收藏岗位' }}
          </el-button>
          <el-button
            type="primary"
            :disabled="activeApplicationJobIds.has(selectedJob.job_id)"
            :loading="applyingJobId === selectedJob.job_id"
            @click="handleApply(selectedJob)"
          >
            {{ activeApplicationJobIds.has(selectedJob.job_id) ? '已投递' : '立即投递' }}
          </el-button>
        </div>
      </template>
    </el-drawer>

    <el-drawer v-model="applicationDetailVisible" title="投递详情与状态日志" size="46%">
      <div v-loading="applicationDetailLoading">
        <template v-if="selectedApplicationDetail">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="岗位">{{ selectedApplicationDetail.application.job_title }}</el-descriptions-item>
            <el-descriptions-item label="公司">{{ selectedApplicationDetail.application.company_name || '--' }}</el-descriptions-item>
            <el-descriptions-item label="当前状态">
              <el-tag :type="getStatusTagType(selectedApplicationDetail.application.status)" effect="light">
                {{ getStatusLabel(selectedApplicationDetail.application.status) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="投递时间">
              {{ formatTime(selectedApplicationDetail.application.applied_time) }}
            </el-descriptions-item>
            <el-descriptions-item label="最近更新">
              {{ formatTime(selectedApplicationDetail.application.last_update) }}
            </el-descriptions-item>
            <el-descriptions-item label="求职附言">
              {{ selectedApplicationDetail.application.cover_letter || '无' }}
            </el-descriptions-item>
          </el-descriptions>

          <el-divider>状态流转日志</el-divider>
          <el-empty
            v-if="selectedApplicationDetail.logs.length === 0"
            description="暂无状态日志"
            :image-size="80"
          />
          <el-timeline v-else>
            <el-timeline-item
              v-for="log in selectedApplicationDetail.logs"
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
.jobs-page {
  display: grid;
  gap: 16px;
}

.search-card {
  border-color: rgba(37, 99, 255, 0.16);
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 194, 168, 0.07)),
    rgba(255, 255, 255, 0.86);
}

.search-card :deep(.el-form-item) {
  margin-bottom: 10px;
}

.search-card :deep(.el-form--inline) {
  display: flex;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 4px 10px;
}

.pagination-wrap {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}

.detail-block h3 {
  margin: 0;
  font-size: 22px;
  line-height: 1.25;
}

.detail-sub {
  margin-top: 6px;
  color: var(--zh-color-text-secondary);
}

.detail-text {
  margin: 0;
  line-height: 1.7;
  color: var(--zh-color-text-primary);
  white-space: pre-wrap;
}

.detail-actions {
  margin-top: 16px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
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

.match-analysis-section {
  min-height: 100px;
}

.match-score-card {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 16px;
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 194, 168, 0.08)),
    rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(37, 99, 255, 0.14);
  border-radius: 16px;
  margin-bottom: 16px;
  box-shadow: 0 14px 32px rgba(28, 42, 75, 0.08);
}

.score-circle {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100px;
  height: 100px;
  border-radius: 999px;
  border: 6px solid rgba(37, 99, 255, 0.16);
  background:
    linear-gradient(#fff, #fff) padding-box,
    var(--zh-gradient-brand-main) border-box;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.84), 0 14px 28px rgba(37, 99, 255, 0.14);
}

.score-number {
  font-size: 32px;
  font-weight: bold;
  color: var(--zh-color-primary-strong);
}

.score-label {
  font-size: 12px;
  color: var(--el-color-text-secondary);
  margin-top: 4px;
}

.match-details {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.skills-match,
.skills-missing,
.match-summary {
  margin-bottom: 16px;
}

.skills-match h4,
.skills-missing h4,
.match-summary h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: var(--el-text-color-primary);
}

.no-skills {
  color: var(--el-text-color-secondary);
  font-size: 13px;
  margin: 8px 0;
}

.match-summary p {
  margin: 0;
  line-height: 1.6;
  color: var(--el-text-color-regular);
  font-size: 13px;
}

.similar-jobs-section {
  min-height: 100px;
}

.similar-job-card {
  margin-bottom: 12px;
  border-color: rgba(37, 99, 255, 0.14);
  transition:
    transform var(--zh-motion-base) var(--zh-easing-standard),
    box-shadow var(--zh-motion-base) var(--zh-easing-standard);
}

.similar-job-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--zh-shadow-medium);
}

.similar-job-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.similar-job-title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.similar-job-company,
.similar-job-salary {
  margin: 4px 0;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.similar-job-salary {
  color: var(--zh-color-danger);
  font-weight: 700;
}

.similar-job-skills {
  margin-top: 8px;
}
</style>
