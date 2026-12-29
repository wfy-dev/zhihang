<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  applyJob,
  favoriteJob,
  getJobseekerDashboard,
  unfavoriteJob,
  type JobItem,
  type JobseekerDashboardResponse,
} from '../../services/recruitment'

const router = useRouter()
const loading = ref(false)
const togglingFavoriteJobId = ref<number | null>(null)
const applyingJobId = ref<number | null>(null)
const dashboard = ref<JobseekerDashboardResponse | null>(null)

const metrics = computed(() => dashboard.value?.metrics ?? [])
const recommendedJobs = computed(() => dashboard.value?.recommended_jobs ?? [])
const recentApplications = computed(() => dashboard.value?.recent_applications ?? [])
const announcements = computed(() => dashboard.value?.announcements ?? [])
const unreadNotifications = computed(() => dashboard.value?.unread_notifications ?? 0)
const pendingTodos = computed(() => dashboard.value?.pending_todos ?? 0)

const statusLabelMap: Record<string, string> = {
  applied: '已投递',
  reviewing: '筛选中',
  interview: '面试中',
  offer: 'Offer',
  hired: '已录用',
  rejected: '不通过',
  withdrawn: '已撤回',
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

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

const loadDashboard = async () => {
  loading.value = true
  try {
    dashboard.value = await getJobseekerDashboard()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载首页数据失败，请稍后重试。')
  } finally {
    loading.value = false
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

const handleApplyJob = async (job: JobItem) => {
  applyingJobId.value = job.job_id
  try {
    await applyJob(job.job_id)
    ElMessage.success('投递成功。')
    await loadDashboard()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '投递失败，请稍后重试。')
  } finally {
    applyingJobId.value = null
  }
}

const handleJumpToJobs = () => router.push('/app/jobs')
const handleJumpToProfile = () => router.push('/app/profile')

onMounted(() => {
  void loadDashboard()
})
</script>

<template>
  <section class="home-page" v-loading="loading">
    <el-card class="hero-card">
      <div class="hero-grid">
        <div class="hero-copy">
          <span class="hero-kicker">Career Cockpit</span>
          <h3>求职驾驶舱</h3>
          <p>实时查看推荐岗位、投递进度和通知待办。</p>
          <div class="hero-actions">
            <el-button @click="handleJumpToProfile">完善简历画像</el-button>
            <el-button type="primary" @click="handleJumpToJobs">去投递岗位</el-button>
          </div>
        </div>
        <div class="hero-panel">
          <div class="hero-stats">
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
    </el-card>

    <el-row :gutter="12">
      <el-col v-for="metric in metrics" :key="metric.key" :md="6" :sm="12" :xs="24">
        <el-card class="metric-card" shadow="never">
          <div class="metric-label">{{ metric.label }}</div>
          <div class="metric-value">{{ metric.value }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card>
      <template #header>
        <div class="section-head">
          <span>推荐岗位</span>
          <el-button text type="primary" @click="handleJumpToJobs">查看更多</el-button>
        </div>
      </template>
      <el-empty v-if="recommendedJobs.length === 0" description="暂无推荐岗位" :image-size="80" />
      <el-table v-else :data="recommendedJobs" border>
        <el-table-column prop="title" label="岗位" min-width="220" />
        <el-table-column prop="company_name" label="公司" min-width="160" />
        <el-table-column prop="city" label="城市" width="100" />
        <el-table-column label="薪资" width="150">
          <template #default="{ row }">
            {{ row.salary_min ?? '-' }} - {{ row.salary_max ?? '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="210" fixed="right">
          <template #default="{ row }">
            <el-space>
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
                :loading="applyingJobId === row.job_id"
                @click="handleApplyJob(row)"
              >
                立即投递
              </el-button>
            </el-space>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card>
      <template #header>
        <span>最近投递进度</span>
      </template>
      <el-empty v-if="recentApplications.length === 0" description="暂无投递记录" :image-size="80" />
      <el-table v-else :data="recentApplications" border>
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
      </el-table>
    </el-card>

    <el-card>
      <template #header>
        <span>系统公告</span>
      </template>
      <el-empty v-if="announcements.length === 0" description="暂无公告" :image-size="80" />
      <div v-else class="announcement-list">
        <article v-for="item in announcements" :key="item.announcement_id" class="announcement-item">
          <h4>{{ item.title }}</h4>
          <p>{{ item.content }}</p>
          <time>{{ formatTime(item.publish_time) }}</time>
        </article>
      </div>
    </el-card>
  </section>
</template>

<style scoped>
.home-page {
  display: grid;
  gap: 16px;
}

.hero-card {
  border: 1px solid rgba(37, 99, 255, 0.22);
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 194, 168, 0.08)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.96) 0%, rgba(247, 251, 255, 0.92) 100%);
  box-shadow: var(--zh-shadow-strong);
  overflow: hidden;
}

.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(280px, 0.64fr);
  gap: 18px;
  align-items: stretch;
}

.hero-copy {
  min-height: 180px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.hero-kicker {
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

.hero-card h3 {
  margin: 0;
  font-size: clamp(24px, 3vw, 34px);
  line-height: 1.2;
}

.hero-card p {
  margin: 6px 0 0;
  max-width: 520px;
  color: var(--zh-color-text-secondary);
  font-size: 15px;
  line-height: 1.7;
}

.hero-actions {
  margin-top: 18px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.hero-panel {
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

.hero-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.hero-stats :deep(.el-statistic) {
  border-radius: var(--zh-radius-md);
  border: 1px solid rgba(37, 99, 255, 0.16);
  background: rgba(255, 255, 255, 0.8);
  padding: 14px 14px;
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

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.announcement-list {
  display: grid;
  gap: 12px;
}

.announcement-item {
  border: 1px solid rgba(37, 99, 255, 0.16);
  border-radius: 12px;
  padding: 14px;
  background: linear-gradient(180deg, #ffffff 0%, #f7fbff 100%);
  box-shadow: 0 10px 22px rgba(30, 41, 59, 0.06);
  transition:
    transform var(--zh-motion-base) var(--zh-easing-standard),
    border-color var(--zh-motion-base) var(--zh-easing-standard);
}

.announcement-item:hover {
  transform: translateY(-2px);
  border-color: rgba(37, 99, 255, 0.28);
}

.announcement-item h4 {
  margin: 0 0 6px;
  font-size: 16px;
}

.announcement-item p {
  margin: 0;
  color: var(--zh-color-text-secondary);
  line-height: 1.5;
}

.announcement-item time {
  display: inline-block;
  margin-top: 8px;
  color: var(--zh-color-text-secondary);
  font-size: 12px;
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
  .hero-grid {
    grid-template-columns: 1fr;
  }

  .hero-stats {
    grid-template-columns: 1fr;
  }
}
</style>
