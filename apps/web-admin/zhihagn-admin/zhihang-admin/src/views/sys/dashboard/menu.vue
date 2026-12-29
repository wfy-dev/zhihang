<template>
  <div class="workbench-page">
    <section class="workbench-hero">
      <div>
        <p class="eyebrow">职航后台管理</p>
        <h1>核心数据工作台</h1>
        <p class="hero-copy">把用户、岗位、企业、预警和系统健康收在同一个运营视角里</p>
      </div>
      <div class="hero-actions">
        <el-button :icon="Refresh" :loading="loading" @click="loadAll">刷新</el-button>
        <el-button type="primary" :icon="WarningFilled" @click="go('/sys/market/menu')">处理招聘风险</el-button>
      </div>
    </section>

    <section class="metric-grid">
      <div v-for="item in metricCards" :key="item.label" class="metric-card">
        <div class="metric-top">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </div>
        <strong>{{ item.value }}</strong>
        <small>{{ item.hint }}</small>
      </div>
    </section>

    <section class="content-grid">
      <div class="panel large-panel">
        <div class="panel-header">
          <div>
            <h2>近 7 天用户增长</h2>
            <p>注册与活跃趋势，辅助判断运营投放质量</p>
          </div>
          <el-tag effect="plain">真实统计</el-tag>
        </div>
        <div class="trend-list" v-if="growthBars.length">
          <div v-for="item in growthBars" :key="item.date" class="trend-row">
            <span>{{ formatDay(item.date) }}</span>
            <div class="trend-track">
              <i :style="{ width: `${item.percent}%` }"></i>
            </div>
            <b>{{ item.registered }} / {{ item.active }}</b>
          </div>
        </div>
        <el-empty v-else description="暂无增长数据" />
      </div>

      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>系统健康</h2>
            <p>{{ healthSummary }}</p>
          </div>
          <el-button link type="primary" @click="go('/sys/ops/health')">查看详情</el-button>
        </div>
        <div class="health-list">
          <div v-for="service in healthList.slice(0, 6)" :key="service.serviceName" class="health-item">
            <span class="status-dot" :class="service.status"></span>
            <div>
              <b>{{ service.serviceName }}</b>
              <small>{{ formatResponse(service.responseTime) }} · {{ formatTime(service.lastCheck) }}</small>
            </div>
            <el-tag :type="getHealthType(service.status)" size="small">{{ getHealthText(service.status) }}</el-tag>
          </div>
        </div>
      </div>
    </section>

    <section class="content-grid lower-grid">
      <div class="panel large-panel">
        <div class="panel-header">
          <div>
            <h2>招聘广场待处理预警</h2>
            <p>从发现风险到处置留痕，形成监管闭环</p>
          </div>
          <el-button link type="primary" @click="go('/sys/market/monitor')">进入实时监管</el-button>
        </div>
        <el-table :data="alertPreview" v-loading="alertsLoading" size="large" class="zh-premium-table">
          <el-table-column prop="level" label="等级" width="88">
            <template #default="{ row }">
              <el-tag :type="getLevelType(row.level)" effect="dark">{{ row.level }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="ruleName" label="规则" min-width="150">
            <template #default="{ row }">{{ row.ruleName || row.source }}</template>
          </el-table-column>
          <el-table-column prop="message" label="风险内容" min-width="260" show-overflow-tooltip />
          <el-table-column label="目标" width="140">
            <template #default="{ row }">{{ row.targetIp || (row.targetUserId ? `用户 ${row.targetUserId}` : '-') }}</template>
          </el-table-column>
          <el-table-column label="操作" width="190" fixed="right">
            <template #default="{ row }">
              <el-button link type="danger" @click="handleBlock(row)">断流</el-button>
              <el-button link type="info" @click="handleIgnore(row)">误报</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>今日待办</h2>
            <p>按当前数据生成，不再写死</p>
          </div>
        </div>
        <div class="todo-stack">
          <button v-for="todo in todoItems" :key="todo.title" type="button" @click="go(todo.path)">
            <span>{{ todo.title }}</span>
            <b>{{ todo.value }}</b>
          </button>
        </div>
      </div>
    </section>

    <section class="panel">
      <div class="panel-header">
        <div>
          <h2>最近审计日志</h2>
          <p>所有监管动作都会进入审计留痕</p>
        </div>
        <el-button link type="primary" @click="go('/sys/ops/audit')">查看审计</el-button>
      </div>
      <el-timeline v-loading="logsLoading" class="audit-line">
        <el-timeline-item
          v-for="log in recentLogs"
          :key="log.logId || `${log.action}-${log.createdAt}`"
          :timestamp="formatTime(log.createdAt)"
          placement="top"
        >
          <div class="log-row">
            <b>{{ log.operatorName || `管理员 ${log.operatorId}` }}</b>
            <span>{{ getActionText(log.action) }}</span>
            <small>{{ log.module || log.targetType || 'system' }}</small>
          </div>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-if="!logsLoading && recentLogs.length === 0" description="暂无审计日志" />
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Briefcase,
  CircleCheckFilled,
  OfficeBuilding,
  Refresh,
  TrendCharts,
  User,
  WarningFilled
} from '@element-plus/icons-vue'
import request from '@/utils/request'
import { getServiceHealthOverview } from '@/api/opsAlert'
import {
  getMonitorAlertList,
  getMonitorStatistics,
  immediateBlockAlert,
  markAsFalsePositive
} from '@/api/monitor'

