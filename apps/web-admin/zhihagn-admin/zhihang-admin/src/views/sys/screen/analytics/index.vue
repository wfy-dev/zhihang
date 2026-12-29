<template>
  <div class="screen-container">
    <!-- 顶部标题 -->
    <div class="screen-header">
      <h1 class="screen-title">职航管理系统 - 用户分析大屏</h1>
      <div class="screen-time">{{ currentTime }}</div>
    </div>

    <!-- 核心用户指标 -->
    <el-row :gutter="20" class="metrics-row">
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-purple">
          <div class="metric-icon">
            <el-icon :size="40"><User /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">总注册用户</div>
            <div class="metric-value">{{ formatNumber(totalUsers) }}</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 8.5%</span>
              <span class="trend-text">本月新增</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-cyan">
          <div class="metric-icon">
            <el-icon :size="40"><OfficeBuilding /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">入驻企业数</div>
            <div class="metric-value">{{ formatNumber(totalCompanies) }}</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 12.3%</span>
              <span class="trend-text">本月新增</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-pink">
          <div class="metric-icon">
            <el-icon :size="40"><TrendCharts /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">平均活跃度</div>
            <div class="metric-value">{{ activeRate }}%</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 5.2%</span>
              <span class="trend-text">较上月</span>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="metric-card metric-card-indigo">
          <div class="metric-icon">
            <el-icon :size="40"><SuccessFilled /></el-icon>
          </div>
          <div class="metric-content">
            <div class="metric-label">求职成功率</div>
            <div class="metric-value">{{ successRate }}%</div>
            <div class="metric-trend">
              <span class="trend-up">↑ 3.8%</span>
              <span class="trend-text">较上月</span>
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
              <span>用户画像 - 学历分布</span>
            </div>
          </template>
          <div ref="educationChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>用户画像 - 专业分布</span>
            </div>
          </template>
          <div ref="majorChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 - 第二行 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>企业分析 - 行业分布</span>
            </div>
          </template>
          <div ref="industryChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>企业分析 - 规模分布</span>
            </div>
          </template>
          <div ref="companySizeChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 - 第三行 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>行为分析 - 活跃时段</span>
            </div>
          </template>
          <div ref="activeTimeChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>转化漏斗分析</span>
            </div>
          </template>
          <div ref="funnelChartRef" class="chart-container-medium"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 地域分布图 -->
    <el-row :gutter="20" class="charts-row">
      <el-col :span="24">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>用户地域分布</span>
            </div>
          </template>
          <div ref="geoChartRef" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { User, OfficeBuilding, TrendCharts, SuccessFilled } from '@element-plus/icons-vue'

// 当前时间
const currentTime = ref('')
let timeInterval = null

// 核心用户指标
const totalUsers = ref(125680)
const totalCompanies = ref(8560)
const activeRate = ref(68.5)
const successRate = ref(42.3)

// 图表引用
const educationChartRef = ref(null)
const majorChartRef = ref(null)
const industryChartRef = ref(null)
const companySizeChartRef = ref(null)
const activeTimeChartRef = ref(null)
const funnelChartRef = ref(null)
const geoChartRef = ref(null)

let educationChart = null
let majorChart = null
let industryChart = null
let companySizeChart = null
let activeTimeChart = null
let funnelChart = null
let geoChart = null

// 格式化数字
const formatNumber = (num) => {
  return num.toLocaleString('zh-CN')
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

// 初始化学历分布图
const initEducationChart = () => {
  if (!educationChartRef.value) return

  educationChart = echarts.init(educationChartRef.value)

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
          formatter: '{b}\n{c}人\n{d}%'
        },
        data: [
          { value: 45000, name: '本科', itemStyle: { color: '#409EFF' } },
          { value: 35000, name: '硕士', itemStyle: { color: '#67C23A' } },
          { value: 8000, name: '博士', itemStyle: { color: '#E6A23C' } },
          { value: 32000, name: '大专', itemStyle: { color: '#F56C6C' } },
          { value: 5680, name: '其他', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }

  educationChart.setOption(option)
}

// 初始化专业分布图
const initMajorChart = () => {
  if (!majorChartRef.value) return

  majorChart = echarts.init(majorChartRef.value)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value'
    },
    yAxis: {
      type: 'category',
      data: ['其他', '文科', '理科', '工科', '商科', '计算机']
    },
    series: [
      {
        name: '人数',
        type: 'bar',
        data: [
          { value: 5680, itemStyle: { color: '#909399' } },
          { value: 15000, itemStyle: { color: '#F56C6C' } },
          { value: 18000, itemStyle: { color: '#E6A23C' } },
          { value: 32000, itemStyle: { color: '#409EFF' } },
          { value: 25000, itemStyle: { color: '#67C23A' } },
          { value: 30000, itemStyle: { color: '#764ba2' } }
        ],
        label: {
          show: true,
          position: 'right'
        }
      }
    ]
  }

  majorChart.setOption(option)
}

