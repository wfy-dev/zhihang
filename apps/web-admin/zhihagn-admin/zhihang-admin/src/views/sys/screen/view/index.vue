<template>
  <div class="screen-container">
    <!-- 顶部标题 -->
    <div class="screen-header">
      <h1 class="screen-title">职航管理系统 - 数字化BI运营大屏</h1>
      <div class="screen-time">{{ currentTime }}</div>
    </div>

    <!-- 核心指标卡片 -->
    <el-row :gutter="20" class="metrics-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-blue">
          <div class="metric-icon">
            <el-icon :size="40"><User /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">今日活跃用户</div>
            <div class="metric-value">{{ formatNumber(activeUsers) }}</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 12.5%</span>
              <span class="trend-text">较昨日</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-green">
          <div class="metric-icon">
            <el-icon :size="40"><VideoCamera /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">今日面试场次</div>
            <div class="metric-value">{{ formatNumber(interviewSessions) }}</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 8.3%</span>
              <span class="trend-text">较昨日</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-orange">
          <div class="metric-icon">
            <el-icon :size="40"><Briefcase /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">今日岗位发布</div>
            <div class="metric-value">{{ formatNumber(jobPosts) }}</div>
            <div class="metric-trend">
              <span class="trend-down">↓ 3.2%</span>
              <span class="trend-text">较昨日</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-red">
          <div class="metric-icon">
            <el-icon :size="40"><Document /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">今日简历投递</div>
            <div class="metric-value">{{ formatNumber(resumeSubmissions) }}</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 15.7%</span>
              <span class="trend-text">较昨日</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 - 第一行 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>用户增长趋势（近30天）</span>
              <el-radio-group v-model="userGrowthPeriod" size="small">
                <el-radio-button value="7d">7天</el-radio-button>
                <el-radio-button value="30d">30天</el-radio-button>
                <el-radio-button value="90d">90天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="userGrowthChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>用户学历分布</span>
            </div>
          </template>
          <div ref="educationDistChartRef" class="chart-container-small"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 - 第二行 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>交易数据统计（近7天）</span>
            </div>
          </template>
          <div ref="transactionStatsChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>活跃度统计</span>
            </div>
          </template>
          <div ref="activityStatsChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 内容安全监控 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>内容安全监控</span>
              <el-tag type="success" effect="plain">正常运行</el-tag>
            </div>
          </template>
          <el-row :gutter="20">
            <el-col :span="6">
              <div class="security-stat">
                <div class="security-stat-label">违规内容拦截数</div>
                <div class="security-stat-value text-danger">{{ contentSecurity.violations }}</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="security-stat">
                <div class="security-stat-label">审核通过率</div>
                <div class="security-stat-value text-success">{{ contentSecurity.approvalRate }}%</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="security-stat">
                <div class="security-stat-label">投诉处理率</div>
                <div class="security-stat-value text-primary">{{ contentSecurity.complaintRate }}%</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div class="security-stat">
                <div class="security-stat-label">待审核内容</div>
                <div class="security-stat-value text-warning">{{ contentSecurity.pending }}</div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { User, VideoCamera, Briefcase, Document } from '@element-plus/icons-vue'
import { getViewScreenData } from '@/api/screen'
import screenWebSocket from '@/utils/websocket'

// 当前时间
const currentTime = ref('')
let timeInterval = null

// 核心指标数据
const activeUsers = ref(12456)
const interviewSessions = ref(856)
const jobPosts = ref(234)
const resumeSubmissions = ref(3421)

// 用户增长周期
const userGrowthPeriod = ref('30d')

// 内容安全数据
const contentSecurity = ref({
  violations: 128,
  approvalRate: 94.5,
  complaintRate: 98.2,
  pending: 45
})

// 图表引用
const userGrowthChartRef = ref(null)
const educationDistChartRef = ref(null)
const transactionStatsChartRef = ref(null)
const activityStatsChartRef = ref(null)

let userGrowthChart = null
let educationDistChart = null
let transactionStatsChart = null
let activityStatsChart = null

// 格式化数字
const formatNumber = (num) => {
  return num.toLocaleString('zh-CN')
}

