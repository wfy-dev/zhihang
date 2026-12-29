<template>
  <div class="alert-container">
    <!-- 微服务负载监控看板 -->
    <el-card class="metrics-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>微服务负载监控看板</span>
          <el-select
            v-model="timeRange"
            size="small"
            style="width: 120px"
            @change="loadServiceMetrics"
          >
            <el-option label="近1小时" value="1h" />
            <el-option label="近6小时" value="6h" />
            <el-option label="近24小时" value="24h" />
            <el-option label="近7天" value="7d" />
          </el-select>
        </div>
      </template>

      <el-row :gutter="16">
        <el-col
          v-for="service in serviceList"
          :key="service.serviceName"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
        >
          <div class="service-card" :class="`health-${service.healthStatus}`">
            <div class="service-header">
              <span class="service-name">{{ service.serviceName }}</span>
              <el-tag :type="getHealthTagType(service.healthStatus)" size="small">
                {{ getHealthText(service.healthStatus) }}
              </el-tag>
            </div>
            <div class="service-metrics">
              <div class="metric-item">
                <span class="metric-label">CPU:</span>
                <el-progress
                  :percentage="service.cpuUsage || 0"
                  :color="getCpuColor(service.cpuUsage)"
                  :stroke-width="8"
                />
              </div>
              <div class="metric-item">
                <span class="metric-label">内存:</span>
                <el-progress
                  :percentage="service.memoryUsage || 0"
                  :color="getMemoryColor(service.memoryUsage)"
                  :stroke-width="8"
                />
              </div>
              <div class="metric-row">
                <span>QPS: {{ service.qps || 0 }}</span>
                <span>响应: {{ service.avgResponseTime || 0 }}ms</span>
              </div>
              <div class="metric-row">
                <span>错误率: {{ service.errorRate || 0 }}%</span>
                <span>连接: {{ service.activeConnections || 0 }}</span>
              </div>
            </div>
          </div>
        </el-col>
      </el-row>
    </el-card>

    <!-- 告警统计卡片 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card stat-p0">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon><WarningFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.p0Count }}</div>
              <div class="stat-label">P0 致命告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card stat-p1">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.p1Count }}</div>
              <div class="stat-label">P1 严重告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card stat-p2">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon><InfoFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.p2Count }}</div>
              <div class="stat-label">P2 警告告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <el-card shadow="hover" class="stat-card stat-p3">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon><Bell /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.p3Count }}</div>
              <div class="stat-label">P3 提示告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 告警列表 -->
    <el-card>
      <template #header>
        <div class="card-header">
          <span>分级告警管理</span>
          <div class="header-actions">
            <el-button type="primary" size="small" @click="showBackupDialog">
              数据灾备管理
            </el-button>
            <el-badge :value="unresolvedCount" class="alert-badge">
              <el-button type="danger" size="small" @click="handleBatchProcess">
                批量处理
              </el-button>
            </el-badge>
          </div>
        </div>
      </template>

      <!-- 筛选条件 -->
      <el-form :inline="true" :model="queryParams" class="filter-form">
        <el-form-item label="告警级别">
          <el-select v-model="queryParams.level" placeholder="全部级别" clearable style="width: 120px">
            <el-option label="P0 致命" value="P0" />
            <el-option label="P1 严重" value="P1" />
            <el-option label="P2 警告" value="P2" />
            <el-option label="P3 提示" value="P3" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理状态">
          <el-select v-model="queryParams.status" placeholder="全部状态" clearable style="width: 120px">
            <el-option label="待处理" value="active" />
            <el-option label="处理中" value="acknowledged" />
            <el-option label="已解决" value="resolved" />
          </el-select>
        </el-form-item>
        <el-form-item label="告警来源">
          <el-select v-model="queryParams.source" placeholder="全部来源" clearable style="width: 140px">
            <el-option label="服务监控" value="service_monitor" />
            <el-option label="行为监控" value="behavior_monitor" />
            <el-option label="系统检测" value="system_check" />
            <el-option label="人工上报" value="manual_report" />
          </el-select>
        </el-form-item>
        <el-form-item label="服务名称">
          <el-input v-model="queryParams.serviceName" placeholder="输入服务名" clearable style="width: 150px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleQuery">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 告警表格 -->
      <el-table
        :data="alerts"
        v-loading="loading"
        border
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="alertId" label="告警ID" width="90" align="center" />
        <el-table-column prop="level" label="级别" width="90" align="center">
          <template #default="scope">
            <el-tag :type="getLevelType(scope.row.level)" effect="dark">
              {{ scope.row.level }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="serviceName" label="关联服务" width="140" />
        <el-table-column prop="message" label="告警信息" min-width="200" show-overflow-tooltip />
        <el-table-column prop="handlerName" label="处理人" width="100" align="center">
          <template #default="scope">
            {{ scope.row.handlerName || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="触发时间" width="170" align="center" />
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="scope">
            <el-button
              v-if="scope.row.status === 'active'"
              v-auth="'sys:ops:alert'"
              link
              type="warning"
              size="small"
              @click="handleAcknowledge(scope.row)"
            >
              确认
            </el-button>
            <el-button
              v-if="scope.row.status !== 'resolved'"
              v-auth="'sys:ops:alert'"
              link
              type="primary"
              size="small"
              @click="handleResolve(scope.row)"
            >
              处理
            </el-button>
            <el-button
              v-if="!scope.row.handlerId"
              v-auth="'sys:ops:alert'"
              link
              type="success"
              size="small"
              @click="handleAssign(scope.row)"
            >
              指派
            </el-button>
            <el-button link type="info" size="small" @click="handleViewDetail(scope.row)">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.pageNum"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 告警处理对话框 -->
    <el-dialog
      v-model="resolveDialogVisible"
      title="处理告警"
      width="500px"
    >
      <el-form :model="resolveForm" label-width="100px">
        <el-form-item label="告警级别">
          <el-tag :type="getLevelType(currentAlert?.level)">{{ currentAlert?.level }}</el-tag>
        </el-form-item>
        <el-form-item label="告警信息">
          <div>{{ currentAlert?.message }}</div>
        </el-form-item>
        <el-form-item label="处理备注" required>
          <el-input
            v-model="resolveForm.resolveNote"
            type="textarea"
            :rows="4"
            placeholder="请输入处理说明..."
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resolveDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="resolving" @click="confirmResolve">
          确认处理
        </el-button>
      </template>
    </el-dialog>

    <!-- 告警指派对话框 -->
    <el-dialog
      v-model="assignDialogVisible"
      title="指派告警"
      width="400px"
    >
      <el-form :model="assignForm" label-width="80px">
        <el-form-item label="处理人" required>
          <el-select v-model="assignForm.handlerId" placeholder="选择处理人" style="width: 100%">
            <el-option
              v-for="person in opsPersonnel"
              :key="person.userId"
              :label="person.realName"
              :value="person.userId"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="assigning" @click="confirmAssign">
          确认指派
        </el-button>
      </template>
    </el-dialog>

    <!-- 告警详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="告警详情"
      width="600px"
    >
      <el-descriptions :column="2" border v-if="currentAlert">
        <el-descriptions-item label="告警ID">{{ currentAlert.alertId }}</el-descriptions-item>
        <el-descriptions-item label="告警级别">
          <el-tag :type="getLevelType(currentAlert.level)">{{ currentAlert.level }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="关联服务">{{ currentAlert.serviceName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="告警来源">{{ getSourceText(currentAlert.source) }}</el-descriptions-item>
        <el-descriptions-item label="处理状态" :span="2">
          <el-tag :type="getStatusType(currentAlert.status)">{{ getStatusText(currentAlert.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="告警信息" :span="2">{{ currentAlert.message }}</el-descriptions-item>
        <el-descriptions-item label="处理人">{{ currentAlert.handlerName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="指派时间">{{ currentAlert.assignedAt || '-' }}</el-descriptions-item>
        <el-descriptions-item label="触发时间" :span="2">{{ currentAlert.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="解决时间" :span="2">{{ currentAlert.resolvedAt || '-' }}</el-descriptions-item>
        <el-descriptions-item label="处理备注" :span="2">{{ currentAlert.resolveNote || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 批量处理对话框 -->
    <el-dialog
      v-model="batchProcessDialogVisible"
      title="批量处理告警"
      width="500px"
    >
      <el-form :model="batchProcessForm" label-width="100px">
        <el-form-item label="已选告警">
          <el-tag v-for="id in selectedIds" :key="id" style="margin-right: 8px">
            #{{ id }}
          </el-tag>
        </el-form-item>
        <el-form-item label="操作类型" required>
          <el-radio-group v-model="batchProcessForm.action">
            <el-radio label="acknowledge">确认(处理中)</el-radio>
            <el-radio label="resolve">标记为已解决</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="处理备注" required>
          <el-input
            v-model="batchProcessForm.resolveNote"
            type="textarea"
            :rows="4"
            placeholder="请输入处理说明..."
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="batchProcessDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="batchProcessing" @click="confirmBatchProcess">
          确认处理
        </el-button>
      </template>
    </el-dialog>

    <!-- 数据灾备管理抽屉 -->
    <el-drawer
      v-model="backupDrawerVisible"
      title="数据灾备与冷热备份管理"
      size="70%"
    >
      <BackupManagement v-if="backupDrawerVisible" />
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { WarningFilled, Warning, InfoFilled, Bell } from '@element-plus/icons-vue'
import {
  getAlertList,
  acknowledgeAlert,
  resolveAlert,
  assignAlert,
  batchProcessAlerts,
  getServiceMetrics,
  getOpsPersonnel
} from '@/api/opsAlert'
import BackupManagement from './components/BackupManagement.vue'

// 微服务指标
const timeRange = ref('1h')
const serviceList = ref([])

// 告警统计
const stats = reactive({
  p0Count: 0,
  p1Count: 0,
  p2Count: 0,
  p3Count: 0
})

// 查询参数
const queryParams = reactive({
  level: '',
  status: '',
  source: '',
  serviceName: ''
})

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
})

// 告警列表
const loading = ref(false)
const alerts = ref([])
const selectedIds = ref([])

// 对话框
const resolveDialogVisible = ref(false)
const assignDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const batchProcessDialogVisible = ref(false)
const backupDrawerVisible = ref(false)

const currentAlert = ref(null)
const resolving = ref(false)
const assigning = ref(false)
const batchProcessing = ref(false)

const resolveForm = reactive({
  resolveNote: ''
})

const assignForm = reactive({
  handlerId: null
})

const batchProcessForm = reactive({
  action: 'acknowledge',
  resolveNote: ''
})

const opsPersonnel = ref([])

// 计算未解决告警数
const unresolvedCount = computed(() => {
  return alerts.value.filter(a => a.status !== 'resolved').length
})

// 加载微服务指标
const loadServiceMetrics = async () => {
  try {
    const res = await getServiceMetrics({ timeRange: timeRange.value })
    if (res.code === 200) {
      serviceList.value = res.data || []
    }
  } catch (error) {
    console.error('加载微服务指标失败:', error)
  }
}

// 加载告警列表
const loadAlerts = async () => {
  loading.value = true
  try {
    // 过滤掉空字符串参数，避免影响后端查询
    const params = Object.fromEntries(
      Object.entries({
        ...queryParams,
        pageNum: pagination.pageNum,
        pageSize: pagination.pageSize
      }).filter(([_, value]) => value !== '' && value !== null && value !== undefined)
    )
    
    console.log('请求参数:', params)
    
    const res = await getAlertList(params)
    // 响应拦截器已经剥离了外层，res直接是data对象
    if (res && res.records) {
      alerts.value = res.records || []
      pagination.total = res.total || 0
      updateStats()
      console.log(`分页成功 - 第${pagination.pageNum}页, 共${pagination.total}条记录`)
    } else {
      console.warn('告警列表数据格式异常:', res)
    }
  } catch (error) {
    console.error('加载告警列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 更新统计数据
const updateStats = () => {
  stats.p0Count = alerts.value.filter(a => a.level === 'P0' && a.status !== 'resolved').length
  stats.p1Count = alerts.value.filter(a => a.level === 'P1' && a.status !== 'resolved').length
  stats.p2Count = alerts.value.filter(a => a.level === 'P2' && a.status !== 'resolved').length
  stats.p3Count = alerts.value.filter(a => a.level === 'P3' && a.status !== 'resolved').length
}

// 页码变化处理
const handleCurrentChange = (newPage) => {
  console.log(`页码变化: ${pagination.pageNum} -> ${newPage}`)
  loadAlerts()
}

// 每页条数变化处理
const handleSizeChange = (newSize) => {
  console.log(`每页条数变化: ${pagination.pageSize} -> ${newSize}`)
  pagination.pageSize = newSize
  pagination.pageNum = 1  // 改变每页条数时重置到第一页
  loadAlerts()
}

// 查询
const handleQuery = () => {
  pagination.pageNum = 1
  loadAlerts()
}

// 重置
const handleReset = () => {
  Object.assign(queryParams, {
    level: '',
    status: '',
    source: '',
    serviceName: ''
  })
  handleQuery()
}

// 选择变化
const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.alertId)
}

// 确认告警
const handleAcknowledge = async (row) => {
  try {
    await ElMessageBox.confirm('确认开始处理此告警?', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await acknowledgeAlert(row.alertId)
    ElMessage.success('已确认告警')
    loadAlerts()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认告警失败:', error)
    }
  }
}

// 处理告警
const handleResolve = (row) => {
  currentAlert.value = row
  resolveForm.resolveNote = ''
  resolveDialogVisible.value = true
}

// 确认处理
const confirmResolve = async () => {
  if (!resolveForm.resolveNote.trim()) {
    ElMessage.warning('请输入处理备注')
    return
  }
  resolving.value = true
  try {
    await resolveAlert({
      alertId: currentAlert.value.alertId,
      resolveNote: resolveForm.resolveNote
    })
    ElMessage.success('告警已处理')
    resolveDialogVisible.value = false
    loadAlerts()
  } catch (error) {
    console.error('处理告警失败:', error)
  } finally {
    resolving.value = false
  }
}

// 指派告警
const handleAssign = (row) => {
  currentAlert.value = row
  assignForm.handlerId = null
  assignDialogVisible.value = true
}

// 确认指派
const confirmAssign = async () => {
  if (!assignForm.handlerId) {
    ElMessage.warning('请选择处理人')
    return
  }
  assigning.value = true
  try {
    await assignAlert({
      alertId: currentAlert.value.alertId,
      handlerId: assignForm.handlerId
    })
    ElMessage.success('告警已指派')
    assignDialogVisible.value = false
    loadAlerts()
  } catch (error) {
    console.error('指派告警失败:', error)
  } finally {
    assigning.value = false
  }
}

// 查看详情
const handleViewDetail = (row) => {
  currentAlert.value = row
  detailDialogVisible.value = true
}

// 批量处理
const handleBatchProcess = () => {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请先选择要处理的告警')
    return
  }
  batchProcessForm.resolveNote = ''
  batchProcessDialogVisible.value = true
}

// 确认批量处理
const confirmBatchProcess = async () => {
  if (!batchProcessForm.resolveNote.trim()) {
    ElMessage.warning('请输入处理备注')
    return
  }
  batchProcessing.value = true
  try {
    await batchProcessAlerts({
      alertIds: selectedIds.value,
      action: batchProcessForm.action,
      resolveNote: batchProcessForm.resolveNote
    })
    ElMessage.success(`已成功处理 ${selectedIds.value.length} 条告警`)
    batchProcessDialogVisible.value = false
    loadAlerts()
  } catch (error) {
    console.error('批量处理失败:', error)
  } finally {
    batchProcessing.value = false
  }
}

// 显示灾备管理
const showBackupDialog = () => {
  backupDrawerVisible.value = true
}

// 加载运维人员列表
const loadOpsPersonnel = async () => {
  try {
    const res = await getOpsPersonnel()
    if (res.code === 200) {
      opsPersonnel.value = res.data || []
    }
  } catch (error) {
    console.error('加载运维人员失败:', error)
  }
}

// 辅助函数
const getLevelType = (level) => {
  const map = {
    'P0': 'danger',
    'P1': 'warning',
    'P2': 'info',
    'P3': ''
  }
  return map[level] || ''
}

const getStatusType = (status) => {
  const map = {
    active: 'danger',
    acknowledged: 'warning',
    resolved: 'success'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    active: '待处理',
    acknowledged: '处理中',
    resolved: '已解决'
  }
  return map[status] || status
}

const getSourceText = (source) => {
  const map = {
    'service_monitor': '服务监控',
    'behavior_monitor': '行为监控',
    'system_check': '系统检测',
    'manual_report': '人工上报'
  }
  return map[source] || source
}

const getHealthTagType = (status) => {
  const map = {
    'healthy': 'success',
    'degraded': 'warning',
    'unhealthy': 'danger'
  }
  return map[status] || 'info'
}

const getHealthText = (status) => {
  const map = {
    'healthy': '健康',
    'degraded': '降级',
    'unhealthy': '故障'
  }
  return map[status] || status
}

const getCpuColor = (usage) => {
  if (usage > 90) return '#f56c6c'
  if (usage > 70) return '#e6a23c'
  return '#67c23a'
}

const getMemoryColor = (usage) => {
  if (usage > 85) return '#f56c6c'
  if (usage > 65) return '#e6a23c'
  return '#67c23a'
}

// 定时刷新
let refreshTimer = null

onMounted(() => {
  loadServiceMetrics()
  loadAlerts()
  loadOpsPersonnel()

  // 每30秒刷新一次微服务指标
  refreshTimer = setInterval(() => {
    loadServiceMetrics()
  }, 30000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped lang="scss">
.alert-container {
  padding: 20px;

  .metrics-card {
    margin-bottom: 20px;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: bold;

    .header-actions {
      display: flex;
      gap: 10px;
      align-items: center;

      .alert-badge {
        margin-left: 10px;
      }
    }
  }

  .stats-row {
    margin-bottom: 20px;
  }

  .stat-card {
    margin-bottom: 16px;

    .stat-content {
      display: flex;
      align-items: center;
      gap: 16px;

      .stat-icon {
        font-size: 40px;
        opacity: 0.8;
      }

      .stat-info {
        flex: 1;

        .stat-value {
          font-size: 28px;
          font-weight: bold;
          line-height: 1.2;
        }

        .stat-label {
          font-size: 14px;
          color: #909399;
        }
      }
    }

    &.stat-p0 {
      border-left: 4px solid #f56c6c;

      .stat-icon {
        color: #f56c6c;
      }

      .stat-value {
        color: #f56c6c;
      }
    }

    &.stat-p1 {
      border-left: 4px solid #e6a23c;

      .stat-icon {
        color: #e6a23c;
      }

      .stat-value {
        color: #e6a23c;
      }
    }

    &.stat-p2 {
      border-left: 4px solid #409eff;

      .stat-icon {
        color: #409eff;
      }

      .stat-value {
        color: #409eff;
      }
    }

    &.stat-p3 {
      border-left: 4px solid #909399;

      .stat-icon {
        color: #909399;
      }

      .stat-value {
        color: #909399;
      }
    }
  }

  .filter-form {
    margin-bottom: 16px;
  }

  .pagination-wrapper {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }

  .service-card {
    background: #fff;
    border: 1px solid #ebeef5;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 16px;
    transition: all 0.3s;

    &:hover {
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
      transform: translateY(-2px);
    }

    &.health-healthy {
      border-left: 4px solid #67c23a;
    }

    &.health-degraded {
      border-left: 4px solid #e6a23c;
    }

    &.health-unhealthy {
      border-left: 4px solid #f56c6c;
      animation: pulse 2s infinite;
    }

    .service-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;

      .service-name {
        font-weight: bold;
        font-size: 16px;
      }
    }

    .service-metrics {
      .metric-item {
        margin-bottom: 12px;

        .metric-label {
          display: block;
          font-size: 12px;
          color: #909399;
          margin-bottom: 4px;
        }
      }

      .metric-row {
        display: flex;
        justify-content: space-between;
        font-size: 12px;
        color: #606266;
        margin-bottom: 8px;
      }
    }
  }
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(245, 108, 108, 0.4);
  }
  50% {
    box-shadow: 0 0 0 10px rgba(245, 108, 108, 0);
  }
}
</style>