// 初始化行业分布图
const initIndustryChart = () => {
  if (!industryChartRef.value) return

  industryChart = echarts.init(industryChartRef.value)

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
        name: '行业分布',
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
        data: [
          { value: 2500, name: '互联网/IT', itemStyle: { color: '#409EFF' } },
          { value: 1800, name: '金融/银行', itemStyle: { color: '#67C23A' } },
          { value: 1200, name: '教育/培训', itemStyle: { color: '#E6A23C' } },
          { value: 980, name: '制造业', itemStyle: { color: '#F56C6C' } },
          { value: 850, name: '医疗/健康', itemStyle: { color: '#764ba2' } },
          { value: 1230, name: '其他', itemStyle: { color: '#909399' } }
        ]
      }
    ]
  }

  industryChart.setOption(option)
}

// 初始化企业规模分布图
const initCompanySizeChart = () => {
  if (!companySizeChartRef.value) return

  companySizeChart = echarts.init(companySizeChartRef.value)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['初创(<50人)', '小型(50-150人)', '中型(150-500人)', '大型(500-2000人)', '超大型(>2000人)']
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '企业数量',
        type: 'bar',
        data: [
          { value: 2800, itemStyle: { color: '#F56C6C' } },
          { value: 2500, itemStyle: { color: '#E6A23C' } },
          { value: 1800, itemStyle: { color: '#409EFF' } },
          { value: 1000, itemStyle: { color: '#67C23A' } },
          { value: 460, itemStyle: { color: '#764ba2' } }
        ],
        label: {
          show: true,
          position: 'top'
        }
      }
    ]
  }

  companySizeChart.setOption(option)
}

// 初始化活跃时段图
const initActiveTimeChart = () => {
  if (!activeTimeChartRef.value) return

  activeTimeChart = echarts.init(activeTimeChartRef.value)

  const hours = Array.from({ length: 24 }, (_, i) => `${i}:00`)

  // 生成热力图数据
  const heatmapData = []
  for (let hour = 0; hour < 24; hour++) {
    for (let day = 0; day < 7; day++) {
      // 模拟数据：工作日白天活跃度高
      let value = 0
      if (day < 5) { // 工作日
        if (hour >= 9 && hour <= 11) {
          value = Math.floor(Math.random() * 50) + 150
        } else if (hour >= 14 && hour <= 16) {
          value = Math.floor(Math.random() * 50) + 150
        } else if (hour >= 19 && hour <= 21) {
          value = Math.floor(Math.random() * 30) + 100
        } else {
          value = Math.floor(Math.random() * 30) + 20
        }
      } else { // 周末
        value = Math.floor(Math.random() * 20) + 10
      }
      heatmapData.push([hour, day, value])
    }
  }

  const option = {
    tooltip: {
      position: 'top'
    },
    grid: {
      height: '70%',
      top: '10%'
    },
    xAxis: {
      type: 'category',
      data: hours,
      splitArea: {
        show: true
      }
    },
    yAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
      splitArea: {
        show: true
      }
    },
    visualMap: {
      min: 0,
      max: 200,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '0%',
      inRange: {
        color: ['#f0f9ff', '#bae7ff', '#7ec3ff', '#409eff', '#1a73e8']
      }
    },
    series: [
      {
        name: '活跃度',
        type: 'heatmap',
        data: heatmapData,
        label: {
          show: false
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ]
  }

  activeTimeChart.setOption(option)
}

// 初始化转化漏斗图
const initFunnelChart = () => {
  if (!funnelChartRef.value) return

  funnelChart = echarts.init(funnelChartRef.value)

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      data: ['浏览职位', '投递简历', '获得面试', '通过面试', '成功入职']
    },
    series: [
      {
        name: '转化漏斗',
        type: 'funnel',
        left: '10%',
        top: 60,
        bottom: 60,
        width: '80%',
        min: 0,
        max: 100,
        minSize: '0%',
        maxSize: '100%',
        sort: 'descending',
        gap: 2,
        label: {
          show: true,
          position: 'inside'
        },
        labelLine: {
          length: 10,
          lineStyle: {
            width: 1,
            type: 'solid'
          }
        },
        itemStyle: {
          borderColor: '#fff',
          borderWidth: 1
        },
        emphasis: {
          label: {
            fontSize: 20
          }
        },
        data: [
          { value: 100, name: '浏览职位', itemStyle: { color: '#409EFF' } },
          { value: 60, name: '投递简历', itemStyle: { color: '#67C23A' } },
          { value: 40, name: '获得面试', itemStyle: { color: '#E6A23C' } },
          { value: 25, name: '通过面试', itemStyle: { color: '#F56C6C' } },
          { value: 15, name: '成功入职', itemStyle: { color: '#764ba2' } }
        ]
      }
    ]
  }

  funnelChart.setOption(option)
}

