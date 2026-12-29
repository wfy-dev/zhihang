<template>
  <div class="employment-dashboard">
    <!-- 顶部KPI卡片 -->
    <el-row :gutter="20" class="kpi-section">
      <el-col :xs="24" :sm="12" :md="8" :lg="4">
        <el-card shadow="hover" class="kpi-card kpi-blue">
          <div class="kpi-icon">
            <el-icon :size="40"><User /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-label">总人口</div>
            <div class="kpi-value">{{ kpiData.totalPopulation || 0 }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="4">
        <el-card shadow="hover" class="kpi-card kpi-green">
          <div class="kpi-icon">
            <el-icon :size="40"><Briefcase /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-label">劳动力总数</div>
            <div class="kpi-value">{{ kpiData.laborForce || 0 }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="4">
        <el-card shadow="hover" class="kpi-card kpi-orange">
          <div class="kpi-icon">
            <el-icon :size="40"><TrendCharts /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-label">就业率</div>
            <div class="kpi-value">{{ kpiData.employmentRate || 0 }}%</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="4">
        <el-card shadow="hover" class="kpi-card kpi-red">
          <div class="kpi-icon">
            <el-icon :size="40"><WarningFilled /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-label">失业人数</div>
            <div class="kpi-value">{{ kpiData.unemployed || 0 }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="4">
        <el-card shadow="hover" class="kpi-card kpi-purple">
          <div class="kpi-icon">
            <el-icon :size="40"><CircleCloseFilled /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-label">困难人员</div>
            <div class="kpi-value">{{ kpiData.hardshipCases || 0 }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :md="8" :lg="4">
        <el-card shadow="hover" class="kpi-card kpi-cyan">
          <div class="kpi-icon">
            <el-icon :size="40"><Connection /></el-icon>
          </div>
          <div class="kpi-content">
            <div class="kpi-label">已参保人数</div>
            <div class="kpi-value">{{ record2Stats.insured || 0 }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 劳动力结构分析 -->
    <el-divider content-position="left">
      <span class="section-title">劳动力结构分析</span>
    </el-divider>
    <el-row :gutter="20" class="chart-section">
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">就业状态分布（饼图）</div>
          </template>
          <div ref="employmentStatusChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">未就业原因分析（柱状图）</div>
          </template>
          <div ref="unemployedReasonChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 就业质量分析 -->
    <el-divider content-position="left">
      <span class="section-title">就业质量分析</span>
    </el-divider>
    <el-row :gutter="20" class="chart-section">
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">就业方式分布（玫瑰图）</div>
          </template>
          <div ref="employmentWayChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">学历与就业率关系（混合图）</div>
          </template>
          <div ref="educationEmploymentChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 重点群体监测 -->
    <el-divider content-position="left">
      <span class="section-title">重点群体监测</span>
    </el-divider>
    <el-row :gutter="20" class="chart-section">
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">群体标签重叠分析（韦恩图）</div>
          </template>
          <div ref="vennDiagramChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">服务类型漏斗（漏斗图）</div>
          </template>
          <div ref="serviceFunnelChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 求职意向匹配 -->
    <el-divider content-position="left">
      <span class="section-title">求职意向匹配</span>
    </el-divider>
    <el-row :gutter="20" class="chart-section">
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">期望薪资分布（折线图）</div>
          </template>
          <div ref="salaryDistributionChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">行业偏好TOP10（柱状图）</div>
          </template>
          <div ref="industryPreferenceChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  User, Briefcase, TrendCharts, WarningFilled, 
  CircleCloseFilled, Connection 
} from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import {
  getCoreKPI,
  getLaborStructureAnalysis,
  getEmploymentQualityAnalysis,
  getKeyGroupsMonitoring,
  getJobIntentionMatching
} from '@/api/externalData'

// KPI数据
const kpiData = ref({})
const record2Stats = ref({})

// 图表引用
const employmentStatusChartRef = ref(null)
const unemployedReasonChartRef = ref(null)
const employmentWayChartRef = ref(null)
const educationEmploymentChartRef = ref(null)
const vennDiagramChartRef = ref(null)
const serviceFunnelChartRef = ref(null)
const salaryDistributionChartRef = ref(null)
const industryPreferenceChartRef = ref(null)

// 获取所有数据
const fetchAllData = async () => {
  try {
    const [kpiRes, laborRes, qualityRes, groupsRes, intentionRes] = await Promise.all([
      getCoreKPI(),
      getLaborStructureAnalysis(),
      getEmploymentQualityAnalysis(),
      getKeyGroupsMonitoring(),
      getJobIntentionMatching()
    ])
    
    kpiData.value = kpiRes || {}
    record2Stats.value.insured = kpiRes?.insuredCount || 0
    
    // 渲染所有图表
    await nextTick()
    renderAllCharts(laborRes, qualityRes, groupsRes, intentionRes)
  } catch (error) {
    console.error('获取统计数据失败:', error)
    ElMessage.error('获取统计数据失败')
  }
}

// 渲染所有图表
const renderAllCharts = (laborData, qualityData, groupsData, intentionData) => {
  renderEmploymentStatusChart(laborData?.employmentStatus)
  renderUnemployedReasonChart(laborData?.unemployedReasons)
  renderEmploymentWayChart(qualityData?.employmentWays)
  renderEducationEmploymentChart(qualityData?.educationEmployment)
  renderVennDiagram(groupsData?.vennData)
  renderServiceFunnelChart(groupsData?.serviceFunnel)
  renderSalaryDistributionChart(intentionData?.salaryDistribution)
  renderIndustryPreferenceChart(intentionData?.industryPreference)
}

// 就业状态饼图
const renderEmploymentStatusChart = (data) => {
  if (!employmentStatusChartRef.value || !data) return
  
  const chart = echarts.init(employmentStatusChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'horizontal', bottom: 10 },
    color: ['#67C23A', '#F56C6C'],
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      data: [
        { value: data.employed || 0, name: '已就业' },
        { value: data.unemployed || 0, name: '未就业' }
      ],
      label: {
        fontSize: 14,
        formatter: '{b}\n{c}人'
      },
      emphasis: {
        itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' }
      }
    }]
  })
}

