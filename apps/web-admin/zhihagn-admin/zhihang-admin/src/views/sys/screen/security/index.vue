<template>
  <div class="screen-container">
    <!-- 顶部标题 -->
    <div class="screen-header">
      <h1 class="screen-title">职航管理系统 - 安全监控大屏</h1>
      <div class="screen-time">{{ currentTime }}</div>
    </div>

    <!-- 核心安全指标 -->
    <el-row :gutter="20" class="metrics-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-red">
          <div class="metric-icon">
            <el-icon :size="40"><Lock /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">今日攻击拦截</div>
            <div class="metric-value">{{ formatNumber(attackBlocks) }}</div>
            <div class="metric-trend">
              <span class="trend-text">SQL注入/XSS/DDoS</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-orange">
          <div class="metric-icon">
            <el-icon :size="40"><Warning /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">异常流量检测</div>
            <div class="metric-value">{{ formatNumber(abnormalTraffic) }}</div>
            <div class="metric-trend">
              <span class="trend-down">↑ 5.2%</span>
              <span class="trend-text">较昨日</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-blue">
          <div class="metric-icon">
            <el-icon :size="40"><UserFilled /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">用户行为异常</div>
            <div class="metric-value">{{ formatNumber(userAnomalies) }}</div>
            <div class="metric-trend">
              <span class="trend-up">↓ 12.3%</span>
              <span class="trend-text">较昨日</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-green">
          <div class="metric-icon">
            <el-icon :size="40"><CircleCheck /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">平台安全评分</div>
            <div class="metric-value">{{ securityScore }}</div>
            <div class="metric-trend">
              <span class="trend-text">优秀</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 - 第一行 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>攻击拦截统计（近7天）</span>
            </div>
          </template>
          <div ref="attackStatsChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>异常流量监控</span>
            </div>
          </template>
          <div ref="trafficMonitorChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 - 第二行 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>用户行为异常分析</span>
            </div>
          </template>
          <div ref="userBehaviorChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>安全风险等级分布</span>
            </div>
          </template>
          <div ref="riskLevelChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 实时告警列表 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>实时安全告警</span>
              <el-tag type="danger" effect="dark">
                <el-icon><Bell /></el-icon>
                {{ alerts.length }} 条未处理告警
              </el-tag>
            </div>
          </template>
          <el-table :data="alerts" style="width: 100%" :max-height="400">
            <el-table-column prop="alert_level" label="级别" width="80">
              <template #default="{ row }">
                <el-tag :type="getAlertLevelType(row.alert_level)" size="small">
                  {{ row.alert_level }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="alert_type" label="类型" width="150" />
            <el-table-column prop="alert_content" label="告警内容" min-width="300" show-overflow-tooltip />
            <el-table-column prop="source_ip" label="来源IP" width="140" />
            <el-table-column prop="alert_time" label="时间" width="180" />
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="{ row }">
                <el-button size="small" type="primary" @click="handleAlert(row)">处理</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { Lock, Warning, UserFilled, CircleCheck, Bell } from '@element-plus/icons-vue'
import { getSecurityScreenData } from '@/api/screen'

// 当前时间
const currentTime = ref('')
let timeInterval = null

// 核心安全指标
const attackBlocks = ref(1523)
const abnormalTraffic = ref(856)
const userAnomalies = ref(234)
const securityScore = ref(95.8)

// 告警数据
const alerts = ref([
  {
    alert_id: 1,
    alert_level: 'P0',
    alert_type: 'SQL注入攻击',
    alert_content: '检测到来自IP 192.168.1.100的SQL注入攻击，已自动拦截',
    source_ip: '192.168.1.100',
    alert_time: '2026-05-25 14:23:15'
  },
  {
    alert_id: 2,
    alert_level: 'P1',
    alert_type: 'XSS攻击',
    alert_content: '用户提交表单包含恶意脚本代码，已过滤',
    source_ip: '10.0.0.55',
    alert_time: '2026-05-25 14:18:42'
  },
  {
    alert_id: 3,
    alert_level: 'P1',
    alert_type: '异常登录',
    alert_content: '账号admin在短时间内多次登录失败，可能存在暴力破解',
    source_ip: '172.16.0.88',
    alert_time: '2026-05-25 14:15:30'
  },
  {
    alert_id: 4,
    alert_level: 'P2',
    alert_type: '高频访问',
    alert_content: 'IP 192.168.2.50在1分钟内发起超过100次请求，触发限流',
    source_ip: '192.168.2.50',
    alert_time: '2026-05-25 14:12:08'
  },
  {
    alert_id: 5,
    alert_level: 'P2',
    alert_type: '数据泄露风险',
    alert_content: '检测到批量导出用户数据行为，已拦截',
    source_ip: '10.0.1.23',
    alert_time: '2026-05-25 14:08:55'
  }
])

// 异步加载真实后台数据
const loadData = async () => {
  try {
    const res = await getSecurityScreenData()
    if (res) {
      attackBlocks.value = res.attackBlocks || 0
      abnormalTraffic.value = res.abnormalTraffic || 0
      userAnomalies.value = res.userAnomalies || 0
      securityScore.value = res.securityScore || 100
      if (res.realtimeAlerts && res.realtimeAlerts.length > 0) {
        alerts.value = res.realtimeAlerts
      }
      
      initAttackStatsChart(res.attackStats)
      initTrafficMonitorChart(res.trafficMonitor)
      initUserBehaviorChart(res.behaviorRadar)
      initRiskLevelChart(res.riskLevelDist)
    }
  } catch (err) {
    console.error('获取安全监控大屏数据失败，使用模拟数据展示:', err)
    initAttackStatsChart()
    initTrafficMonitorChart()
    initUserBehaviorChart()
    initRiskLevelChart()
  }
}

// 图表引用
const attackStatsChartRef = ref(null)
const trafficMonitorChartRef = ref(null)
const userBehaviorChartRef = ref(null)
const riskLevelChartRef = ref(null)

let attackStatsChart = null
let trafficMonitorChart = null
let userBehaviorChart = null
let riskLevelChart = null

// 格式化数字
const formatNumber = (num) => {
  return num.toLocaleString('zh-CN')
}

// 获取告警级别类型
const getAlertLevelType = (level) => {
  const typeMap = {
    P0: 'danger',
    P1: 'warning',
    P2: '',
    P3: 'info'
  }
  return typeMap[level] || 'info'
}

// 处理告警
const handleAlert = (row) => {
  console.log('处理告警:', row)
  // 这里可以打开处理对话框或跳转到处理页面
}

// 更新时间
const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 初始化攻击拦截统计图
const initAttackStatsChart = (data) => {
  if (!attackStatsChartRef.value) return

  attackStatsChart = echarts.init(attackStatsChartRef.value)

  const days = data ? data.dates : ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  const countsData = data ? data.counts : [120, 132, 101, 134, 90, 230, 210]

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      data: ['安全阻断数']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: days
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '安全阻断数',
        type: 'bar',
        emphasis: {
          focus: 'series'
        },
        data: countsData,
        itemStyle: { color: '#F56C6C' }
      }
    ]
  }

  attackStatsChart.setOption(option)
}

