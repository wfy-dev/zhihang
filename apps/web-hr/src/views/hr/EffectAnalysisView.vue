<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  getHrDashboard,
  listHrApplications,
  listHrJobs,
  type ApplicationItem,
  type HrDashboardResponse,
  type JobItem,
} from '../../services/recruitment'

const loading = ref(false)
const dashboard = ref<HrDashboardResponse | null>(null)
const jobs = ref<JobItem[]>([])
const applications = ref<ApplicationItem[]>([])

const statusLabelMap: Record<string, string> = {
  applied: '已投递',
  reviewing: '筛选中',
  interview: '面试中',
  offer: 'Offer',
  hired: '已录用',
  rejected: '不通过',
  withdrawn: '已撤回',
}

const funnelOrder = ['applied', 'reviewing', 'interview', 'offer', 'hired']

const createEmptyDashboard = (): HrDashboardResponse => ({
  metrics: [],
  recent_jobs: [],
  recent_applications: [],
  announcements: [],
  unread_notifications: 0,
  pending_todos: 0,
})

const toArray = <T>(value: T[] | null | undefined): T[] => (Array.isArray(value) ? value : [])

const parseTimestamp = (value: string | null | undefined): number => {
  if (!value) {
    return 0
  }
  const timestamp = Date.parse(value)
  return Number.isNaN(timestamp) ? 0 : timestamp
}

const funnelData = computed(() => {
  const counters = new Map<string, number>()
  applications.value.forEach((item) => {
    counters.set(item.status, (counters.get(item.status) || 0) + 1)
  })
  const firstCount = counters.get(funnelOrder[0]) || applications.value.length || 1
  return funnelOrder.map((status, index) => {
    const count = counters.get(status) || 0
    const prevCount = index === 0 ? count || 1 : counters.get(funnelOrder[index - 1]) || 1
    return {
      status,
      label: statusLabelMap[status] || status,
      count,
      fromStartRate: Number(((count / firstCount) * 100).toFixed(1)),
      stepRate: Number(((count / prevCount) * 100).toFixed(1)),
    }
  })
})

const hiredConversionRate = computed(() => {
  const applied = funnelData.value.find((item) => item.status === 'applied')?.count || 0
  const hired = funnelData.value.find((item) => item.status === 'hired')?.count || 0
  if (!applied) {
    return '0.0'
  }
  return ((hired / applied) * 100).toFixed(1)
})

const averageHandleHours = computed(() => {
  let totalHours = 0
  let validCount = 0
  applications.value.forEach((item) => {
    const appliedAt = parseTimestamp(item.applied_time)
    const updatedAt = parseTimestamp(item.last_update)
    if (appliedAt > 0 && updatedAt > 0 && updatedAt >= appliedAt) {
      totalHours += (updatedAt - appliedAt) / 1000 / 3600
      validCount += 1
    }
  })
  if (validCount === 0) {
    return '--'
  }
  return (totalHours / validCount).toFixed(1)
})

const jobPerformance = computed(() => {
  const appCounter = new Map<number, number>()
  const passedCounter = new Map<number, number>()
  applications.value.forEach((item) => {
    appCounter.set(item.job_id, (appCounter.get(item.job_id) || 0) + 1)
    if (item.status === 'offer' || item.status === 'hired') {
      passedCounter.set(item.job_id, (passedCounter.get(item.job_id) || 0) + 1)
    }
  })
  return jobs.value
    .map((job) => {
      const total = appCounter.get(job.job_id) || 0
      const passed = passedCounter.get(job.job_id) || 0
      return {
        job_id: job.job_id,
        title: job.title,
        city: job.city || '--',
        totalApplications: total,
        passedApplications: passed,
        passRate: total ? Number(((passed / total) * 100).toFixed(1)) : 0,
      }
    })
    .sort((a, b) => b.totalApplications - a.totalApplications)
    .slice(0, 10)
})

const recentApplications = computed(() =>
  [...applications.value]
    .sort((a, b) => parseTimestamp(b.applied_time) - parseTimestamp(a.applied_time))
    .slice(0, 10),
)

const metricCards = computed(() => dashboard.value?.metrics ?? [])

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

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

