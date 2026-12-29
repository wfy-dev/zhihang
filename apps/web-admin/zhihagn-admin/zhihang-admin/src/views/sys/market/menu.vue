<template>
  <div class="market-hub">
    <section class="hub-header">
      <div>
        <p>招聘广场监管</p>
        <h1>风险发现、处置与审计闭环</h1>
      </div>
      <div class="hub-actions">
        <el-button :icon="Refresh" :loading="loading" @click="loadData">刷新监管数据</el-button>
        <el-button type="primary" :icon="Monitor" @click="router.push('/sys/market/monitor')">进入实时监管大盘</el-button>
      </div>
    </section>

    <section class="risk-strip">
      <div v-for="item in statCards" :key="item.label" class="risk-card">
        <span>{{ item.label }}</span>
        <strong>{{ item.value }}</strong>
        <small>{{ item.hint }}</small>
      </div>
    </section>

    <section class="market-layout">
      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>监管预警队列</h2>
            <p>按状态快速切换，可直接断流、忽略或撤销</p>
          </div>
          <el-segmented v-model="statusFilter" :options="statusOptions" @change="loadAlerts" />
        </div>

        <el-table :data="alerts" v-loading="loading" size="large">
          <el-table-column prop="level" label="等级" width="86">
            <template #default="{ row }">
              <el-tag :type="getLevelType(row.level)" effect="dark">{{ row.level }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="监管对象" width="170">
            <template #default="{ row }">
              <div class="subject">
                <b>{{ getTargetText(row) }}</b>
                <span>{{ getTargetType(row.targetType) }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="触发规则" min-width="160">
            <template #default="{ row }">{{ row.ruleName || row.source }}</template>
          </el-table-column>
          <el-table-column prop="message" label="风险说明" min-width="300" show-overflow-tooltip />
          <el-table-column label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="220" fixed="right">
            <template #default="{ row }">
              <template v-if="row.status === 'active'">
                <el-button link type="danger" @click="handleBlock(row)">断流</el-button>
                <el-button link type="info" @click="handleIgnore(row)">误报</el-button>
              </template>
              <el-button v-else-if="row.status === 'resolved'" link type="warning" @click="handleReopen(row)">撤销</el-button>
              <el-button link type="primary" @click="openDetail(row)">详情</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="pager">
          <el-pagination
            v-model:current-page="pagination.pageNum"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[5, 10, 20]"
            layout="total, sizes, prev, pager, next"
            @size-change="loadAlerts"
            @current-change="loadAlerts"
          />
        </div>
      </div>

      <aside class="panel side-panel">
        <div class="panel-header compact">
          <div>
            <h2>处置节奏</h2>
            <p>建议按风险等级排序处理</p>
          </div>
        </div>
        <div class="playbook">
          <div>
            <b>P0</b>
            <span>立即断流，冻结涉事账号，保留证据</span>
          </div>
          <div>
            <b>P1</b>
            <span>核查企业与 IP 行为，必要时限流</span>
          </div>
          <div>
            <b>P2</b>
            <span>标记处理中或误报，持续观察</span>
          </div>
        </div>
      </aside>
    </section>

    <el-drawer v-model="detailVisible" title="监管预警详情" size="560px">
      <el-descriptions v-if="currentAlert" :column="1" border>
        <el-descriptions-item label="预警 ID">{{ currentAlert.alertId }}</el-descriptions-item>
        <el-descriptions-item label="等级">{{ currentAlert.level }}</el-descriptions-item>
        <el-descriptions-item label="对象">{{ getTargetText(currentAlert) }}</el-descriptions-item>
        <el-descriptions-item label="规则">{{ currentAlert.ruleName || currentAlert.source }}</el-descriptions-item>
        <el-descriptions-item label="内容">{{ currentAlert.message }}</el-descriptions-item>
        <el-descriptions-item label="证据">{{ currentAlert.evidence || '-' }}</el-descriptions-item>
        <el-descriptions-item label="处理备注">{{ currentAlert.resolveNote || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Monitor, Refresh } from '@element-plus/icons-vue'
import {
  getMonitorAlertList,
  getMonitorStatistics,
  immediateBlockAlert,
  markAsFalsePositive,
  revokeBlockAlert
} from '@/api/monitor'

const router = useRouter()
const loading = ref(false)
const alerts = ref([])
const statusFilter = ref('active')
const statusOptions = [
  { label: '未处理', value: 'active' },
  { label: '已拦截', value: 'resolved' },
  { label: '已忽略', value: 'acknowledged' }
]
const pagination = reactive({ pageNum: 1, pageSize: 10, total: 0 })
const stats = reactive({
  activeAlertCount: 0,
  resolvedAlertCount: 0,
  acknowledgedAlertCount: 0,
  todayBlockCount: 0,
  currentHighRiskIPCount: 0,
  maliciousAccountCount: 0
})
const detailVisible = ref(false)
const currentAlert = ref(null)

const statCards = computed(() => [
  { label: '未处理预警', value: stats.activeAlertCount || 0, hint: '需要人工确认' },
  { label: '今日处置', value: stats.todayBlockCount || 0, hint: '已闭环拦截' },
  { label: '高危 IP', value: stats.currentHighRiskIPCount || 0, hint: '活跃风险源' },
  { label: '风险账号', value: stats.maliciousAccountCount || 0, hint: 'P0/P1 关联账号' }
])

const loadData = async () => {
  loading.value = true
  try {
    await Promise.all([loadStats(), loadAlerts()])
  } finally {
    loading.value = false
  }
}

const loadStats = async () => {
  Object.assign(stats, await getMonitorStatistics())
}

const loadAlerts = async () => {
  const page = await getMonitorAlertList({
    pageNum: pagination.pageNum,
    pageSize: pagination.pageSize,
    status: statusFilter.value
  })
  alerts.value = page?.records || []
  pagination.total = page?.total || 0
}

const handleBlock = async (row) => {
  await ElMessageBox.confirm(`确认断流预警 ${row.alertId}？`, '监管处置', {
    type: 'warning',
    confirmButtonText: '确认',
    cancelButtonText: '取消'
  })
  await immediateBlockAlert({
    alertId: row.alertId,
    userId: row.targetUserId,
    reason: '招聘广场监管页断流处置'
  })
  ElMessage.success('已断流并写入审计日志')
  await loadData()
}

const handleIgnore = async (row) => {
  await markAsFalsePositive({ alertId: row.alertId, reason: '招聘广场监管页标记误报' })
  ElMessage.success('已标记误报')
  await loadData()
}

const handleReopen = async (row) => {
  await revokeBlockAlert({ alertId: row.alertId, userId: row.targetUserId, reason: '招聘广场监管页撤销封禁' })
  statusFilter.value = 'active'
  ElMessage.success('已撤销并重新打开预警')
  await loadData()
}

const openDetail = (row) => {
  currentAlert.value = row
  detailVisible.value = true
}

const getLevelType = (level) => ({ P0: 'danger', P1: 'warning', P2: 'info', P3: 'success' }[level] || 'info')
const getStatusType = (status) => ({ active: 'danger', resolved: 'success', acknowledged: 'info' }[status] || 'info')
const getStatusText = (status) => ({ active: '未处理', resolved: '已拦截', acknowledged: '已忽略' }[status] || status)
const getTargetType = (type) => ({ hr: 'HR 账号', ip: 'IP 地址', company: '企业主体', job: '岗位内容', jobseeker: '求职者' }[type] || '监管主体')
const getTargetText = (row) => row.targetIp || (row.targetUserId ? `用户 ${row.targetUserId}` : row.serviceName || '-')

onMounted(loadData)
</script>

<style scoped lang="scss">
.market-hub {
  min-height: 100%;
  padding: 22px;
  background: #f5f7fb;
  color: #182235;
}

.hub-header,
.panel,
.risk-card {
  border: 1px solid #e1e8f2;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 12px 28px rgba(25, 42, 70, 0.06);
}

.hub-header {
  display: flex;
  justify-content: space-between;
  gap: 22px;
  align-items: center;
  padding: 26px;
  background: linear-gradient(135deg, #fff 0%, #eef6f3 100%);

  p {
    margin: 0 0 8px;
    color: #147e70;
    font-weight: 700;
  }

  h1 {
    margin: 0;
    font-size: 28px;
  }
}

.hub-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.risk-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin: 18px 0;
}

.risk-card {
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
    color: #172033;
  }
}

.market-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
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

.subject {
  display: grid;
  gap: 4px;

  span {
    color: #7a8799;
    font-size: 12px;
  }
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.playbook {
  display: grid;
  gap: 12px;

  div {
    display: grid;
    gap: 6px;
    padding: 14px;
    border-radius: 12px;
    background: #f7fafc;
  }

  b {
    color: #d64545;
  }

  span {
    color: #64748b;
    font-size: 13px;
    line-height: 1.6;
  }
}

@media (max-width: 1200px) {
  .risk-strip,
  .market-layout {
    grid-template-columns: 1fr;
  }
}
</style>