// 初始化异常流量监控图
const initTrafficMonitorChart = (data) => {
  if (!trafficMonitorChartRef.value) return

  trafficMonitorChart = echarts.init(trafficMonitorChartRef.value)

  const hours = data ? data.times : Array.from({ length: 24 }, (_, i) => `${i}:00`)
  const normalData = data ? data.normal : Array.from({ length: 24 }, () => Math.floor(Math.random() * 5000) + 3000)
  const abnormalData = data ? data.abnormal : Array.from({ length: 24 }, () => Math.floor(Math.random() * 500) + 100)

  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['正常流量', '异常流量']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: hours
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '正常流量',
        type: 'line',
        smooth: true,
        data: normalData,
        itemStyle: { color: '#67C23A' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(103, 194, 58, 0.3)' },
            { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
          ])
        }
      },
      {
        name: '异常流量',
        type: 'line',
        smooth: true,
        data: abnormalData,
        itemStyle: { color: '#F56C6C' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245, 108, 108, 0.3)' },
            { offset: 1, color: 'rgba(245, 108, 108, 0.05)' }
          ])
        }
      }
    ]
  }

  trafficMonitorChart.setOption(option)
}

// 初始化用户行为异常分析图
const initUserBehaviorChart = (data) => {
  if (!userBehaviorChartRef.value) return

  userBehaviorChart = echarts.init(userBehaviorChartRef.value)

  const option = {
    tooltip: {
      trigger: 'item'
    },
    radar: {
      indicator: [
        { name: '异常登录', max: 100 },
        { name: '频繁操作', max: 100 },
        { name: '数据爬取', max: 100 },
        { name: '违规发布', max: 100 },
        { name: '恶意投诉', max: 100 }
      ],
      radius: '65%'
    },
    series: [
      {
        name: '用户行为异常分析',
        type: 'radar',
        data: [
          {
            value: data || [42, 68, 35, 52, 28],
            name: '今日',
            itemStyle: { color: '#409EFF' },
            areaStyle: { opacity: 0.3 }
          },
          {
            value: [38, 55, 42, 48, 32],
            name: '昨日',
            itemStyle: { color: '#67C23A' },
            areaStyle: { opacity: 0.3 }
          }
        ]
      }
    ]
  }

  userBehaviorChart.setOption(option)
}