// 初始化WebSocket连接
const initWebSocket = () => {
  // 监听核心指标更新
  screenWebSocket.on('core_metrics', (data) => {
    console.log('收到核心指标数据:', data.data)
    if (data.data) {
      activeUsers.value = data.data.activeUsers || activeUsers.value
      interviewSessions.value = data.data.interviewSessions || interviewSessions.value
      jobPosts.value = data.data.jobPosts || jobPosts.value
      resumeSubmissions.value = data.data.resumeSubmissions || resumeSubmissions.value
    }
  })

  // 监听图表数据更新
  screenWebSocket.on('chart_data', (data) => {
    console.log('收到图表数据')
    if (data.userGrowth && userGrowthChart) {
      updateUserGrowthChart(data.userGrowth)
    }
    if (data.educationDist && educationDistChart) {
      updateEducationDistChart(data.educationDist)
    }
  })

  // 监听连接状态
  screenWebSocket.on('connected', () => {
    console.log('WebSocket已连接，启用实时数据推送')
  })

  screenWebSocket.on('disconnected', () => {
    console.warn('WebSocket已断开，尝试重连...')
  })

  // 建立连接
  screenWebSocket.connect()
}

// 更新用户增长图表（实时数据）
const updateUserGrowthChart = (trendData) => {
  if (!userGrowthChart) return
  
  const dates = trendData.map(item => item.date)
  const registered = trendData.map(item => item.registered)
  const active = trendData.map(item => item.active)
  
  userGrowthChart.setOption({
    xAxis: { data: dates },
    series: [
      { name: '注册用户', data: registered },
      { name: '活跃用户', data: active }
    ]
  })
}

// 更新学历分布图表（实时数据）
const updateEducationDistChart = (distData) => {
  if (!educationDistChart) return
  
  educationDistChart.setOption({
    series: [{
      data: distData.map(item => ({
        name: item.name,
        value: item.value
      }))
    }]
  })
}

// 异步加载真实后台数据（初始加载）
const loadData = async () => {
  try {
    const res = await getViewScreenData()
    if (res) {
      activeUsers.value = res.activeUsers || 0
      interviewSessions.value = res.interviewSessions || 0
      jobPosts.value = res.jobPosts || 0
      resumeSubmissions.value = res.resumeSubmissions || 0
      if (res.contentSecurity) {
        contentSecurity.value = res.contentSecurity
      }
      
      initUserGrowthChart(res.userGrowth)
      initEducationDistChart(res.educationDist)
      initTransactionStatsChart(res.transactionStats)
      initActivityStatsChart(res.activityStats)
    }
  } catch (err) {
    console.error('获取运营大屏真实数据失败，使用模拟数据展示:', err)
    initUserGrowthChart()
    initEducationDistChart()
    initTransactionStatsChart()
    initActivityStatsChart()
  }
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

// 初始化用户增长趋势图
const initUserGrowthChart = (data) => {
  if (!userGrowthChartRef.value) return

  userGrowthChart = echarts.init(userGrowthChartRef.value)

  const days = data ? data.dates : Array.from({ length: 30 }, (_, i) => {
    const date = new Date()
    date.setDate(date.getDate() - (29 - i))
    return `${date.getMonth() + 1}/${date.getDate()}`
  })

  const registeredData = data ? data.registered : Array.from({ length: 30 }, () => Math.floor(Math.random() * 500) + 300)
  const activeData = data ? data.active : Array.from({ length: 30 }, () => Math.floor(Math.random() * 400) + 200)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross'
      }
    },
    legend: {
      data: ['注册用户', '活跃用户']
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
      data: days
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '注册用户',
        type: 'line',
        smooth: true,
        data: registeredData,
        itemStyle: {
          color: '#409EFF'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
          ])
        }
      },
      {
        name: '活跃用户',
        type: 'line',
        smooth: true,
        data: activeData,
        itemStyle: {
          color: '#67C23A'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(103, 194, 58, 0.3)' },
            { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
          ])
        }
      }
    ]
  }

  userGrowthChart.setOption(option)
}