const router = useRouter()
const loading = ref(false)
const alertsLoading = ref(false)
const logsLoading = ref(false)
const dashboard = ref({})
const marketStats = reactive({
  activeAlertCount: 0,
  todayBlockCount: 0,
  maliciousAccountCount: 0
})
const healthList = ref([])
const alertPreview = ref([])
const recentLogs = ref([])

const core = computed(() => dashboard.value.coreMetrics || {})
const metricCards = computed(() => [
  { label: '总用户数', value: core.value.totalUsers || 0, hint: '求职者画像', icon: User },
  { label: '在招岗位', value: core.value.activeJobs || 0, hint: '当前可投递岗位', icon: Briefcase },
  { label: '入驻企业', value: core.value.totalCompanies || 0, hint: '已认证企业', icon: OfficeBuilding },
  { label: '招聘风险', value: marketStats.activeAlertCount || 0, hint: `今日已处置 ${marketStats.todayBlockCount || 0}`, icon: WarningFilled },
  { label: '待处理投诉', value: core.value.pendingComplaints || 0, hint: '需要仲裁处理', icon: TrendCharts },
  { label: '服务正常率', value: `${healthRatio.value}%`, hint: `${healthyCount.value}/${healthList.value.length} 个服务健康`, icon: CircleCheckFilled }
])

const healthyCount = computed(() => healthList.value.filter(item => item.status === 'healthy').length)
const healthRatio = computed(() => {
  if (!healthList.value.length) return 0
  return Math.round((healthyCount.value / healthList.value.length) * 100)
})
const healthSummary = computed(() => {
  if (!healthList.value.length) return '暂无服务指标'
  return `${healthyCount.value} 个服务健康，${healthList.value.length - healthyCount.value} 个服务需关注`
})

const growthBars = computed(() => {
  const rows = (dashboard.value.userGrowthTrend || []).slice(-7)
  const max = Math.max(...rows.map(item => Number(item.registered || 0) + Number(item.active || 0)), 1)
  return rows.map(item => ({
    ...item,
    percent: Math.max(6, Math.round(((Number(item.registered || 0) + Number(item.active || 0)) / max) * 100))
  }))
})

const todoItems = computed(() => [
  { title: '处理招聘风险', value: marketStats.activeAlertCount || 0, path: '/sys/market/monitor' },
  { title: '检查异常服务', value: Math.max(0, healthList.value.length - healthyCount.value), path: '/sys/ops/health' },
  { title: '处理投诉仲裁', value: core.value.pendingComplaints || 0, path: '/sys/complaint/list' },
  { title: '审核岗位合规', value: core.value.activeJobs || 0, path: '/market/job/audit' }
])