// 初始化地域分布图（使用柱状图替代地图）
const initGeoChart = () => {
  if (!geoChartRef.value) return

  geoChart = echarts.init(geoChartRef.value)

  // 模拟中国主要城市数据
  const cityData = [
    { name: '北京', value: 15800 },
    { name: '上海', value: 14200 },
    { name: '广州', value: 12500 },
    { name: '深圳', value: 11800 },
    { name: '杭州', value: 9500 },
    { name: '成都', value: 8200 },
    { name: '武汉', value: 7800 },
    { name: '南京', value: 7200 },
    { name: '西安', value: 6500 },
    { name: '重庆', value: 6800 },
    { name: '天津', value: 5200 },
    { name: '苏州', value: 4800 },
    { name: '长沙', value: 4500 },
    { name: '郑州', value: 4200 },
    { name: '青岛', value: 3800 }
  ]

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    title: {
      text: '用户地域分布 TOP15',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'bold'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true,
      top: 60
    },
    xAxis: {
      type: 'category',
      data: cityData.map(item => item.name),
      axisLabel: {
        rotate: 45,
        interval: 0
      }
    },
    yAxis: {
      type: 'value',
      name: '用户数'
    },
    series: [
      {
        name: '用户数',
        type: 'bar',
        data: cityData.map((item, index) => ({
          value: item.value,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#83bff6' },
              { offset: 0.5, color: '#188df0' },
              { offset: 1, color: '#188df0' }
            ])
          }
        })),
        label: {
          show: true,
          position: 'top',
          formatter: function(params) {
            return params.value.toLocaleString()
          }
        },
        barWidth: '60%'
      }
    ]
  }

  geoChart.setOption(option)
}

// 窗口resize处理
const handleResize = () => {
  educationChart?.resize()
  majorChart?.resize()
  industryChart?.resize()
  companySizeChart?.resize()
  activeTimeChart?.resize()
  funnelChart?.resize()
  geoChart?.resize()
}

onMounted(() => {
  // 启动时间更新
  updateTime()
  timeInterval = setInterval(updateTime, 1000)

  // 使用 nextTick 确保 DOM 渲染完成后再初始化图表
  nextTick(() => {
    setTimeout(() => {
      initEducationChart()
      initMajorChart()
      initIndustryChart()
      initCompanySizeChart()
      initActiveTimeChart()
      initFunnelChart()
      initGeoChart()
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
  educationChart?.dispose()
  majorChart?.dispose()
  industryChart?.dispose()
  companySizeChart?.dispose()
  activeTimeChart?.dispose()
  funnelChart?.dispose()
  geoChart?.dispose()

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
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
}

.screen-title {
  margin: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-size: 28px;
  font-weight: 600;
  letter-spacing: 1px;
}

.screen-time {
  color: #606266;
  font-size: 16px;
  font-family: 'Courier New', monospace;
  font-weight: 600;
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

.metric-card-purple .metric-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.metric-card-cyan .metric-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.metric-card-pink .metric-icon {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
}

.metric-card-indigo .metric-icon {
  background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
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

.chart-container-large {
  height: 500px;
}

/* 深色主题适配 */
:deep(.el-card) {
  background: rgba(255, 255, 255, 0.95);
  border: none;
}

:deep(.el-card__header) {
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}
</style>