// 初始化学历分布图
const initEducationDistChart = (data) => {
  if (!educationDistChartRef.value) return

  educationDistChart = echarts.init(educationDistChartRef.value)

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      textStyle: {
        fontSize: 11
      }
    },
    series: [
      {
        name: '学历分布',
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
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        data: data || [
          { value: 3500, name: '本科', itemStyle: { color: '#409EFF' } },
          { value: 2800, name: '硕士', itemStyle: { color: '#67C23A' } },
          { value: 1200, name: '博士', itemStyle: { color: '#E6A23C' } },
          { value: 4500, name: '大专', itemStyle: { color: '#F56C6C' } },
          { value: 800, name: '其他', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }

  educationDistChart.setOption(option)
}

// 初始化交易统计图
const initTransactionStatsChart = (data) => {
  if (!transactionStatsChartRef.value) return

  transactionStatsChart = echarts.init(transactionStatsChartRef.value)

  const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      data: ['职位发布', '简历投递', '面试安排', 'Offer发放']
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
        name: '职位发布',
        type: 'bar',
        stack: 'total',
        emphasis: {
          focus: 'series'
        },
        data: data ? data.jobs : [120, 132, 101, 134, 90, 230, 210],
        itemStyle: { color: '#409EFF' }
      },
      {
        name: '简历投递',
        type: 'bar',
        stack: 'total',
        emphasis: {
          focus: 'series'
        },
        data: data ? data.applies : [220, 182, 191, 234, 290, 330, 310],
        itemStyle: { color: '#67C23A' }
      },
      {
        name: '面试安排',
        type: 'bar',
        stack: 'total',
        emphasis: {
          focus: 'series'
        },
        data: data ? data.sessions : [150, 232, 201, 154, 190, 330, 410],
        itemStyle: { color: '#E6A23C' }
      },
      {
        name: 'Offer发放',
        type: 'bar',
        stack: 'total',
        emphasis: {
          focus: 'series'
        },
        data: data ? data.offers : [80, 72, 71, 74, 90, 130, 110],
        itemStyle: { color: '#F56C6C' }
      }
    ]
  }

  transactionStatsChart.setOption(option)
}

// 初始化活跃度统计图
const initActivityStatsChart = (data) => {
  if (!activityStatsChartRef.value) return

  activityStatsChart = echarts.init(activityStatsChartRef.value)

  const hours = ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00', '24:00']

  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['DAU', 'WAU', 'MAU']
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
        name: 'DAU',
        type: 'line',
        smooth: true,
        data: data ? data.seekers : [1200, 800, 3500, 8500, 9200, 7800, 2100],
        itemStyle: { color: '#409EFF' },
        areaStyle: { opacity: 0.1 }
      },
      {
        name: 'WAU',
        type: 'line',
        smooth: true,
        data: [3500, 2800, 8500, 15000, 16500, 14200, 6800],
        itemStyle: { color: '#67C23A' },
        areaStyle: { opacity: 0.1 }
      },
      {
        name: 'MAU',
        type: 'line',
        smooth: true,
        data: [8000, 7200, 12000, 25000, 28000, 24500, 15000],
        itemStyle: { color: '#E6A23C' },
        areaStyle: { opacity: 0.1 }
      }
    ]
  }

  activityStatsChart.setOption(option)
}

// 窗口resize处理
const handleResize = () => {
  userGrowthChart?.resize()
  educationDistChart?.resize()
  transactionStatsChart?.resize()
  activityStatsChart?.resize()
}

onMounted(() => {
  // 启动时间更新
  updateTime()
  timeInterval = setInterval(updateTime, 1000)

  // 使用 nextTick 确保 DOM 渲染完成后再初始化图表
  nextTick(() => {
    setTimeout(() => {
      loadData()
      // 初始化WebSocket连接，启用实时数据推送
      initWebSocket()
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

  // 断开WebSocket连接
  screenWebSocket.disconnect()

  // 销毁图表
  userGrowthChart?.dispose()
  educationDistChart?.dispose()
  transactionStatsChart?.dispose()
  activityStatsChart?.dispose()

  // 移除resize监听
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.screen-container {
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ed 100%);
  min-height: 100vh;
}

/* 顶部标题 */
.screen-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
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
}

.metric-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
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

.metric-card-blue .metric-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.metric-card-green .metric-icon {
  background: linear-gradient(135deg, #6bcf7f 0%, #43a047 100%);
}

.metric-card-orange .metric-icon {
  background: linear-gradient(135deg, #ffd89b 0%, #f59e0b 100%);
}

.metric-card-red .metric-icon {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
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
}

.chart-container {
  height: 400px;
}

.chart-container-medium {
  height: 300px;
}

.chart-container-small {
  height: 300px;
}

/* 内容安全统计 */
.security-stat {
  text-align: center;
  padding: 20px;
}

.security-stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.security-stat-value {
  font-size: 36px;
  font-weight: 700;
}

.text-success {
  color: #67C23A;
}

.text-danger {
  color: #F56C6C;
}

.text-primary {
  color: #409EFF;
}

.text-warning {
  color: #E6A23C;
}
</style>