const go = (path) => router.push(path)

const normalizeService = (item = {}) => ({
  ...item,
  status: (item.healthStatus || item.status || 'unknown').toLowerCase(),
  responseTime: item.avgResponseTime ?? item.responseTime,
  lastCheck: item.collectedAt ?? item.lastCheck
})

const loadAll = async () => {
  loading.value = true
  await Promise.allSettled([
    loadDashboard(),
    loadHealth(),
    loadMarket(),
    loadLogs()
  ])
  loading.value = false
}

const loadDashboard = async () => {
  const res = await request({ url: '/admin/dashboard/stats', method: 'get' })
  dashboard.value = res || {}
}

const loadHealth = async () => {
  const res = await getServiceHealthOverview()
  const list = Array.isArray(res) ? res : []
  healthList.value = list.map(normalizeService)
}

const loadMarket = async () => {
  alertsLoading.value = true
  try {
    const [stats, page] = await Promise.all([
      getMonitorStatistics(),
      getMonitorAlertList({ pageNum: 1, pageSize: 5, status: 'active' })
    ])
    Object.assign(marketStats, stats || {})
    alertPreview.value = page?.records || []
  } finally {
    alertsLoading.value = false
  }
}

const loadLogs = async () => {
  logsLoading.value = true
  try {
    const res = await request({
      url: '/admin/ops/logs',
      method: 'get',
      params: { pageNum: 1, pageSize: 5 }
    })
    recentLogs.value = res?.records || []
  } catch (error) {
    recentLogs.value = []
  } finally {
    logsLoading.value = false
  }
}

const handleBlock = async (row) => {
  await ElMessageBox.confirm(`确认对预警 ${row.alertId} 执行断流处置？`, '监管处置确认', {
    type: 'warning',
    confirmButtonText: '确认处置',
    cancelButtonText: '取消'
  })
  await immediateBlockAlert({
    alertId: row.alertId,
    userId: row.targetUserId,
    reason: '核心工作台快速断流处置'
  })
  ElMessage.success('处置完成，已写入审计日志')
  await loadMarket()
  await loadLogs()
}

const handleIgnore = async (row) => {
  await markAsFalsePositive({
    alertId: row.alertId,
    reason: '核心工作台标记误报'
  })
  ElMessage.success('已标记误报')
  await loadMarket()
  await loadLogs()
}

const getLevelType = (level) => ({ P0: 'danger', P1: 'warning', P2: 'info', P3: 'success' }[level] || 'info')
const getHealthType = (status) => ({ healthy: 'success', degraded: 'warning', unhealthy: 'danger', down: 'info' }[status] || 'info')
const getHealthText = (status) => ({ healthy: '正常', degraded: '降级', unhealthy: '异常', down: '离线' }[status] || status)
const formatResponse = (value) => value === null || value === undefined ? '-' : `${Math.round(Number(value))}ms`
const formatDay = (date) => date ? date.slice(5) : '-'
const formatTime = (time) => time ? new Date(time).toLocaleString('zh-CN', { hour12: false }) : '-'
const getActionText = (action) => ({
  block_spam_user: '封禁风险账号',
  resolve_market_alert: '闭环招聘预警',
  resolve_alert: '处理预警',
  seed_market_monitor: '初始化监管数据'
}[action] || action || '执行操作')

onMounted(loadAll)
</script>

