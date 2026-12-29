<template>
  <div class="ops-hub">
    <section class="ops-header">
      <div>
        <p>系统底层运维</p>
        <h1>服务健康、告警闭环与灾备巡检</h1>
      </div>
      <div class="ops-actions">
        <el-button :icon="Refresh" :loading="loading" @click="loadData">刷新</el-button>
        <el-button type="primary" :icon="Monitor" @click="router.push('/sys/ops/health')">健康监控</el-button>
      </div>
    </section>

    <section class="ops-metrics">
      <div v-for="item in metrics" :key="item.label" class="metric">
        <span>{{ item.label }}</span>
        <strong>{{ item.value }}</strong>
        <small>{{ item.hint }}</small>
      </div>
    </section>

    <section class="ops-grid">
      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>活跃告警</h2>
            <p>确认、解决后会同步刷新告警状态</p>
          </div>
          <el-button link type="primary" @click="router.push('/sys/ops/alert')">进入告警管理</el-button>
        </div>
        <el-table :data="alerts" v-loading="loading" size="large">
          <el-table-column prop="level" label="等级" width="86">
            <template #default="{ row }">
              <el-tag :type="getLevelType(row.level)" effect="dark">{{ row.level }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="serviceName" label="服务" width="140" />
          <el-table-column prop="message" label="内容" min-width="260" show-overflow-tooltip />
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <el-button v-if="row.status === 'active'" link type="warning" @click="handleAck(row)">确认</el-button>
              <el-button link type="success" @click="handleResolve(row)">解决</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="panel side-panel">
        <div class="panel-header">
          <div>
            <h2>服务状态</h2>
            <p>{{ healthyCount }} / {{ services.length }} 个健康</p>
          </div>
          <el-button link type="primary" @click="router.push('/sys/ops/health')">详情</el-button>
        </div>
        <div class="service-stack">
          <div v-for="service in services.slice(0, 8)" :key="service.serviceName" class="service-item">
            <i :class="service.status"></i>
            <div>
              <b>{{ service.serviceName }}</b>
              <span>{{ formatResponse(service.responseTime) }} · {{ formatTime(service.lastCheck) }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Monitor, Refresh } from '@element-plus/icons-vue'
import {
  acknowledgeAlert,
  getAlertList,
  getBackupStatistics,
  getServiceHealthOverview,
  resolveAlert
} from '@/api/opsAlert'

const router = useRouter()
const loading = ref(false)
const services = ref([])
const alerts = ref([])
const backupStats = ref({})

const healthyCount = computed(() => services.value.filter(item => item.status === 'healthy').length)
const activeAlertCount = computed(() => alerts.value.filter(item => item.status === 'active').length)
const avgResponse = computed(() => {
  if (!services.value.length) return 0
  const total = services.value.reduce((sum, item) => sum + Number(item.responseTime || 0), 0)
  return Math.round(total / services.value.length)
})

const metrics = computed(() => [
  { label: '服务总数', value: services.value.length, hint: `${healthyCount.value} 个健康` },
  { label: '活跃告警', value: activeAlertCount.value, hint: '待运维闭环' },
  { label: '平均响应', value: `${avgResponse.value}ms`, hint: '最新采样均值' },
  { label: '备份记录', value: backupStats.value.totalCount || backupStats.value.totalBackups || 0, hint: '灾备任务统计' }
])

const normalizeService = (item = {}) => ({
  ...item,
  status: (item.healthStatus || item.status || 'unknown').toLowerCase(),
  responseTime: item.avgResponseTime ?? item.responseTime,
  lastCheck: item.collectedAt ?? item.lastCheck
})

const loadData = async () => {
  loading.value = true
  try {
    const [health, alertPage, backups] = await Promise.all([
      getServiceHealthOverview(),
      getAlertList({ pageNum: 1, pageSize: 8, status: 'active' }),
      getBackupStatistics().catch(() => ({}))
    ])
    services.value = (Array.isArray(health) ? health : []).map(normalizeService)
    alerts.value = alertPage?.records || []
    backupStats.value = backups || {}
  } finally {
    loading.value = false
  }
}

const handleAck = async (row) => {
  await acknowledgeAlert(row.alertId)
  ElMessage.success('已确认告警')
  await loadData()
}

const handleResolve = async (row) => {
  const { value } = await ElMessageBox.prompt('请输入解决备注', '解决告警', {
    confirmButtonText: '确认解决',
    cancelButtonText: '取消',
    inputValue: '已排查并完成处置',
    inputPattern: /.+/,
    inputErrorMessage: '请输入备注'
  })
  await resolveAlert({ alertId: row.alertId, remark: value })
  ElMessage.success('告警已解决')
  await loadData()
}

const getLevelType = (level) => ({ P0: 'danger', P1: 'warning', P2: 'info', P3: 'success' }[level] || 'info')
const getStatusType = (status) => ({ active: 'danger', acknowledged: 'warning', resolved: 'success' }[status] || 'info')
const getStatusText = (status) => ({ active: '未处理', acknowledged: '处理中', resolved: '已解决' }[status] || status)
const formatResponse = (value) => value === null || value === undefined ? '-' : `${Math.round(Number(value))}ms`
const formatTime = (time) => time ? new Date(time).toLocaleString('zh-CN', { hour12: false }) : '-'

onMounted(loadData)
</script>

<style scoped lang="scss">
.ops-hub {
  min-height: 100%;
  padding: 22px;
  background: #f5f7fb;
  color: #182235;
}

.ops-header,
.metric,
.panel {
  border: 1px solid #e1e8f2;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 12px 28px rgba(25, 42, 70, 0.06);
}

.ops-header {
  display: flex;
  justify-content: space-between;
  gap: 22px;
  align-items: center;
  padding: 26px;
  background: linear-gradient(135deg, #fff 0%, #eff5ff 100%);

  p {
    margin: 0 0 8px;
    color: #2764d8;
    font-weight: 700;
  }

  h1 {
    margin: 0;
    font-size: 28px;
  }
}

.ops-actions {
  display: flex;
  gap: 12px;
}

.ops-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin: 18px 0;
}

.metric {
  padding: 18px;

  span,
  small {
    display: block;
    color: #6f7e91;
  }

  strong {
    display: block;
    margin: 10px 0 6px;
    font-size: 30px;
  }
}

.ops-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 18px;
}

.panel {
  padding: 20px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 16px;

  h2 {
    margin: 0;
    font-size: 18px;
  }

  p {
    margin: 6px 0 0;
    color: #7a8799;
    font-size: 13px;
  }
}

.service-stack {
  display: grid;
  gap: 12px;
}

.service-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 12px;
  background: #f7fafc;

  i {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #9aa7b7;
  }

  i.healthy {
    background: #20b486;
  }

  i.degraded {
    background: #e6a23c;
  }

  i.unhealthy,
  i.down {
    background: #e45656;
  }

  div {
    min-width: 0;
  }

  b,
  span {
    display: block;
  }

  span {
    margin-top: 4px;
    color: #7a8799;
    font-size: 12px;
  }
}

@media (max-width: 1200px) {
  .ops-metrics,
  .ops-grid {
    grid-template-columns: 1fr;
  }
}
</style>