// 未就业原因柱状图
const renderUnemployedReasonChart = (data) => {
  if (!unemployedReasonChartRef.value || !data) return
  
  const chart = echarts.init(unemployedReasonChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(item => item.reason),
      axisLabel: { interval: 0, rotate: 30 }
    },
    yAxis: { type: 'value', name: '人数' },
    series: [{
      data: data.map(item => item.count),
      type: 'bar',
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#83bff6' },
          { offset: 0.5, color: '#188df0' },
          { offset: 1, color: '#188df0' }
        ])
      },
      barWidth: '50%'
    }]
  })
}

// 就业方式玫瑰图
const renderEmploymentWayChart = (data) => {
  if (!employmentWayChartRef.value || !data) return
  
  const chart = echarts.init(employmentWayChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
    legend: { orient: 'vertical', left: 'left', top: 'center' },
    color: ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399'],
    series: [{
      type: 'pie',
      radius: [20, 140],
      center: ['60%', '50%'],
      roseType: 'area',
      itemStyle: { borderRadius: 8 },
      data: data.map(item => ({ value: item.count, name: item.way })),
      label: { formatter: '{b}\n{c}人' }
    }]
  })
}

// 学历与就业率混合图
const renderEducationEmploymentChart = (data) => {
  if (!educationEmploymentChartRef.value || !data) return
  
  const chart = echarts.init(educationEmploymentChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    legend: { data: ['总人数', '就业人数', '就业率'], bottom: 10 },
    grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(item => item.education_degree),
      axisLabel: { interval: 0, rotate: 30 }
    },
    yAxis: [
      { type: 'value', name: '人数', position: 'left' },
      { type: 'value', name: '就业率(%)', position: 'right', max: 100 }
    ],
    series: [
      {
        name: '总人数',
        type: 'bar',
        data: data.map(item => item.total),
        itemStyle: { color: '#409EFF' }
      },
      {
        name: '就业人数',
        type: 'bar',
        data: data.map(item => item.employed_count),
        itemStyle: { color: '#67C23A' }
      },
      {
        name: '就业率',
        type: 'line',
        yAxisIndex: 1,
        data: data.map(item => parseFloat(item.employment_rate)),
        itemStyle: { color: '#E6A23C' },
        smooth: true,
        markPoint: {
          data: [{ type: 'max', name: '最高就业率' }]
        }
      }
    ]
  })
}

// 韦恩图（用关系图模拟）
const renderVennDiagram = (data) => {
  if (!vennDiagramChartRef.value || !data) return
  
  const chart = echarts.init(vennDiagramChartRef.value)
  
  // 计算各区域大小
  const collegeOnly = data.college - data.collegeAndHardship - data.collegeAndUnemployed + data.allThree
  const hardshipOnly = data.hardship - data.collegeAndHardship - data.hardshipAndUnemployed + data.allThree
  const unemployedOnly = data.unemployed - data.collegeAndUnemployed - data.hardshipAndUnemployed + data.allThree
  
  chart.setOption({
    tooltip: { formatter: '{b}: {c}人' },
    series: [{
      type: 'graph',
      layout: 'none',
      symbolSize: 80,
      roam: false,
      label: { show: true, fontSize: 12, color: '#fff' },
      edgeSymbol: ['circle', 'arrow'],
      edgeSymbolSize: [4, 10],
      data: [
        {
          name: '高校毕业生',
          x: 200,
          y: 150,
          value: data.college,
          itemStyle: { color: 'rgba(64, 158, 255, 0.6)', borderColor: '#409EFF', borderWidth: 2 },
          label: { formatter: `高校毕业生\n{c}人` }
        },
        {
          name: '困难人员',
          x: 350,
          y: 150,
          value: data.hardship,
          itemStyle: { color: 'rgba(245, 108, 108, 0.6)', borderColor: '#F56C6C', borderWidth: 2 },
          label: { formatter: `困难人员\n{c}人` }
        },
        {
          name: '失业人员',
          x: 275,
          y: 280,
          value: data.unemployed,
          itemStyle: { color: 'rgba(230, 162, 60, 0.6)', borderColor: '#E6A23C', borderWidth: 2 },
          label: { formatter: `失业人员\n{c}人` }
        }
      ],
      links: []
    }]
  })
}