const loadData = async () => {
  loading.value = true
  try {
    const [dashboardResult, jobsResult, applicationsResult] = await Promise.allSettled([
      getHrDashboard(),
      listHrJobs({ mine: true, page: 1, page_size: 200 }),
      listHrApplications({ page: 1, page_size: 200 }),
    ])
    const failedParts: string[] = []

    if (dashboardResult.status === 'fulfilled') {
      dashboard.value = dashboardResult.value ?? createEmptyDashboard()
    } else {
      dashboard.value = createEmptyDashboard()
      failedParts.push('看板')
    }

    if (jobsResult.status === 'fulfilled') {
      jobs.value = toArray(jobsResult.value?.items)
    } else {
      jobs.value = []
      failedParts.push('岗位列表')
    }

    if (applicationsResult.status === 'fulfilled') {
      applications.value = toArray(applicationsResult.value?.items)
    } else {
      applications.value = []
      failedParts.push('投递列表')
    }

    if (failedParts.length > 0) {
      ElMessage.warning(`部分数据加载失败（${failedParts.join('、')}），已展示可用结果。`)
    }
  } catch (error) {
    dashboard.value = createEmptyDashboard()
    jobs.value = []
    applications.value = []
    ElMessage.error(error instanceof Error ? error.message : '加载招聘效果数据失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  void loadData()
})
</script>

<template>
  <section class="effect-page" v-loading="loading">
    <el-card>
      <template #header>
        <div class="section-head">
          <span>招聘效果总览</span>
          <el-button @click="loadData">刷新数据</el-button>
        </div>
      </template>
      <div class="summary-row">
        <el-statistic title="录用转化率" :value="`${hiredConversionRate}%`" />
        <el-statistic title="平均处理时长(小时)" :value="averageHandleHours" />
      </div>
      <el-row :gutter="12">
        <el-col v-for="metric in metricCards" :key="metric.key" :md="6" :sm="12" :xs="24">
          <el-card shadow="never" class="metric-card">
            <div class="metric-label">{{ metric.label }}</div>
            <div class="metric-value">{{ metric.value }}</div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>

    <el-card>
      <template #header>
        <span>招聘漏斗</span>
      </template>
      <el-empty v-if="funnelData.length === 0" description="暂无投递数据" :image-size="80" />
      <div v-else class="funnel-list">
        <div v-for="item in funnelData" :key="item.status" class="funnel-item">
          <div class="funnel-head">
            <span>{{ item.label }}</span>
            <span>{{ item.count }} 人</span>
          </div>
          <el-progress :percentage="item.fromStartRate" :stroke-width="14" />
          <p class="funnel-meta">阶段转化率：{{ item.stepRate }}%</p>
        </div>
      </div>
    </el-card>

    <el-row :gutter="12">
      <el-col :md="14" :xs="24">
        <el-card>
          <template #header>
            <span>岗位效果排名</span>
          </template>
          <el-empty v-if="jobPerformance.length === 0" description="暂无岗位数据" :image-size="80" />
          <el-table v-else :data="jobPerformance" border>
            <el-table-column prop="title" label="岗位" min-width="200" />
            <el-table-column prop="city" label="城市" width="100" />
            <el-table-column prop="totalApplications" label="投递量" width="90" />
            <el-table-column prop="passedApplications" label="Offer/录用" width="100" />
            <el-table-column label="通过率" width="120">
              <template #default="{ row }">
                <el-progress :percentage="row.passRate" :stroke-width="12" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :md="10" :xs="24">
        <el-card>
          <template #header>
            <span>最近投递动态</span>
          </template>
          <el-empty v-if="recentApplications.length === 0" description="暂无投递数据" :image-size="80" />
          <el-timeline v-else>
            <el-timeline-item
              v-for="item in recentApplications"
              :key="item.application_id"
              :timestamp="formatTime(item.applied_time)"
            >
              <div class="timeline-title">{{ item.job_title }}</div>
              <div class="timeline-meta">
                <el-tag :type="getStatusTagType(item.status)" size="small" effect="light">
                  {{ statusLabelMap[item.status] || item.status }}
                </el-tag>
                <span>更新时间：{{ formatTime(item.last_update) }}</span>
              </div>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </section>
</template>

<style scoped>
.effect-page {
  display: grid;
  gap: 14px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-row {
  margin-bottom: 12px;
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.metric-card {
  border-color: var(--zh-color-border-soft);
}

.metric-label {
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.metric-value {
  margin-top: 6px;
  font-size: 24px;
  font-weight: 700;
  color: var(--zh-color-brand-primary);
}

.funnel-list {
  display: grid;
  gap: 10px;
}

.funnel-item {
  padding: 10px;
  border: 1px solid var(--zh-color-border-soft);
  border-radius: 8px;
}

.funnel-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-weight: 600;
}

.funnel-meta {
  margin: 6px 0 0;
  font-size: 12px;
  color: var(--zh-color-text-secondary);
}

.timeline-title {
  font-weight: 600;
}

.timeline-meta {
  margin-top: 4px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--zh-color-text-secondary);
  font-size: 12px;
}

@media (max-width: 768px) {
  .summary-row {
    grid-template-columns: 1fr;
  }
}
</style>
