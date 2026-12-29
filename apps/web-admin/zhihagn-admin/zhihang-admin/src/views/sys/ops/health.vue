<template>
  <div class="health-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>服务健康监控</span>
          <div class="header-actions">
            <span v-if="lastRefreshTime" class="refresh-time">最后刷新: {{ lastRefreshTime }}</span>
            <el-button type="primary" size="small" @click="refreshHealth" :loading="loading">
              <el-icon><Refresh /></el-icon>
              刷新状态
            </el-button>
          </div>
        </div>
      </template>
      
      <!-- 统计概览 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-statistic title="服务总数" :value="services.length">
            <template #suffix>个</template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="正常服务" :value="healthyCount">
            <template #suffix>
              <el-tag type="success" size="small">正常</el-tag>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="异常服务" :value="unhealthyCount">
            <template #suffix>
              <el-tag type="danger" size="small">异常</el-tag>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="平均响应时间">
            <template #prefix>{{ avgResponseTime }}</template>
            <template #suffix>ms</template>
          </el-statistic>
        </el-col>
      </el-row>
      
      <!-- 服务列表 -->
      <el-table 
        :data="services" 
        v-loading="loading" 
        border 
        stripe
        :row-class-name="getRowClassName"
      >
        <el-table-column prop="serviceName" label="服务名称" min-width="150" />
        <el-table-column prop="status" label="运行状态" width="120" align="center">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="dark">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="responseTime" label="响应时间" width="120" align="center">
          <template #default="scope">
            <span :class="getResponseTimeClass(scope.row.responseTime)">
              {{ formatResponseTime(scope.row.responseTime) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="cpuUsage" label="CPU使用率" width="120" align="center">
          <template #default="scope">
            <el-progress 
              :percentage="scope.row.cpuUsage || 0" 
              :color="getProgressColor(scope.row.cpuUsage)"
              :stroke-width="8"
            />
          </template>
        </el-table-column>
        <el-table-column prop="memoryUsage" label="内存使用率" width="120" align="center">
          <template #default="scope">
            <el-progress 
              :percentage="scope.row.memoryUsage || 0" 
              :color="getProgressColor(scope.row.memoryUsage)"
              :stroke-width="8"
            />
          </template>
        </el-table-column>
        <el-table-column prop="qps" label="QPS" width="110" align="center">
          <template #default="scope">
            {{ formatNumber(scope.row.qps) }}
          </template>
        </el-table-column>
        <el-table-column prop="errorRate" label="错误率" width="110" align="center">
          <template #default="scope">
            <span :class="{ 'response-danger': scope.row.errorRate > 3 }">
              {{ formatPercent(scope.row.errorRate) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="lastCheck" label="最后检查" width="180" align="center">
          <template #default="scope">
            {{ formatTime(scope.row.lastCheck) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="scope">
            <el-button 
              type="primary" 
              link 
              size="small"
              @click="viewServiceDetail(scope.row)"
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 空状态 -->
      <el-empty v-if="!loading && services.length === 0" description="暂无服务数据" />
    </el-card>

    <el-dialog v-model="detailVisible" title="服务健康详情" width="620px">
      <el-descriptions v-if="currentService" :column="2" border>
        <el-descriptions-item label="服务名称">{{ currentService.serviceName }}</el-descriptions-item>
        <el-descriptions-item label="实例">{{ currentService.instanceId || '-' }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentService.status)">
            {{ getStatusText(currentService.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="平均响应">{{ formatResponseTime(currentService.responseTime) }}</el-descriptions-item>
        <el-descriptions-item label="CPU">{{ formatPercent(currentService.cpuUsage) }}</el-descriptions-item>
        <el-descriptions-item label="内存">{{ formatPercent(currentService.memoryUsage) }}</el-descriptions-item>
        <el-descriptions-item label="磁盘">{{ formatPercent(currentService.diskUsage) }}</el-descriptions-item>
        <el-descriptions-item label="线程池">{{ formatPercent(currentService.threadPoolUsage) }}</el-descriptions-item>
        <el-descriptions-item label="活跃连接">{{ currentService.activeConnections || 0 }}</el-descriptions-item>
        <el-descriptions-item label="采集时间">{{ formatTime(currentService.lastCheck) }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getServiceHealthOverview } from '@/api/opsAlert'

const loading = ref(false)
const services = ref([])
const lastRefreshTime = ref('')
const detailVisible = ref(false)
const currentService = ref(null)

// 计算属性
const healthyCount = computed(() => {
  return services.value.filter(s => s.status === 'healthy').length
})

const unhealthyCount = computed(() => {
  return services.value.filter(s => s.status !== 'healthy').length
})

const avgResponseTime = computed(() => {
  if (!services.value.length) return 0
  const total = services.value.reduce((sum, s) => sum + (s.responseTime || 0), 0)
  return Math.round(total / services.value.length)
})

const formatNumber = (value) => {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '-'
  return Number(value).toFixed(1)
}

const formatPercent = (value) => {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '-'
  return `${Number(value).toFixed(1)}%`
}

// 格式化响应时间
const formatResponseTime = (ms) => {
  if (!ms) return '-'
  return `${Math.round(ms)}ms`
}

// 格式化时间戳
const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

// 获取状态类型
const getStatusType = (status) => {
  const types = {
    healthy: 'success',
    degraded: 'warning',
    unhealthy: 'danger',
    down: 'info'
  }
  return types[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const texts = {
    healthy: '正常',
    degraded: '降级',
    unhealthy: '异常',
    down: '离线'
  }
  return texts[status] || status
}

// 获取行类名
const getRowClassName = ({ row }) => {
  if (row.status === 'unhealthy' || row.status === 'down') {
    return 'warning-row'
  }
  return ''
}

// 获取响应时间样式类
const getResponseTimeClass = (responseTime) => {
  if (!responseTime) return ''
  if (responseTime < 100) return 'response-good'
  if (responseTime < 500) return 'response-warning'
  return 'response-danger'
}

// 获取进度条颜色
const getProgressColor = (percentage) => {
  if (percentage < 60) return '#67C23A'
  if (percentage < 80) return '#E6A23A'
  return '#F56C6C'
}

// 加载健康状态
const loadHealthStatus = async () => {
  loading.value = true
  try {
    const res = await getServiceHealthOverview()
    const list = Array.isArray(res) ? res : (res?.services || res?.records || [])
    if (Array.isArray(list)) {
      services.value = list.map(normalizeService)
      lastRefreshTime.value = new Date().toLocaleString('zh-CN')
    } else {
      services.value = []
      ElMessage.warning('获取健康状态失败')
    }
  } catch (error) {
    console.error('加载健康状态失败:', error)
    ElMessage.error('加载健康状态失败')
  } finally {
    loading.value = false
  }
}

const normalizeService = (item = {}) => {
  const status = (item.healthStatus || item.status || 'unknown').toLowerCase()
  return {
    ...item,
    status,
    responseTime: item.avgResponseTime ?? item.responseTime,
    lastCheck: item.collectedAt ?? item.lastCheck
  }
}

// 刷新健康状态
const refreshHealth = () => {
  loadHealthStatus()
}

// 查看服务详情
const viewServiceDetail = (service) => {
  currentService.value = service
  detailVisible.value = true
}

onMounted(() => {
  loadHealthStatus()
})
</script>

<style scoped lang="scss">
.health-container {
  padding: 20px;

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: bold;
    
    .header-actions {
      display: flex;
      align-items: center;
      gap: 15px;
      
      .refresh-time {
        font-size: 12px;
        color: #909399;
        font-weight: normal;
      }
    }
  }
  
  .stats-row {
    margin-bottom: 20px;
    padding: 20px 0;
    border-bottom: 1px solid #EBEEF5;
  }
  
  :deep(.warning-row) {
    background-color: #FEF0F0;
  }
  
  .response-good {
    color: #67C23A;
    font-weight: bold;
  }
  
  .response-warning {
    color: #E6A23A;
  }
  
  .response-danger {
    color: #F56C6C;
    font-weight: bold;
  }
}
</style>