// 服务漏斗图
const renderServiceFunnelChart = (data) => {
  if (!serviceFunnelChartRef.value || !data) return
  
  const chart = echarts.init(serviceFunnelChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}人' },
    legend: { orient: 'vertical', left: 'left' },
    series: [{
      type: 'funnel',
      left: '10%',
      top: 10,
      bottom: 10,
      width: '80%',
      min: 0,
      max: Math.max(...data.map(item => item.count)),
      minSize: '0%',
      maxSize: '100%',
      sort: 'descending',
      gap: 2,
      label: { show: true, position: 'inside', formatter: '{b}\n{c}人' },
      itemStyle: { borderColor: '#fff', borderWidth: 1 },
      data: data.map((item, index) => ({
        value: item.count,
        name: item.service_type,
        itemStyle: {
          color: ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399'][index % 5]
        }
      }))
    }]
  })
}

// 薪资分布折线图
const renderSalaryDistributionChart = (data) => {
  if (!salaryDistributionChartRef.value || !data) return
  
  const chart = echarts.init(salaryDistributionChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map(item => item.salary_range)
    },
    yAxis: { type: 'value', name: '人数' },
    series: [{
      name: '人数',
      type: 'line',
      data: data.map(item => item.count),
      smooth: true,
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
          { offset: 1, color: 'rgba(64, 158, 255, 0.05)' }
        ])
      },
      itemStyle: { color: '#409EFF' },
      markPoint: {
        data: [
          { type: 'max', name: '峰值' }
        ]
      },
      markLine: {
        data: [{ type: 'average', name: '平均值' }]
      }
    }]
  })
}

// 行业偏好柱状图
const renderIndustryPreferenceChart = (data) => {
  if (!industryPreferenceChartRef.value || !data) return
  
  const chart = echarts.init(industryPreferenceChartRef.value)
  
  chart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(item => item.industry),
      axisLabel: { interval: 0, rotate: 30 }
    },
    yAxis: { type: 'value', name: '人数' },
    series: [{
      name: '人数',
      type: 'bar',
      data: data.map(item => item.count),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#83bff6' },
          { offset: 0.5, color: '#188df0' },
          { offset: 1, color: '#188df0' }
        ])
      },
      barWidth: '60%',
      markPoint: {
        data: [
          { type: 'max', name: '最受欢迎' },
          { type: 'min', name: '最少选择' }
        ]
      }
    }]
  })
}

// 初始化
onMounted(() => {
  fetchAllData()
  
  // 窗口大小变化时重新渲染图表
  window.addEventListener('resize', () => {
    fetchAllData()
  })
})
</script>

<style scoped>
.employment-dashboard {
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 100%);
  min-height: calc(100vh - 60px);
}

.kpi-section {
  margin-bottom: 20px;
}

.kpi-card {
  transition: all 0.3s ease;
  border: none;
  border-radius: 12px;
  overflow: hidden;
}

.kpi-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.kpi-card .el-card__body {
  display: flex;
  align-items: center;
  padding: 20px;
}

.kpi-icon {
  width: 70px;
  height: 70px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 15px;
}

.kpi-blue .kpi-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.kpi-green .kpi-icon {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.kpi-orange .kpi-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.kpi-red .kpi-icon {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
}

.kpi-purple .kpi-icon {
  background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
}

.kpi-cyan .kpi-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.kpi-content {
  flex: 1;
}

.kpi-label {
  font-size: 14px;
  color: var(--zh-text-secondary, #606266);
  margin-bottom: 8px;
  font-weight: 500;
}

.kpi-value {
  font-size: 32px;
  font-weight: bold;
  color: var(--zh-text-primary, #303133);
  line-height: 1;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.chart-section {
  margin-bottom: 20px;
}

.card-header {
  font-weight: 600;
  font-size: 16px;
  color: #303133;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .employment-dashboard {
    padding: 10px;
  }
  
  .kpi-value {
    font-size: 24px;
  }
  
  .kpi-icon {
    width: 50px;
    height: 50px;
  }
  
  .kpi-icon .el-icon {
    font-size: 24px !important;
  }
}
</style>