// 初始化安全风险等级分布图
const initRiskLevelChart = (data) => {
  if (!riskLevelChartRef.value) return

  riskLevelChart = echarts.init(riskLevelChartRef.value)

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        name: '风险等级',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          formatter: '{b}\n{d}%'
        },
        data: data || [
          { value: 5, name: '高风险', itemStyle: { color: '#F56C6C' } },
          { value: 15, name: '中风险', itemStyle: { color: '#E6A23C' } },
          { value: 35, name: '低风险', itemStyle: { color: '#409EFF' } },
          { value: 128, name: '无风险', itemStyle: { color: '#67C23A' } }
        ]
      }
    ]
  }

  riskLevelChart.setOption(option)
}

// 窗口resize处理
const handleResize = () => {
  attackStatsChart?.resize()
  trafficMonitorChart?.resize()
  userBehaviorChart?.resize()
  riskLevelChart?.resize()
}

onMounted(() => {
  // 启动时间更新
  updateTime()
  timeInterval = setInterval(updateTime, 1000)

  // 使用 nextTick 确保 DOM 渲染完成后再初始化图表
  nextTick(() => {
    setTimeout(() => {
      loadData()
    }, 300)
  })

  // 监听窗口resize
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  // 清理定时器
  if (timeInterval) {
    clearInterval(timeInterval)
  }

  // 销毁图表
  attackStatsChart?.dispose()
  trafficMonitorChart?.dispose()
  userBehaviorChart?.dispose()
  riskLevelChart?.dispose()

  // 移除resize监听
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.screen-container {
  padding: 0;
  background: transparent;
  min-height: calc(100vh - 84px);
}

/* 顶部标题 */
.screen-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  border-radius: 12px;
  box-shadow: 0 8px 16px rgba(245, 87, 108, 0.3);
}

.screen-title {
  margin: 0;
  color: white;
  font-size: 28px;
  font-weight: 600;
  letter-spacing: 1px;
}

.screen-time {
  color: rgba(255, 255, 255, 0.9);
  font-size: 16px;
  font-family: 'Courier New', monospace;
}

/* 指标卡片 */
.metrics-row {
  margin-bottom: 20px;
}

.metric-card {
  display: flex;
  align-items: center;
  padding: 20px;
  border: none;
  border-radius: 12px;
  transition: all 0.3s ease;
  height: 140px;
  background: rgba(255, 255, 255, 0.95);
}

.metric-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
}

.metric-icon {
  width: 80px;
  height: 80px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 20px;
}

.metric-card-red .metric-icon {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
}

.metric-card-orange .metric-icon {
  background: linear-gradient(135deg, #ffd89b 0%, #f59e0b 100%);
}

.metric-card-blue .metric-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.metric-card-green .metric-icon {
  background: linear-gradient(135deg, #6bcf7f 0%, #43a047 100%);
}

.metric-content {
  flex: 1;
}

.metric-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 32px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 8px;
}

.metric-trend {
  font-size: 12px;
}

.trend-up {
  color: #67C23A;
  font-weight: 600;
  margin-right: 5px;
}

.trend-down {
  color: #F56C6C;
  font-weight: 600;
  margin-right: 5px;
}

.trend-text {
  color: #909399;
}

/* 图表区域 */
.charts-row {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
  color: #303133;
}

.chart-container-medium {
  height: 300px;
}

/* 深色主题适配 */
:deep(.el-card) {
  background: rgba(255, 255, 255, 0.95);
  border: none;
}

:deep(.el-card__header) {
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

:deep(.el-table) {
  --el-table-border-color: rgba(0, 0, 0, 0.1);
}
</style>