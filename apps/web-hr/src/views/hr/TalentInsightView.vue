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

const metricCards = computed(() => dashboard.value?.metrics ?? [])

const statusDistribution = computed(() => {
  const counters = new Map<string, number>()
  applications.value.forEach((item) => {
    counters.set(item.status, (counters.get(item.status) || 0) + 1)
  })
  const total = applications.value.length || 1
  return Array.from(counters.entries())
    .map(([status, count]) => ({
      status,
      label: statusLabelMap[status] || status,
      count,
      percent: Number(((count / total) * 100).toFixed(1)),
    }))
    .sort((a, b) => b.count - a.count)
})

const categoryDistribution = computed(() => {
  const counters = new Map<string, number>()
  jobs.value.forEach((job) => {
    const key = job.category || '未分类'
    counters.set(key, (counters.get(key) || 0) + 1)
  })
  return Array.from(counters.entries())
    .map(([category, count]) => ({ category, count }))
    .sort((a, b) => b.count - a.count)
})

const cityDistribution = computed(() => {
  const counters = new Map<string, number>()
  jobs.value.forEach((job) => {
    const key = job.city || '未填写城市'
    counters.set(key, (counters.get(key) || 0) + 1)
  })
  return Array.from(counters.entries())
    .map(([city, count]) => ({ city, count }))
    .sort((a, b) => b.count - a.count)
})

const topJobsByApplications = computed(() => {
  const jobCountMap = new Map<number, { title: string; count: number }>()
  applications.value.forEach((item) => {
    const current = jobCountMap.get(item.job_id)
    if (current) {
      current.count += 1
    } else {
      jobCountMap.set(item.job_id, {
        title: item.job_title,
        count: 1,
      })
    }
  })
  return Array.from(jobCountMap.values())
    .sort((a, b) => b.count - a.count)
    .slice(0, 8)
})

const averageMatchScore = computed(() => {
  const scores = applications.value
    .map((item) => item.match_score)
    .filter((score): score is number => typeof score === 'number')
  if (scores.length === 0) {
    return '--'
  }
  return (scores.reduce((sum, score) => sum + score, 0) / scores.length).toFixed(1)
})

const highMatchRate = computed(() => {
  const scores = applications.value
    .map((item) => item.match_score)
    .filter((score): score is number => typeof score === 'number')
  if (scores.length === 0) {
    return 0
  }
  const highCount = scores.filter((score) => score >= 80).length
  return Number(((highCount / scores.length) * 100).toFixed(1))
})

const loadData = async () => {
  loading.value = true
  try {
    const [dashboardData, jobsData, applicationsData] = await Promise.all([
      getHrDashboard(),
      listHrJobs({ mine: true, page: 1, page_size: 200 }),
      listHrApplications({ page: 1, page_size: 200 }),
    ])
    dashboard.value = dashboardData
    jobs.value = jobsData.items
    applications.value = applicationsData.items
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载人才洞察数据失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  void loadData()
})
</script>

<template>
  <section class="insight-page" v-loading="loading">
    <el-card>
      <template #header>
        <div class="section-head">
          <span>人才洞察总览</span>
          <el-button @click="loadData">刷新数据</el-button>
        </div>
      </template>
      <div class="summary-row">
        <el-card shadow="never" class="metric-card">
          <div class="metric-label">平均匹配分</div>
          <div class="metric-value">{{ averageMatchScore }}</div>
        </el-card>
        <el-card shadow="never" class="metric-card">
          <div class="metric-label">高匹配占比(≥80)</div>
          <div class="metric-value">{{ highMatchRate }}%</div>
        </el-card>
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

    <el-row :gutter="12">
      <el-col :md="12" :xs="24">
        <el-card>
          <template #header>
            <span>投递状态分布</span>
          </template>
          <el-empty v-if="statusDistribution.length === 0" description="暂无投递数据" :image-size="80" />
          <el-table v-else :data="statusDistribution" border>
            <el-table-column prop="label" label="状态" min-width="120" />
            <el-table-column prop="count" label="数量" width="100" />
            <el-table-column label="占比" width="140">
              <template #default="{ row }">
                <el-progress :percentage="row.percent" :stroke-width="14" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :md="12" :xs="24">
        <el-card>
          <template #header>
            <span>热门岗位（按投递量）</span>
          </template>
          <el-empty v-if="topJobsByApplications.length === 0" description="暂无投递数据" :image-size="80" />
          <el-table v-else :data="topJobsByApplications" border>
            <el-table-column prop="title" label="岗位" min-width="220" />
            <el-table-column prop="count" label="投递量" width="110" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="12">
      <el-col :md="12" :xs="24">
        <el-card>
          <template #header>
            <span>岗位类别分布</span>
          </template>
          <el-empty v-if="categoryDistribution.length === 0" description="暂无岗位数据" :image-size="80" />
          <el-table v-else :data="categoryDistribution" border>
            <el-table-column prop="category" label="类别" min-width="180" />
            <el-table-column prop="count" label="岗位数" width="110" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :md="12" :xs="24">
        <el-card>
          <template #header>
            <span>岗位城市分布</span>
          </template>
          <el-empty v-if="cityDistribution.length === 0" description="暂无岗位数据" :image-size="80" />
          <el-table v-else :data="cityDistribution" border>
            <el-table-column prop="city" label="城市" min-width="180" />
            <el-table-column prop="count" label="岗位数" width="110" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </section>
</template>

<style scoped>
.insight-page {
  display: grid;
  gap: 16px;
}

.insight-page :deep(.el-card:first-child) {
  border-color: rgba(37, 99, 255, 0.2);
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(0, 194, 168, 0.08)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.96) 0%, rgba(247, 251, 255, 0.92) 100%);
  box-shadow: var(--zh-shadow-strong);
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.summary-row {
  margin-bottom: 12px;
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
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

.summary-row .metric-value {
  font-size: 30px;
  background: var(--zh-gradient-brand-main);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.insight-page :deep(.el-progress-bar__outer) {
  background-color: rgba(37, 99, 255, 0.09);
}

.insight-page :deep(.el-progress-bar__inner) {
  background: var(--zh-gradient-brand-main);
}

@media (max-width: 768px) {
  .summary-row {
    grid-template-columns: 1fr;
  }
}
</style>