<style scoped lang="scss">
/* ============================================================
   💎 全局基础与极光质感容器
============================================================ */
.workbench-page {
  min-height: calc(100vh - 84px);
  padding: 24px;
  background: linear-gradient(135deg, #f4f7fe 0%, #e9f0fc 100%);
  color: #182235;
  animation: fade-in-up 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
}

/* ============================================================
   🚀 英雄欢迎区 (Hero Section)
============================================================ */
.workbench-hero {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  align-items: center;
  padding: 32px 36px;
  border: none;
  border-radius: 20px;
  background: linear-gradient(135deg, #ffffff 0%, #f3f8ff 100%);
  box-shadow: 0 8px 32px rgba(37, 99, 255, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.6);
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(37, 99, 255, 0.08) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
  }

  h1 {
    margin: 8px 0 10px;
    font-size: 32px;
    font-weight: 850;
    letter-spacing: -0.5px;
    background: linear-gradient(135deg, #13213a 0%, #2563ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.2;
  }
}

.eyebrow {
  margin: 0;
  color: #2563ff;
  font-size: 14px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.hero-copy {
  margin: 0;
  color: #64748b;
  font-size: 15px;
}

.hero-actions {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  justify-content: flex-end;
  position: relative;
  z-index: 2;

  .el-button {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s ease;
    
    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.08);
    }
  }

  .el-button--primary {
    background: linear-gradient(135deg, #2563ff 0%, #1d4ed8 100%);
    border: none;
    box-shadow: 0 4px 14px rgba(37, 99, 255, 0.25);
  }
}

/* ============================================================
   📊 核心指标卡组 (Metric Cards)
============================================================ */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 16px;
  margin: 24px 0;
}

.metric-card,
.panel {
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  box-shadow: 0 6px 24px rgba(28, 42, 75, 0.04);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.metric-card {
  padding: 22px 20px;
  position: relative;
  overflow: hidden;

  &:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 12px 32px rgba(37, 99, 255, 0.08);
    border-color: rgba(37, 99, 255, 0.1);
  }

  strong {
    display: block;
    margin-top: 14px;
    font-size: 32px;
    font-weight: 850;
    line-height: 1;
    color: #1e293b;
    background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  small {
    display: block;
    margin-top: 10px;
    color: #94a3b8;
    font-weight: 500;
  }
}

.metric-top {
  display: flex;
  gap: 8px;
  align-items: center;
  color: #64748b;
  font-size: 14px;
  font-weight: 600;

  .el-icon {
    font-size: 16px;
    color: #2563ff;
    background: #eff4ff;
    padding: 6px;
    border-radius: 8px;
  }
}

/* ============================================================
   📈 内容区容器与面板 (Content Panels)
============================================================ */
.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(320px, 0.75fr);
  gap: 20px;
  margin-bottom: 20px;
}

.panel {
  padding: 24px;

  &:hover {
    box-shadow: 0 10px 30px rgba(28, 42, 75, 0.06);
  }
}

.panel-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 20px;

  h2 {
    margin: 0;
    font-size: 19px;
    font-weight: 800;
    color: #0f172a;
    display: flex;
    align-items: center;
    gap: 8px;

    &::before {
      content: '';
      display: block;
      width: 4px;
      height: 16px;
      background: #2563ff;
      border-radius: 4px;
    }
  }

  p {
    margin: 8px 0 0;
    color: #64748b;
    font-size: 13.5px;
  }
}

/* ============================================================
   🌊 趋势轨道流光动效 (Trend Tracks)
============================================================ */
.trend-row,
.health-item,
.log-row {
  display: flex;
  align-items: center;
  gap: 14px;
}

.trend-row {
  margin-bottom: 16px;

  span {
    width: 60px;
    color: #64748b;
    font-weight: 600;
  }

  b {
    width: 90px;
    text-align: right;
    font-size: 14px;
    color: #334155;
    font-weight: 700;
  }
}

.trend-track {
  flex: 1;
  height: 12px;
  overflow: hidden;
  border-radius: 999px;
  background: #f1f5f9;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.05);

  i {
    display: block;
    height: 100%;
    border-radius: inherit;
    background: linear-gradient(90deg, #2563ff 0%, #00b8a9 100%);
    position: relative;
    overflow: hidden;

    /* 动态流光扫光效果 */
    &::after {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      bottom: 0;
      right: 0;
      background: linear-gradient(
        90deg,
        rgba(255, 255, 255, 0) 0%,
        rgba(255, 255, 255, 0.4) 50%,
        rgba(255, 255, 255, 0) 100%
      );
      transform: skewX(-20deg) translateX(-150%);
      animation: shimmer 2.5s infinite;
    }
  }
}

/* ============================================================
   💓 系统健康圆点呼吸灯 (Status Pulses)
============================================================ */
.health-list {
  display: grid;
  gap: 14px;
}

.health-item {
  padding: 14px 16px;
  border-radius: 14px;
  background: #f8fafc;
  border: 1px solid #f1f5f9;
  transition: background 0.2s ease;

  &:hover {
    background: #f1f5f9;
  }

  div {
    flex: 1;
    min-width: 0;
  }

  b {
    display: block;
    color: #1e293b;
    font-weight: 700;
  }

  small {
    display: block;
    margin-top: 6px;
    color: #64748b;
  }
}

.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #94a3b8;
  position: relative;

  &.healthy {
    background: #10b981;
    box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4);
    animation: pulse-healthy 2s infinite;
  }

  &.degraded {
    background: #f59e0b;
  }

  &.unhealthy,
  &.down {
    background: #ef4444;
    box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.5);
    animation: pulse-danger 1.5s infinite;
  }
}

/* ============================================================
   📃 高级预警表格 (Premium Table)
============================================================ */
:deep(.zh-premium-table) {
  --el-table-border-color: transparent;
  --el-table-header-bg-color: transparent;
  background: transparent !important;
  border-radius: 12px;
  overflow: hidden;

  .el-table__header-wrapper th {
    background: linear-gradient(180deg, #f8faff 0%, #f0f5ff 100%) !important;
    color: #334155 !important;
    font-weight: 800 !important;
    padding: 12px 0 !important;
    border-bottom: 2px solid #e2e8f0 !important;
  }

  .el-table__row {
    transition: all 0.3s ease !important;
  }

  .el-table__row:hover > td.el-table__cell {
    background-color: #f8fafc !important;
    transform: scale(1.002);
  }

  .el-table__cell {
    padding: 14px 0 !important;
    border-bottom: 1px solid rgba(226, 232, 240, 0.5) !important;
  }
}

/* ============================================================
   📌 交互栈与日志 (Todos & Logs)
============================================================ */
.todo-stack {
  display: grid;
  gap: 14px;

  button {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    padding: 16px 20px;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    background: linear-gradient(90deg, #f8fafc 0%, #ffffff 100%);
    color: #334155;
    cursor: pointer;
    text-align: left;
    font-weight: 600;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.02);

    b {
      font-size: 22px;
      color: #2563ff;
      transition: transform 0.2s ease;
    }

    &:hover {
      background: linear-gradient(90deg, #f0f5ff 0%, #ffffff 100%);
      border-color: #bfdbfe;
      transform: translateY(-2px);
      box-shadow: 0 6px 16px rgba(37, 99, 255, 0.08);

      b {
        transform: scale(1.1);
      }
    }

    &:active {
      transform: scale(0.98);
    }
  }
}

.audit-line {
  padding-top: 6px;
}

.log-row {
  padding: 14px;
  border-radius: 12px;
  background: #f8fafc;
  border: 1px solid #f1f5f9;

  small {
    margin-left: auto;
    color: #94a3b8;
    font-family: monospace;
  }
}

/* ============================================================
   🎬 动画关键帧 (Keyframes)
============================================================ */
@keyframes fade-in-up {
  0% {
    opacity: 0;
    transform: translateY(20px);
  }
  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes shimmer {
  0% { transform: skewX(-20deg) translateX(-150%); }
  100% { transform: skewX(-20deg) translateX(250%); }
}

@keyframes pulse-healthy {
  0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
  70% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
  100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}

@keyframes pulse-danger {
  0% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.5); }
  70% { box-shadow: 0 0 0 8px rgba(239, 68, 68, 0); }
  100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
}

/* ============================================================
   📱 响应式适配 (Responsive)
============================================================ */
@media (max-width: 1280px) {
  .metric-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
